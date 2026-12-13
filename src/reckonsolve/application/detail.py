"""Collect Adaptive Detail sections from one admitted read session."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from reckonsolve.analytics.quantiles import (
    QuantileScorecard,
    resolved_quantile_scorecard,
)
from reckonsolve.analytics.trajectory import TrajectoryScorecard, trajectory_scorecard
from reckonsolve.domain.attention import DashboardPrediction
from reckonsolve.domain.predictions import (
    BinaryResolutionHistory,
    DefinitionChange,
    ForecastReviewTimelineEvent,
    ForecastRevision,
    ForecastTimelineEvent,
    InvalidationHistory,
    NumericPrediction,
    NumericResolutionHistory,
    PredictionDetail,
    TimelineEvent,
)
from reckonsolve.domain.quantiles import (
    QuantileDefinition,
    QuantileRevision,
    QuantileTimelineEvent,
)

from .errors import ApplicationError

if TYPE_CHECKING:
    from .predictions import PredictionOperations


def _capture[T](read: Callable[[], T]) -> T | ApplicationError:
    """Keep the desktop's independent section errors, never hide storage faults."""
    try:
        return read()
    except ApplicationError as error:
        return error.with_traceback(None)


def require_section[T](value: T | ApplicationError) -> T:
    if isinstance(value, ApplicationError):
        raise value
    return value


@dataclass(frozen=True, slots=True)
class DetailSections:
    definitions: tuple[DefinitionChange, ...] | ApplicationError
    timeline: tuple[TimelineEvent | QuantileTimelineEvent, ...] | ApplicationError
    revisions: tuple[ForecastRevision | QuantileRevision, ...] | ApplicationError
    resolution: (
        BinaryResolutionHistory | NumericResolutionHistory | ApplicationError | None
    )
    invalidation: InvalidationHistory | ApplicationError | None
    scorecard: TrajectoryScorecard | QuantileScorecard | ApplicationError | None

    def attention_item(
        self, prediction: PredictionDetail | NumericPrediction
    ) -> DashboardPrediction:
        reviews = (
            event.created_at
            for event in require_section(self.timeline)
            if isinstance(event, ForecastReviewTimelineEvent)
            or (isinstance(event, QuantileTimelineEvent) and event.kind == "review")
        )
        return DashboardPrediction(
            prediction_id=prediction.prediction_id,
            question=prediction.question,
            probability_percent=None,
            status=prediction.status,
            latest_revision_at=require_section(self.revisions)[-1].created_at,
            latest_review_at=max(reviews, default=None),
            expected_resolution=prediction.expected_resolution,
            forecast_contract=prediction.forecast_contract,
        )


def collect_sections(
    operations: "PredictionOperations", prediction: PredictionDetail | NumericPrediction
) -> DetailSections:
    identifier = prediction.prediction_id
    numeric = isinstance(prediction, NumericPrediction)
    definitions = _capture(lambda: operations.list_definition_changes(identifier))
    timeline = _capture(
        lambda: (
            operations.list_numeric_timeline(identifier)
            if numeric
            else operations.list_timeline(identifier)
        )
    )
    if isinstance(timeline, ApplicationError):
        # A failed Timeline must not take the independent chart down with it.
        revisions = _capture(
            lambda: (
                operations.list_numeric_forecast_revisions(identifier)
                if numeric
                else operations.list_forecast_revisions(identifier)
            )
        )
    elif numeric:
        revisions = tuple(
            event.revision for event in timeline if event.kind == "forecast"
        )
    else:
        revisions = tuple(
            ForecastRevision(
                event.revision_id,
                identifier,
                event.probability_percent,
                event.sequence,
                event.created_at,
                event.rationale,
            )
            for event in timeline
            if isinstance(event, ForecastTimelineEvent)
        )
    resolution = invalidation = scorecard = None
    if prediction.resolution is not None:
        resolution = _capture(
            lambda: (
                operations.get_numeric_resolution_history(identifier)
                if numeric
                else operations.get_binary_resolution_history(identifier)
            )
        )
        if isinstance(resolution, ApplicationError) or isinstance(
            revisions, ApplicationError
        ):
            scorecard = _capture(
                lambda: operations.get_prediction_scorecard(identifier)
            )
        elif numeric:
            definition = QuantileDefinition(
                prediction.unit, prediction.decimal_places, prediction.value_constraint
            )
            scorecard = resolved_quantile_scorecard(
                prediction.forecast_contract, definition, revisions, resolution
            )
        else:
            scorecard = trajectory_scorecard(
                prediction.forecast_contract, revisions, resolution
            )
    elif prediction.invalidation is not None:
        invalidation = _capture(lambda: operations.get_invalidation_history(identifier))
    return DetailSections(
        definitions, timeline, revisions, resolution, invalidation, scorecard
    )
