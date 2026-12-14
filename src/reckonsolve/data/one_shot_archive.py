"""Minimal current summaries needed to reopen an individually usable One-Shot."""

import sqlite3
from datetime import date

from reckonsolve.clock import parse_utc
from reckonsolve.domain.browser import PredictionBrowserItem
from reckonsolve.domain.one_shot import OneShotRecord


def read_archive(
    connection: sqlite3.Connection,
    *,
    one_shots: dict[int, OneShotRecord],
    tags_by_prediction: dict[int, list[str]],
    prediction_ids: tuple[int, ...] | None = None,
) -> tuple[PredictionBrowserItem, ...]:
    if not one_shots:
        return ()
    result = []
    scope = ""
    if prediction_ids is not None:
        scope = f"WHERE p.id IN ({','.join('?' for _ in prediction_ids)})"
    for row in connection.execute(
        f"""SELECT p.*, i.invalidated_at, s.id AS skipped
        FROM predictions p
        JOIN one_shot_forecast_times t ON t.prediction_id = p.id
        LEFT JOIN prediction_invalidations i ON i.prediction_id = p.id
        LEFT JOIN postmortem_completions s ON s.prediction_id = p.id
        {scope}
        ORDER BY p.id""",
        prediction_ids or (),
    ):
        identifier = row["id"]
        record = one_shots[identifier]
        contract = record.contract
        tags = tuple(tags_by_prediction.get(identifier, ()))
        result.append(
            PredictionBrowserItem(
                prediction_id=identifier,
                question=row["question"],
                probability_percent=record.effective.probability_percent,
                status=record.status,
                created_at=record.recorded_at,
                latest_revision_at=record.recorded_at,
                expected_resolution=date.fromisoformat(row["expected_resolution"])
                if row["expected_resolution"]
                else None,
                terminal_decision_at=record.answer_recorded_at
                or (
                    parse_utc(row["invalidated_at"]) if row["invalidated_at"] else None
                ),
                needs_postmortem=record.answer_recorded_at is not None
                and not record.effective.postmortem
                and row["skipped"] is None,
                tags=tags,
                prediction_type=contract.prediction_type,
                forecast_contract=contract,
                numeric_unit=row["numeric_unit"],
                numeric_quantiles=record.effective.quantiles,
                numeric_actual_value=record.effective.answer
                if record.definition
                else None,
            )
        )
    return tuple(result)
