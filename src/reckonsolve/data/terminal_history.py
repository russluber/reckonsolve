"""Append-only terminal correction persistence and effective-value derivation."""

import sqlite3
from datetime import datetime

from reckonsolve.clock import Clock, as_utc, format_utc, parse_utc
from reckonsolve.domain.forecast_contracts import (
    EffectiveResolutionTime,
    ResolutionTiming,
)
from reckonsolve.domain.predictions import (
    BinaryOutcome,
    BinaryResolutionHistory,
    FixedPrecisionValue,
    Invalidation,
    InvalidationHistory,
    InvalidationReasonCorrection,
    NewInvalidationReasonCorrection,
    NewNumericResolutionCorrection,
    NewResolutionCorrection,
    NumericResolution,
    NumericResolutionCorrection,
    NumericResolutionHistory,
    PostmortemCompletion,
    PredictionStatus,
    PredictionType,
    Resolution,
    ResolutionCorrection,
    changed_numeric_resolution_fields,
    changed_resolution_fields,
)
from reckonsolve.domain.quantiles import NumericValueConstraint, QuantileDefinition

from .batches import id_batches
from .database import Database
from .forecast_contracts import (
    binary_corrections_relation,
    numeric_corrections_relation,
    select_supported_contract,
)


def effective_postmortem_sql(
    connection: sqlite3.Connection, *, numeric: bool = False
) -> str:
    """Select reflection for an outer ``resolution`` row, retaining null clears.

    Absence of a correction and an explicit cleared value have different
    meanings. COALESCE would incorrectly resurrect original prose after clear.
    Relations and identifiers here are internal schema choices, not user input.
    """
    relation = (
        numeric_corrections_relation(connection)
        if numeric
        else binary_corrections_relation(connection)
    )
    foreign_key = "numeric_resolution_id" if numeric else "resolution_id"
    return f"""CASE WHEN EXISTS (
        SELECT 1 FROM {relation} AS reflection_correction
        WHERE reflection_correction.{foreign_key} = resolution.id
    ) THEN (
        SELECT reflection_correction.new_postmortem
        FROM {relation} AS reflection_correction
        WHERE reflection_correction.{foreign_key} = resolution.id
        ORDER BY reflection_correction.sequence DESC LIMIT 1
    ) ELSE resolution.postmortem END"""


class TerminalCorrectionContextChangedError(RuntimeError):
    """A correction chain changed after the caller reviewed it."""


class TerminalCorrectionUnchangedError(RuntimeError):
    """A proposed correction changes no effective terminal value."""


class OutcomeCorrectionReasonRequiredError(RuntimeError):
    """A score-affecting outcome correction omitted its explanation."""


