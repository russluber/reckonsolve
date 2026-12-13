"""One-Shot row mapping and validated replay, without transaction ownership."""

import sqlite3
from collections.abc import Iterator
from dataclasses import replace
from datetime import datetime
from itertools import groupby

from reckonsolve.clock import parse_utc
from reckonsolve.domain.forecast_contracts import ForecastContract
from reckonsolve.domain.one_shot import (
    OneShotCorrection,
    OneShotRecord,
    OneShotSourceAction,
    OneShotValues,
    ReportedTime,
)
from reckonsolve.domain.predictions import (
    BinaryOutcome,
    FixedPrecisionValue,
    PredictionStatus,
)
from reckonsolve.domain.quantiles import (
    FiveQuantiles,
    NumericValueConstraint,
    QuantileDefinition,
)


def _reported_columns(value: ReportedTime | None) -> tuple[str | None, int, int | None]:
    return (
        (None, 0, None)
        if value is None
        else (
            value.wall_time.isoformat(timespec="minutes"),
            int(value.approximate),
            value.offset_minutes,
        )
    )


def _snapshot(values: OneShotValues) -> tuple[object, ...]:
    return (
        values.probability_percent,
        *(
            (v.scaled_value for v in values.quantiles.values)
            if values.quantiles
            else (None,) * 5
        ),
        *_reported_columns(values.forecast_reported),
        values.answer.value if isinstance(values.answer, BinaryOutcome) else None,
        values.answer.scaled_value
        if isinstance(values.answer, FixedPrecisionValue)
        else None,
        *_reported_columns(values.reveal_reported),
        values.resolution_notes,
        values.postmortem,
    )


def _values(row: sqlite3.Row, precision: int | None, prefix: str = "") -> OneShotValues:
    def reported(kind: str) -> ReportedTime | None:
        wall = row[f"{prefix}{kind}_wall"]
        approximate = row[f"{prefix}{kind}_approximate"]
        offset = row[f"{prefix}{kind}_offset"]
        if approximate not in (0, 1) or (
            wall is None and (approximate != 0 or offset is not None)
        ):
            raise ValueError("Reported time metadata is inconsistent.")
        return (
            None
            if wall is None
            else ReportedTime(
                datetime.fromisoformat(wall),
                bool(approximate),
                offset,
            )
        )

    quantiles = (
        None
        if precision is None
        else FiveQuantiles(
            *(
                FixedPrecisionValue(row[f"{prefix}q{q:02}_scaled"], precision)
                for q in (5, 25, 50, 75, 95)
            )
        )
    )
    outcome, actual = row[prefix + "outcome"], row[prefix + "actual_scaled"]
    answer = (
        BinaryOutcome(outcome)
        if outcome is not None
        else (FixedPrecisionValue(actual, precision) if actual is not None else None)
    )
    return OneShotValues(
        row[prefix + "probability_percent"],
        quantiles,
        answer,
        reported("forecast"),
        reported("reveal"),
        row[prefix + "resolution_notes"],
        row[prefix + "postmortem"],
    )


def _rows(connection: sqlite3.Connection, sql: str, params: tuple) -> sqlite3.Cursor:
    cursor = connection.cursor()
    cursor.row_factory = sqlite3.Row
    return cursor.execute(sql, params)


def one_shot_rows(
    connection: sqlite3.Connection, prediction_id: int | None = None
) -> Iterator[
    tuple[sqlite3.Row, sqlite3.Row | None, sqlite3.Row | None, tuple[sqlite3.Row, ...]]
]:
    """Stream one owner at a time. Corrections never multiply the two snapshots."""
    params = () if prediction_id is None else (prediction_id,)
    parents = _rows(
        connection,
        """
        SELECT p.prediction_type, c.forecast_model, c.scoring_contract,
               c.forecast_deadline_at, c.prediction_id, p.numeric_precision,
               p.numeric_unit, p.created_at, p.status, p.metadata_version,
               d.value_constraint,
               CASE WHEN p.numeric_precision IS NULL THEN r.resolved_at
                    ELSE n.resolved_at END AS answered_at
        FROM prediction_forecast_contracts c
        LEFT JOIN predictions p ON p.id = c.prediction_id
        LEFT JOIN numeric_quantile_definitions d ON d.prediction_id = c.prediction_id
        LEFT JOIN resolutions r ON r.prediction_id = c.prediction_id
        LEFT JOIN numeric_resolutions n ON n.prediction_id = c.prediction_id
        WHERE c.forecast_model IN ('binary-one-shot-v1', 'numeric-one-shot-5-v1')
        """
        + (" AND c.prediction_id = ?" if params else "")
        + " ORDER BY c.prediction_id",
        params,
    )
    order = (" WHERE prediction_id = ?" if params else "") + " ORDER BY prediction_id"
    originals = _rows(
        connection, "SELECT * FROM one_shot_original_facts" + order, params
    )
    effective = _rows(
        connection, "SELECT * FROM one_shot_effective_facts" + order, params
    )
    corrections = groupby(
        _rows(
            connection,
            "SELECT * FROM one_shot_corrections" + order + ", sequence",
            params,
        ),
        key=lambda row: row["prediction_id"],
    )
    owner, rows = next(corrections, (None, ()))
    for parent in parents:
        identifier = parent["prediction_id"]
        history = ()
        if owner == identifier:
            history = tuple(rows)
            owner, rows = next(corrections, (None, ()))
        yield parent, next(originals, None), next(effective, None), history
    if (
        owner is not None
        or next(originals, None) is not None
        or next(effective, None) is not None
    ):
        raise ValueError("Unmatched One-Shot facts.")


