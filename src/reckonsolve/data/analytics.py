"""Read-only SQLite access for exactly-once scoring observations."""

import sqlite3

from reckonsolve.clock import parse_utc
from reckonsolve.domain.analytics import (
    OneShotAnalyticsSource,
    OneShotScoringRecord,
    QuantileAnalyticsSource,
    QuantileScoringRecord,
    TrajectoryAnalyticsSource,
    TrajectoryScoringRecord,
)
from reckonsolve.domain.forecast_contracts import ForecastCohort, ForecastContract
from reckonsolve.domain.one_shot import OneShotRecord
from reckonsolve.domain.predictions import (
    BinaryResolutionHistory,
    ForecastRevision,
    NumericResolutionHistory,
)
from reckonsolve.domain.quantiles import (
    NumericValueConstraint,
    QuantileDefinition,
    QuantileRevision,
)
from reckonsolve.domain.tags import TagLibraryItem

from .batches import id_batches
from .database import Database
from .forecast_contracts import (
    map_stored_contract,
    select_supported_contract,
)
from .quantiles import map_quantile_revision, read_definition, read_revisions
from .tags import _list_tags, read_archive_tags
from .terminal_history import (
    _select_binary_resolution_history,
    _select_numeric_resolution_history,
    read_binary_histories,
    read_numeric_histories,
)