class PostmortemCompletionDisallowedError(RuntimeError):
    """A Postmortem cannot be skipped for the current terminal history."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


class TerminalHistoryRepository:
    """Persist and read immutable terminal correction chains."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def get_binary_resolution_history(
        self,
        prediction_id: int,
    ) -> BinaryResolutionHistory | None:
        with self._database.read_snapshot() as connection:
            return _select_binary_resolution_history(connection, prediction_id)

    def get_numeric_resolution_history(
        self,
        prediction_id: int,
    ) -> NumericResolutionHistory | None:
        with self._database.read_snapshot() as connection:
            return _select_numeric_resolution_history(connection, prediction_id)

    def get_invalidation_history(
        self,
        prediction_id: int,
    ) -> InvalidationHistory | None:
        with self._database.read_snapshot() as connection:
            return _select_invalidation_history(connection, prediction_id)

    def append_binary_resolution_correction(
        self,
        prediction_id: int,
        proposed: NewResolutionCorrection,
        *,
        expected_correction_id: int | None,
        corrected_at: datetime,
        clock: Clock | None = None,
    ) -> BinaryResolutionHistory | None:
        with self._database.transaction() as connection:
            history = _select_binary_resolution_history(connection, prediction_id)
            if history is None:
                return None
            _require_current_token(
                history.current_correction_id, expected_correction_id
            )
            current = history.effective
            ResolutionTiming(
                EffectiveResolutionTime(proposed.effective_resolution_at),
                current.resolved_at,
            )
            if clock is not None:
                corrected_at = as_utc(clock.now())
            changed_fields = changed_resolution_fields(current, proposed)
            if not changed_fields:
                raise TerminalCorrectionUnchangedError
            if {"outcome", "effective_resolution_at"}.intersection(
                changed_fields
            ) and proposed.correction_reason is None:
                raise OutcomeCorrectionReasonRequiredError

            table = "binary_trajectory_resolution_corrections"
            extra_columns = ", old_effective_resolution_at, new_effective_resolution_at, effective_time_changed"
            extra_values = (
                format_utc(current.effective_resolution_at),
                format_utc(proposed.effective_resolution_at),
                int("effective_resolution_at" in changed_fields),
            )
            cursor = connection.execute(
                f"""
                INSERT INTO {table} (
                    prediction_id, resolution_id, sequence,
                    old_outcome, new_outcome,
                    old_resolution_notes, new_resolution_notes,
                    old_postmortem, new_postmortem,
                    outcome_changed, resolution_notes_changed,
                    postmortem_changed, correction_reason, corrected_at {extra_columns}
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? , ?, ?, ?)
                """,
                (
                    prediction_id,
                    current.resolution_id,
                    len(history.corrections) + 1,
                    current.outcome.value,
                    proposed.outcome.value,
                    current.resolution_notes,
                    proposed.resolution_notes,
                    current.postmortem,
                    proposed.postmortem,
                    int("outcome" in changed_fields),
                    int("resolution_notes" in changed_fields),
                    int("postmortem" in changed_fields),
                    proposed.correction_reason,
                    format_utc(corrected_at),
                    *extra_values,
                ),
            )
            if cursor.lastrowid is None:
                raise sqlite3.DatabaseError(
                    "SQLite did not return a Resolution correction ID."
                )
            updated = _select_binary_resolution_history(connection, prediction_id)
            if updated is None:
                raise sqlite3.DatabaseError(
                    "The corrected Binary Resolution could not be loaded."
                )
            return updated

    def append_numeric_resolution_correction(
        self,
        prediction_id: int,
        proposed: NewNumericResolutionCorrection,
        *,
        expected_correction_id: int | None,
        corrected_at: datetime,
        clock: Clock | None = None,
    ) -> NumericResolutionHistory | None:
        with self._database.transaction() as connection:
            history = _select_numeric_resolution_history(connection, prediction_id)
            if history is None:
                return None
            _require_current_token(
                history.current_correction_id, expected_correction_id
            )
            current = history.effective
            ResolutionTiming(
                EffectiveResolutionTime(proposed.effective_resolution_at),
                current.resolved_at,
            )
            row = connection.execute(
                """SELECT p.numeric_unit, p.numeric_precision, d.value_constraint
                FROM predictions p JOIN numeric_quantile_definitions d ON d.prediction_id = p.id
                WHERE p.id = ?""",
                (prediction_id,),
            ).fetchone()
            QuantileDefinition(
                row[0], row[1], NumericValueConstraint(row[2])
            ).validate_value(proposed.actual_value)
            if clock is not None:
                corrected_at = as_utc(clock.now())
            changed_fields = changed_numeric_resolution_fields(current, proposed)
            if not changed_fields:
                raise TerminalCorrectionUnchangedError
            if {"actual_value", "effective_resolution_at"}.intersection(
                changed_fields
            ) and proposed.correction_reason is None:
                raise OutcomeCorrectionReasonRequiredError

            table = "numeric_quantile_resolution_corrections"
            extra_columns = ", old_effective_resolution_at, new_effective_resolution_at, effective_time_changed"
            extra_values = (
                format_utc(current.effective_resolution_at),
                format_utc(proposed.effective_resolution_at),
                int("effective_resolution_at" in changed_fields),
            )
            cursor = connection.execute(
                f"""
                INSERT INTO {table} (
                    prediction_id, numeric_resolution_id, sequence,
                    old_actual_scaled, new_actual_scaled,
                    old_resolution_notes, new_resolution_notes,
                    old_postmortem, new_postmortem,
                    actual_value_changed, resolution_notes_changed,
                    postmortem_changed, correction_reason, corrected_at {extra_columns}
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? , ?, ?, ?)
                """,
                (
                    prediction_id,
                    current.resolution_id,
                    len(history.corrections) + 1,
                    current.actual_value.scaled_value,
                    proposed.actual_value.scaled_value,
                    current.resolution_notes,
                    proposed.resolution_notes,
                    current.postmortem,
                    proposed.postmortem,
                    int("actual_value" in changed_fields),
                    int("resolution_notes" in changed_fields),
                    int("postmortem" in changed_fields),
                    proposed.correction_reason,
                    format_utc(corrected_at),
                    *extra_values,
                ),
            )
            if cursor.lastrowid is None:
                raise sqlite3.DatabaseError(
                    "SQLite did not return a Numeric Resolution correction ID."
                )
            updated = _select_numeric_resolution_history(connection, prediction_id)
            if updated is None:
                raise sqlite3.DatabaseError(
                    "The corrected Numeric Resolution could not be loaded."
                )
            return updated

    def append_invalidation_reason_correction(
        self,
        prediction_id: int,
        proposed: NewInvalidationReasonCorrection,
        *,
        expected_correction_id: int | None,
        corrected_at: datetime,
    ) -> InvalidationHistory | None:
        with self._database.transaction() as connection:
            history = _select_invalidation_history(connection, prediction_id)
            if history is None:
                return None
            _require_current_token(
                history.current_correction_id, expected_correction_id
            )
            current = history.effective
            if current.reason == proposed.reason:
                raise TerminalCorrectionUnchangedError

            cursor = connection.execute(
                """
                INSERT INTO invalidation_reason_corrections (
                    prediction_id, invalidation_id, sequence,
                    old_reason, new_reason, corrected_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    prediction_id,
                    current.invalidation_id,
                    len(history.corrections) + 1,
                    current.reason,
                    proposed.reason,
                    format_utc(corrected_at),
                ),
            )
            if cursor.lastrowid is None:
                raise sqlite3.DatabaseError(
                    "SQLite did not return an Invalidation correction ID."
                )
            updated = _select_invalidation_history(connection, prediction_id)
            if updated is None:
                raise sqlite3.DatabaseError(
                    "The corrected Invalidation could not be loaded."
                )
            return updated

    def record_postmortem_completion(
        self,
        prediction_id: int,
        *,
        expected_correction_id: int | None,
        completed_at: datetime,
    ) -> PostmortemCompletion | None:
        with self._database.transaction() as connection:
            prediction = connection.execute(
                """
                SELECT prediction_type, status
                FROM predictions
                WHERE id = ?
                """,
                (prediction_id,),
            ).fetchone()
            if prediction is None:
                return None
            if PredictionStatus(prediction["status"]) is not PredictionStatus.RESOLVED:
                raise PostmortemCompletionDisallowedError("not_resolved")

            prediction_type = PredictionType(prediction["prediction_type"])
            if prediction_type is PredictionType.BINARY:
                history = _select_binary_resolution_history(connection, prediction_id)
            else:
                history = _select_numeric_resolution_history(connection, prediction_id)
            if history is None:
                raise sqlite3.DatabaseError(
                    "The resolved Prediction has no type-appropriate Resolution."
                )
            _require_current_token(
                history.current_correction_id, expected_correction_id
            )
            if history.postmortem_completion is not None:
                raise PostmortemCompletionDisallowedError("already_completed")
            if history.effective.postmortem is not None:
                raise PostmortemCompletionDisallowedError("has_postmortem")

            cursor = connection.execute(
                """
                INSERT INTO postmortem_completions (prediction_id, completed_at)
                VALUES (?, ?)
                """,
                (prediction_id, format_utc(completed_at)),
            )
            if cursor.lastrowid is None:
                raise sqlite3.DatabaseError(
                    "SQLite did not return a Postmortem completion ID."
                )
            return PostmortemCompletion(
                completion_id=int(cursor.lastrowid),
                prediction_id=prediction_id,
                completed_at=completed_at,
            )


def _require_current_token(
    current_correction_id: int | None,
    expected_correction_id: int | None,
) -> None:
    if current_correction_id != expected_correction_id:
        raise TerminalCorrectionContextChangedError


def _select_binary_resolution_history(
    connection: sqlite3.Connection,
    prediction_id: int,
) -> BinaryResolutionHistory | None:
    if (
        connection.execute(
            "SELECT 1 FROM predictions WHERE id = ?", (prediction_id,)
        ).fetchone()
        is None
    ):
        return None
    select_supported_contract(connection, prediction_id)
    return read_binary_histories(connection, (prediction_id,)).get(prediction_id)


def read_binary_histories(
    connection: sqlite3.Connection, prediction_ids: tuple[int, ...]
) -> dict[int, BinaryResolutionHistory]:
    histories = {}
    for batch in id_batches(connection, prediction_ids):
        placeholders = ", ".join("?" for _ in batch)
        corrections: dict[int, list[sqlite3.Row]] = {}
        for row in connection.execute(
            f"""SELECT * FROM binary_trajectory_resolution_corrections
                WHERE resolution_id IN (SELECT id FROM resolutions WHERE prediction_id IN ({placeholders}))
                ORDER BY resolution_id, sequence""",
            batch,
        ):
            corrections.setdefault(row["resolution_id"], []).append(row)
        for row in connection.execute(
            f"""
        SELECT completion.id AS completion_id, completion.completed_at,
            resolution.effective_resolution_at AS effective_resolution_at,
            resolution.id AS resolution_id,
            resolution.prediction_id,
            resolution.outcome,
            resolution.resolved_at,
            resolution.scoring_revision_id,
            resolution.resolution_notes,
            resolution.postmortem,
            revision.sequence AS scoring_revision_sequence,
            revision.probability_percent AS scoring_probability_percent
        FROM resolutions AS resolution
        JOIN predictions AS prediction
            ON prediction.id = resolution.prediction_id
            AND prediction.prediction_type = 'binary'
            AND prediction.status = 'resolved'
        JOIN forecast_revisions AS revision
            ON revision.prediction_id = resolution.prediction_id
            AND revision.id = resolution.scoring_revision_id
        LEFT JOIN postmortem_completions completion ON completion.prediction_id = resolution.prediction_id
        WHERE resolution.prediction_id IN ({placeholders})
        """,
            batch,
        ):
            histories[row["prediction_id"]] = _map_binary_history(
                row, corrections.get(row["resolution_id"], [])
            )
    return histories


def _map_binary_history(
    original_row: sqlite3.Row, rows: list[sqlite3.Row]
) -> BinaryResolutionHistory:
    original = Resolution(
        resolution_id=int(original_row["resolution_id"]),
        prediction_id=int(original_row["prediction_id"]),
        outcome=BinaryOutcome(original_row["outcome"]),
        resolved_at=parse_utc(str(original_row["resolved_at"])),
        scoring_revision_id=int(original_row["scoring_revision_id"]),
        scoring_revision_sequence=int(original_row["scoring_revision_sequence"]),
        scoring_probability_percent=int(original_row["scoring_probability_percent"]),
        resolution_notes=_optional_string(original_row["resolution_notes"]),
        postmortem=_optional_string(original_row["postmortem"]),
        effective_resolution_at=(
            None
            if original_row["effective_resolution_at"] is None
            else parse_utc(original_row["effective_resolution_at"])
        ),
    )
    corrections = tuple(_map_binary_correction(row) for row in rows)
    return BinaryResolutionHistory(
        original=original,
        corrections=corrections,
        postmortem_completion=_map_completion(original_row),
    )


def _select_numeric_resolution_history(
    connection: sqlite3.Connection,
    prediction_id: int,
) -> NumericResolutionHistory | None:
    select_supported_contract(connection, prediction_id)
    return read_numeric_histories(connection, (prediction_id,)).get(prediction_id)


def read_numeric_histories(
    connection: sqlite3.Connection, prediction_ids: tuple[int, ...]
) -> dict[int, NumericResolutionHistory]:
    histories = {}
    for batch in id_batches(connection, prediction_ids):
        placeholders = ", ".join("?" for _ in batch)
        corrections: dict[int, list[sqlite3.Row]] = {}
        for row in connection.execute(
            f"""SELECT * FROM numeric_quantile_resolution_corrections
                WHERE numeric_resolution_id IN (SELECT id FROM numeric_resolutions WHERE prediction_id IN ({placeholders}))
                ORDER BY numeric_resolution_id, sequence""",
            batch,
        ):
            corrections.setdefault(row["numeric_resolution_id"], []).append(row)
        for row in connection.execute(
            f"""
        SELECT completion.id AS completion_id, completion.completed_at,
            resolution.id AS resolution_id,
            resolution.prediction_id,
            resolution.actual_scaled,
            resolution.resolved_at,
            resolution.quantile_revision_id AS scoring_revision_id,
            resolution.effective_resolution_at AS effective_resolution_at,
            resolution.resolution_notes,
            resolution.postmortem,
            revision.sequence AS scoring_revision_sequence,
            prediction.numeric_precision
        FROM numeric_resolutions AS resolution
        JOIN predictions AS prediction
            ON prediction.id = resolution.prediction_id
            AND prediction.prediction_type = 'numeric'
            AND prediction.status = 'resolved'
        JOIN numeric_quantile_revisions AS revision
            ON revision.prediction_id = resolution.prediction_id
            AND revision.id = resolution.quantile_revision_id
        LEFT JOIN postmortem_completions completion ON completion.prediction_id = resolution.prediction_id
        WHERE resolution.prediction_id IN ({placeholders})
        """,
            batch,
        ):
            histories[row["prediction_id"]] = _map_numeric_history(
                row, corrections.get(row["resolution_id"], [])
            )
    return histories


def _map_numeric_history(
    original_row: sqlite3.Row, rows: list[sqlite3.Row]
) -> NumericResolutionHistory:
    decimal_places = int(original_row["numeric_precision"])
    original = NumericResolution(
        resolution_id=int(original_row["resolution_id"]),
        prediction_id=int(original_row["prediction_id"]),
        actual_value=FixedPrecisionValue(
            int(original_row["actual_scaled"]),
            decimal_places,
        ),
        resolved_at=parse_utc(str(original_row["resolved_at"])),
        scoring_revision_id=int(original_row["scoring_revision_id"]),
        scoring_revision_sequence=int(original_row["scoring_revision_sequence"]),
        resolution_notes=_optional_string(original_row["resolution_notes"]),
        postmortem=_optional_string(original_row["postmortem"]),
        effective_resolution_at=parse_utc(original_row["effective_resolution_at"]),
    )
    corrections = tuple(_map_numeric_correction(row, decimal_places) for row in rows)
    return NumericResolutionHistory(
        original=original,
        corrections=corrections,
        postmortem_completion=_map_completion(original_row),
    )


def _select_invalidation_history(
    connection: sqlite3.Connection,
    prediction_id: int,
) -> InvalidationHistory | None:
    original_row = connection.execute(
        """
        SELECT invalidation.id AS invalidation_id,
               invalidation.prediction_id,
               invalidation.invalidated_at,
               invalidation.reason
        FROM prediction_invalidations AS invalidation
        JOIN predictions AS prediction
            ON prediction.id = invalidation.prediction_id
            AND prediction.status = 'invalid'
        WHERE invalidation.prediction_id = ?
        """,
        (prediction_id,),
    ).fetchone()
    if original_row is None:
        return None
    original = Invalidation(
        invalidation_id=int(original_row["invalidation_id"]),
        prediction_id=int(original_row["prediction_id"]),
        invalidated_at=parse_utc(str(original_row["invalidated_at"])),
        reason=_optional_string(original_row["reason"]),
    )
    rows = connection.execute(
        """
        SELECT *
        FROM invalidation_reason_corrections
        WHERE invalidation_id = ?
        ORDER BY sequence
        """,
        (original.invalidation_id,),
    ).fetchall()
    return InvalidationHistory(
        original=original,
        corrections=tuple(_map_invalidation_correction(row) for row in rows),
    )


def _map_binary_correction(row: sqlite3.Row) -> ResolutionCorrection:
    changed_fields = tuple(
        field
        for field, column in (
            ("outcome", "outcome_changed"),
            ("resolution_notes", "resolution_notes_changed"),
            ("postmortem", "postmortem_changed"),
        )
        if bool(row[column])
    )
    prospective = "effective_time_changed" in row.keys()  # noqa: SIM118 -- sqlite Row membership tests values.
    if prospective and row["effective_time_changed"]:
        changed_fields += ("effective_resolution_at",)
    return ResolutionCorrection(
        correction_id=int(row["id"]),
        prediction_id=int(row["prediction_id"]),
        resolution_id=int(row["resolution_id"]),
        sequence=int(row["sequence"]),
        corrected_at=parse_utc(str(row["corrected_at"])),
        old_outcome=BinaryOutcome(row["old_outcome"]),
        new_outcome=BinaryOutcome(row["new_outcome"]),
        old_resolution_notes=_optional_string(row["old_resolution_notes"]),
        new_resolution_notes=_optional_string(row["new_resolution_notes"]),
        old_postmortem=_optional_string(row["old_postmortem"]),
        new_postmortem=_optional_string(row["new_postmortem"]),
        changed_fields=changed_fields,
        correction_reason=_optional_string(row["correction_reason"]),
        old_effective_resolution_at=parse_utc(row["old_effective_resolution_at"])
        if prospective
        else None,
        new_effective_resolution_at=parse_utc(row["new_effective_resolution_at"])
        if prospective
        else None,
    )


def _map_numeric_correction(
    row: sqlite3.Row,
    decimal_places: int,
) -> NumericResolutionCorrection:
    changed_fields = tuple(
        field
        for field, column in (
            ("actual_value", "actual_value_changed"),
            ("resolution_notes", "resolution_notes_changed"),
            ("postmortem", "postmortem_changed"),
        )
        if bool(row[column])
    )
    prospective = "effective_time_changed" in row.keys()  # noqa: SIM118 -- sqlite Row membership tests values.
    if prospective and row["effective_time_changed"]:
        changed_fields += ("effective_resolution_at",)
    return NumericResolutionCorrection(
        correction_id=int(row["id"]),
        prediction_id=int(row["prediction_id"]),
        resolution_id=int(row["numeric_resolution_id"]),
        sequence=int(row["sequence"]),
        corrected_at=parse_utc(str(row["corrected_at"])),
        old_actual_value=FixedPrecisionValue(
            int(row["old_actual_scaled"]),
            decimal_places,
        ),
        new_actual_value=FixedPrecisionValue(
            int(row["new_actual_scaled"]),
            decimal_places,
        ),
        old_resolution_notes=_optional_string(row["old_resolution_notes"]),
        new_resolution_notes=_optional_string(row["new_resolution_notes"]),
        old_postmortem=_optional_string(row["old_postmortem"]),
        new_postmortem=_optional_string(row["new_postmortem"]),
        changed_fields=changed_fields,
        correction_reason=_optional_string(row["correction_reason"]),
        old_effective_resolution_at=parse_utc(row["old_effective_resolution_at"])
        if prospective
        else None,
        new_effective_resolution_at=parse_utc(row["new_effective_resolution_at"])
        if prospective
        else None,
    )


def _map_invalidation_correction(
    row: sqlite3.Row,
) -> InvalidationReasonCorrection:
    return InvalidationReasonCorrection(
        correction_id=int(row["id"]),
        prediction_id=int(row["prediction_id"]),
        invalidation_id=int(row["invalidation_id"]),
        sequence=int(row["sequence"]),
        corrected_at=parse_utc(str(row["corrected_at"])),
        old_reason=_optional_string(row["old_reason"]),
        new_reason=_optional_string(row["new_reason"]),
    )


def _map_completion(row: sqlite3.Row) -> PostmortemCompletion | None:
    if row["completion_id"] is None:
        return None
    return PostmortemCompletion(
        completion_id=int(row["completion_id"]),
        prediction_id=int(row["prediction_id"]),
        completed_at=parse_utc(str(row["completed_at"])),
    )


def _optional_string(value: object) -> str | None:
    return None if value is None else str(value)