def read_one_shot(
    connection: sqlite3.Connection, prediction_id: int, contract: ForecastContract
) -> OneShotRecord:
    (rows,) = one_shot_rows(connection, prediction_id)
    return replay_one_shot(contract, *rows)


def replay_one_shot(
    contract: ForecastContract,
    parent: sqlite3.Row,
    original_row: sqlite3.Row | None,
    effective_row: sqlite3.Row | None,
    correction_rows: tuple[sqlite3.Row, ...],
) -> OneShotRecord:
    prediction_id = parent["prediction_id"]
    precision = parent["numeric_precision"]
    definition = None
    if precision is not None:
        definition = QuantileDefinition(
            parent["numeric_unit"],
            precision,
            NumericValueConstraint(parent["value_constraint"]),
        )
    if (
        original_row is None
        or original_row["prediction_id"] != prediction_id
        or effective_row is None
        or effective_row["prediction_id"] != prediction_id
    ):
        raise ValueError("A complete One-Shot original forecast is required.")
    original = _values(original_row, precision)
    original.validate_contract(contract, definition)
    corrections = tuple(
        OneShotCorrection(
            row["id"],
            row["sequence"],
            _values(row, precision, "old_"),
            _values(row, precision, "new_"),
            parse_utc(row["corrected_at"]),
            row["note"],
            OneShotSourceAction(row["source_action"])
            if "source_action" in row.keys()  # noqa: SIM118 - sqlite3.Row membership tests values.
            else OneShotSourceAction.TRANSCRIPTION,
        )
        for row in correction_rows
    )
    effective = _values(effective_row, precision)
    effective.validate_contract(contract, definition)
    recorded = parse_utc(parent["created_at"])
    answer_time = parent["answered_at"]
    answered = None if answer_time is None else parse_utc(answer_time)
    # Replay independently of the SQL effective projection to detect malformed
    # imported/tampered chains before they can be scored or copied by backup.
    current = replace(
        original,
        answer=None,
        reveal_reported=None,
        resolution_notes=None,
        postmortem=None,
    )
    previous_time = recorded
    for sequence, correction in enumerate(corrections, 1):
        if current.answer is None and correction.before.answer is not None:
            current = replace(
                current,
                answer=original.answer,
                reveal_reported=original.reveal_reported,
                resolution_notes=original.resolution_notes,
                postmortem=original.postmortem,
            )
        correction.before.validate_contract(contract, definition)
        correction.after.validate_contract(contract, definition)
        if (
            correction.sequence != sequence
            or correction.before != current
            or correction.before == correction.after
            or (correction.before.answer is None) != (correction.after.answer is None)
            or correction.corrected_at < previous_time
            or (
                correction.before.answer is not None
                and (answered is None or correction.corrected_at < answered)
            )
            or (
                correction.before.answer is None
                and answered is not None
                and correction.corrected_at > answered
            )
        ):
            raise ValueError("One-Shot correction history is inconsistent.")
        current = correction.after
        previous_time = correction.corrected_at
    if current.answer is None and original.answer is not None:
        current = replace(
            current,
            answer=original.answer,
            reveal_reported=original.reveal_reported,
            resolution_notes=original.resolution_notes,
            postmortem=original.postmortem,
        )
    status = PredictionStatus(parent["status"])
    if (
        current != effective
        or (status is PredictionStatus.RESOLVED) != (original.answer is not None)
        or (answered is not None and answered < recorded)
    ):
        raise ValueError("One-Shot original and effective facts are inconsistent.")
    return OneShotRecord(
        prediction_id,
        contract,
        definition,
        status,
        recorded,
        answered,
        parent["metadata_version"],
        original,
        effective,
        corrections,
    )