class AnalyticsRepository:
    """Load canonical resolved observations without calculating scores."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def get_one_shot_source(self) -> OneShotAnalyticsSource:
        """Read corrected facts and current tags together in one checked snapshot."""
        records = {}
        with self._database.read_snapshot(one_shots=records) as connection:
            tags, _ = read_archive_tags(connection)
            return _load_one_shot_source(connection, records, tags)

    def get_performance_sources(
        self,
        *,
        tag_id: int | None = None,
        adaptive_unit: str | None = None,
    ) -> tuple[
        TrajectoryAnalyticsSource,
        QuantileAnalyticsSource,
        OneShotAnalyticsSource,
        tuple[TagLibraryItem, ...],
    ]:
        """One admitted read-only snapshot for all four report populations."""
        one_shots: dict[int, OneShotRecord] = {}
        with self._database.read_snapshot(one_shots=one_shots) as connection:
            library = _list_tags(connection)
            tag = next(
                (item.display_name for item in library if item.tag_id == tag_id), None
            )
            tags, _ = read_archive_tags(connection)
            return (
                _load_trajectory_source(connection, tags, tag),
                _load_quantile_source(connection, tags, tag, adaptive_unit),
                _load_one_shot_source(connection, one_shots, tags),
                library,
            )

    def get_quantile_source(
        self, prediction_id: int
    ) -> (
        tuple[
            ForecastContract,
            QuantileDefinition,
            tuple[QuantileRevision, ...],
            NumericResolutionHistory,
        ]
        | None
    ):
        with self._database.read_snapshot() as connection:
            row = connection.execute(
                "SELECT status FROM predictions WHERE id = ?", (prediction_id,)
            ).fetchone()
            if row is None or row[0] != "resolved":
                return None
            contract = select_supported_contract(connection, prediction_id)
            if (
                contract is None
                or contract.cohort is not ForecastCohort.QUANTILE_NUMERIC
            ):
                return None
            history = _select_numeric_resolution_history(connection, prediction_id)
            assert history is not None
            return (
                contract,
                read_definition(connection, prediction_id),
                read_revisions(connection, prediction_id),
                history,
            )

    def get_trajectory_source(
        self, prediction_id: int
    ) -> (
        tuple[ForecastContract, tuple[ForecastRevision, ...], BinaryResolutionHistory]
        | None
    ):
        """One consistent snapshot of a resolved prospective Binary and all revisions."""
        with self._database.read_snapshot() as connection:
            if (
                connection.execute(
                    "SELECT 1 FROM predictions WHERE id = ? AND prediction_type = 'binary' AND status = 'resolved'",
                    (prediction_id,),
                ).fetchone()
                is None
            ):
                return None
            contract = select_supported_contract(connection, prediction_id)
            if (
                contract is None
                or contract.cohort is not ForecastCohort.TRAJECTORY_BINARY
            ):
                return None
            history = _select_binary_resolution_history(connection, prediction_id)
            assert history is not None
            revisions = tuple(
                ForecastRevision(
                    int(row["id"]),
                    prediction_id,
                    int(row["probability_percent"]),
                    int(row["sequence"]),
                    parse_utc(row["created_at"]),
                    row["rationale"],
                )
                for row in connection.execute(
                    "SELECT * FROM forecast_revisions WHERE prediction_id = ? ORDER BY sequence",
                    (prediction_id,),
                )
            )
            return contract, revisions, history

    def get_forecast_sources(
        self,
    ) -> tuple[
        TrajectoryAnalyticsSource,
        QuantileAnalyticsSource,
    ]:
        """Read every aggregate cohort from one consistent SQLite snapshot."""

        with self._database.read_snapshot() as connection:
            tags, _ = read_archive_tags(connection)
            return (
                _load_trajectory_source(connection, tags),
                _load_quantile_source(connection, tags),
            )


def _available_tags(
    rows: list[sqlite3.Row], tags: dict[int, list[str]]
) -> tuple[str, ...]:
    return tuple(
        sorted(
            {t for row in rows for t in tags.get(row["prediction_id"], ())},
            key=str.casefold,
        )
    )


def _scoring_rows(
    connection: sqlite3.Connection, sql: str, prediction_ids: tuple[int, ...] | None
) -> list[sqlite3.Row]:
    """Reports keep resolution order. Journal looks up a selected page by ID."""
    if prediction_ids is None:
        return connection.execute(sql + " ORDER BY r.resolved_at, r.id").fetchall()
    rows = []
    for batch in id_batches(connection, prediction_ids):
        placeholders = ", ".join("?" for _ in batch)
        rows.extend(connection.execute(sql + f" AND p.id IN ({placeholders})", batch))
    return rows


def _load_trajectory_source(
    connection: sqlite3.Connection,
    tags: dict[int, list[str]],
    tag: str | None = None,
    *,
    prediction_ids: tuple[int, ...] | None = None,
) -> TrajectoryAnalyticsSource:
    if prediction_ids == ():
        return TrajectoryAnalyticsSource(records=())
    if (
        connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' "
            "AND name = 'prediction_forecast_contracts'"
        ).fetchone()
        is None
    ):
        return TrajectoryAnalyticsSource(records=())
    rows = _scoring_rows(
        connection,
        """
        SELECT p.id AS prediction_id, p.question, p.prediction_type,
               contract.forecast_model, contract.scoring_contract, contract.forecast_deadline_at
        FROM predictions AS p
        JOIN prediction_forecast_contracts AS contract
            ON contract.prediction_id = p.id
            AND contract.forecast_model = 'binary-trajectory-v1'
            AND contract.scoring_contract = 'binary-trajectory-brier-v1'
        JOIN resolutions AS r
            ON r.prediction_id = p.id
        WHERE p.prediction_type = 'binary'
            AND p.status = 'resolved'
        """,
        prediction_ids,
    )
    available = _available_tags(rows, tags) if tag is not None else None
    if tag is not None:
        rows = [r for r in rows if tag in tags.get(r["prediction_id"], ())]
    ids = tuple(row["prediction_id"] for row in rows)
    histories = read_binary_histories(connection, ids)
    revisions: dict[int, list[ForecastRevision]] = {}
    for batch in id_batches(connection, ids):
        placeholders = ", ".join("?" for _ in batch)
        for row in connection.execute(
            f"""
            SELECT * FROM forecast_revisions WHERE prediction_id IN ({placeholders})
            ORDER BY prediction_id, sequence
        """,
            batch,
        ):
            identifier = row["prediction_id"]
            revisions.setdefault(identifier, []).append(
                ForecastRevision(
                    row["id"],
                    identifier,
                    row["probability_percent"],
                    row["sequence"],
                    parse_utc(row["created_at"]),
                    row["rationale"],
                )
            )
    return TrajectoryAnalyticsSource(
        tuple(
            TrajectoryScoringRecord(
                question=row["question"],
                contract=map_stored_contract(row),
                revisions=tuple(revisions[row["prediction_id"]]),
                resolution_history=histories[row["prediction_id"]],
                tags=tuple(tags.get(row["prediction_id"], ())),
            )
            for row in rows
        ),
        available,
    )


def _load_quantile_source(
    connection: sqlite3.Connection,
    tags: dict[int, list[str]],
    tag: str | None = None,
    unit: str | None = None,
    *,
    prediction_ids: tuple[int, ...] | None = None,
) -> QuantileAnalyticsSource:
    # Historical fixture schemas have no prospective Numeric tables.
    if prediction_ids == ():
        return QuantileAnalyticsSource(records=())
    if (
        connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' "
            "AND name = 'numeric_quantile_revisions'"
        ).fetchone()
        is None
    ):
        return QuantileAnalyticsSource(records=())
    rows = _scoring_rows(
        connection,
        """
        SELECT p.id AS prediction_id, p.question, p.prediction_type,
               p.numeric_unit, p.numeric_precision, d.value_constraint,
               c.forecast_model, c.scoring_contract, c.forecast_deadline_at
        FROM predictions AS p
        JOIN numeric_quantile_definitions d ON d.prediction_id = p.id
        JOIN prediction_forecast_contracts AS c ON c.prediction_id = p.id
        JOIN numeric_resolutions AS r ON r.prediction_id = p.id
        WHERE p.status = 'resolved' AND p.prediction_type = 'numeric'
          AND c.forecast_model = 'numeric-quantiles-5-v2'
          AND c.scoring_contract = 'numeric-wis-v1'
        """,
        prediction_ids,
    )
    available_tags = available_units = None
    if tag is not None or unit is not None:
        available_tags = _available_tags(rows, tags)
        available_units = tuple(sorted({row["numeric_unit"] for row in rows}))
        rows = [
            row
            for row in rows
            if (tag is None or tag in tags.get(row["prediction_id"], ()))
            and (unit is None or row["numeric_unit"] == unit)
        ]
    definitions = {
        row["prediction_id"]: QuantileDefinition(
            row["numeric_unit"],
            row["numeric_precision"],
            NumericValueConstraint(row["value_constraint"]),
        )
        for row in rows
    }
    ids = tuple(definitions)
    histories = read_numeric_histories(connection, ids)
    revisions: dict[int, list[QuantileRevision]] = {}
    for batch in id_batches(connection, ids):
        placeholders = ", ".join("?" for _ in batch)
        for row in connection.execute(
            f"""
            SELECT * FROM numeric_quantile_revisions WHERE prediction_id IN ({placeholders})
            ORDER BY prediction_id, sequence
        """,
            batch,
        ):
            identifier = row["prediction_id"]
            revisions.setdefault(identifier, []).append(
                map_quantile_revision(row, definitions[identifier])
            )
    return QuantileAnalyticsSource(
        tuple(
            QuantileScoringRecord(
                question=row["question"],
                contract=map_stored_contract(row),
                definition=definitions[row["prediction_id"]],
                revisions=tuple(revisions[row["prediction_id"]]),
                resolution_history=histories[row["prediction_id"]],
                tags=tuple(tags.get(row["prediction_id"], ())),
            )
            for row in rows
        ),
        available_tags,
        available_units,
    )


def _load_one_shot_source(
    connection: sqlite3.Connection,
    one_shots: dict[int, OneShotRecord],
    tags: dict[int, list[str]],
) -> OneShotAnalyticsSource:
    rows = connection.execute(
        """
        SELECT p.id, p.question FROM predictions AS p
        JOIN prediction_forecast_contracts AS c ON c.prediction_id = p.id
        WHERE p.status = 'resolved' AND (
            (c.forecast_model = 'binary-one-shot-v1'
             AND c.scoring_contract = 'binary-one-shot-brier-v1') OR
            (c.forecast_model = 'numeric-one-shot-5-v1'
             AND c.scoring_contract = 'numeric-one-shot-wis-v1')
        )
        ORDER BY p.id
        """
    ).fetchall()
    return OneShotAnalyticsSource(
        tuple(
            OneShotScoringRecord(
                row["question"], one_shots[row["id"]], tuple(tags.get(row["id"], ()))
            )
            for row in rows
        )
    )
