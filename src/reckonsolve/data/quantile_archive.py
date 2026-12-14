"""Current quantile summaries from stored cohort identity in the caller's snapshot."""

import sqlite3
from datetime import date

from reckonsolve.clock import parse_utc
from reckonsolve.domain.browser import PredictionBrowserItem
from reckonsolve.domain.predictions import (
    FixedPrecisionValue,
    PredictionStatus,
    PredictionType,
)
from reckonsolve.domain.quantiles import FiveQuantiles

from .forecast_contracts import (
    map_stored_contract,
    quantile_tables_exist,
)
from .terminal_history import read_numeric_histories


def read_archive(
    connection: sqlite3.Connection,
    tags_by_prediction: dict[int, list[str]],
    *,
    prediction_ids: tuple[int, ...] | None = None,
) -> tuple[PredictionBrowserItem, ...]:
    """Read inside the caller's whole-archive-validated transaction."""
    if not quantile_tables_exist(connection):
        return ()
    scope = ""
    if prediction_ids is not None:
        scope = f"AND p.id IN ({','.join('?' for _ in prediction_ids)})"
    rows = connection.execute(
        f"""
        SELECT p.*, c.forecast_model, c.scoring_contract, c.forecast_deadline_at,
               a.resolved_at, a.actual_scaled, a.postmortem, s.id AS skipped,
               EXISTS (SELECT 1 FROM numeric_quantile_resolution_corrections
                       WHERE numeric_resolution_id = a.id) AS corrected,
               r.created_at AS revision_at,
               r.q05_scaled, r.q25_scaled, r.q50_scaled, r.q75_scaled, r.q95_scaled,
               (SELECT MAX(created_at) FROM forecast_reviews WHERE prediction_id = p.id) AS review_at,
               (SELECT invalidated_at FROM prediction_invalidations WHERE prediction_id = p.id) AS invalid_at
        FROM predictions p
        JOIN prediction_forecast_contracts c ON c.prediction_id = p.id
        JOIN numeric_quantile_revisions r ON r.prediction_id = p.id
        LEFT JOIN numeric_resolutions a ON a.prediction_id = p.id
        LEFT JOIN postmortem_completions s ON s.prediction_id = p.id
        WHERE c.forecast_model = 'numeric-quantiles-5-v2'
          AND r.sequence = (SELECT MAX(sequence) FROM numeric_quantile_revisions WHERE prediction_id = p.id)
          {scope}
        ORDER BY p.created_at DESC, p.id DESC
    """,
        prediction_ids or (),
    ).fetchall()
    # Uncorrected summaries need no scoring anchor or revision chain.
    # Retain full domain replay for the corrections that determine current facts.
    histories = read_numeric_histories(
        connection, tuple(row["id"] for row in rows if row["corrected"])
    )
    result = []
    for row in rows:
        actual = None
        postmortem = row["postmortem"]
        if row["corrected"]:
            resolution = histories[row["id"]].effective
            actual, postmortem = resolution.actual_value, resolution.postmortem
        elif row["actual_scaled"] is not None:
            actual = FixedPrecisionValue(row["actual_scaled"], row["numeric_precision"])
        tags = tuple(tags_by_prediction.get(row["id"], ()))
        result.append(
            PredictionBrowserItem(
                prediction_id=row["id"],
                question=row["question"],
                probability_percent=None,
                status=PredictionStatus(row["status"]),
                created_at=parse_utc(row["created_at"]),
                latest_revision_at=parse_utc(row["revision_at"]),
                expected_resolution=date.fromisoformat(row["expected_resolution"])
                if row["expected_resolution"]
                else None,
                latest_review_at=parse_utc(row["review_at"])
                if row["review_at"]
                else None,
                terminal_decision_at=parse_utc(row["resolved_at"])
                if row["resolved_at"]
                else (parse_utc(row["invalid_at"]) if row["invalid_at"] else None),
                tags=tags,
                prediction_type=PredictionType.NUMERIC,
                numeric_unit=row["numeric_unit"],
                numeric_actual_value=actual,
                needs_postmortem=bool(
                    row["resolved_at"] and not postmortem and row["skipped"] is None
                ),
                forecast_contract=map_stored_contract(row),
                numeric_quantiles=FiveQuantiles(
                    *(
                        FixedPrecisionValue(
                            row[f"q{level:02}_scaled"], row["numeric_precision"]
                        )
                        for level in (5, 25, 50, 75, 95)
                    )
                ),
            )
        )
    return tuple(result)
