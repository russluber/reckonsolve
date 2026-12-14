"""Shared binary Brier mathematics and final-probability calibration bins."""

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction

from reckonsolve.domain.predictions import BinaryOutcome


def exact_brier_score(probability_percent: int, outcome: BinaryOutcome) -> Fraction:
    """Shared exact Brier loss for trajectory and One-Shot contracts."""
    _validate_observation(probability_percent, outcome)
    return (Fraction(probability_percent, 100) - int(outcome is BinaryOutcome.YES)) ** 2


def _validate_observation(probability_percent: int, outcome: BinaryOutcome) -> None:
    if type(probability_percent) is not int or not 0 <= probability_percent <= 100:
        raise ValueError("Probability must be a whole number from 0 through 100.")
    if not isinstance(outcome, BinaryOutcome):
        raise TypeError("Outcome must be Yes or No.")


@dataclass(frozen=True, slots=True)
class CalibrationBin:
    """One fixed calibration band, occupied or empty."""

    lower_percent: int
    upper_percent: int
    count: int
    mean_forecast_percent: float | None
    yes_count: int

    @property
    def observed_yes_percent(self) -> float | None:
        return 100 * self.yes_count / self.count if self.count else None

    @property
    def label(self) -> str:
        """Return the exact inclusive whole-number range shown to the user."""

        return f"{self.lower_percent}-{self.upper_percent}%"


def calibration_bins(
    observations: Iterable[tuple[int, BinaryOutcome]],
) -> tuple[CalibrationBin, ...]:
    """Use the established 0–9, …, 90–100 percent bins for validated forecasts."""
    counts = [0] * 10
    totals = [0] * 10
    yes_counts = [0] * 10
    for probability, outcome in observations:
        _validate_observation(probability, outcome)
        index = min(probability // 10, 9)
        counts[index] += 1
        totals[index] += probability
        yes_counts[index] += outcome is BinaryOutcome.YES
    return tuple(
        CalibrationBin(
            index * 10,
            100 if index == 9 else index * 10 + 9,
            count,
            totals[index] / count if count else None,
            yes_counts[index],
        )
        for index, count in enumerate(counts)
    )


def brier_score(probability_percent: int, outcome: BinaryOutcome) -> float:
    """Calculate binary Brier loss on the 0-through-1 scale."""

    if (
        isinstance(probability_percent, bool)
        or not isinstance(probability_percent, int)
        or not 0 <= probability_percent <= 100
    ):
        raise ValueError("Probability must be a whole number from 0 through 100.")
    if not isinstance(outcome, BinaryOutcome):
        raise TypeError("Outcome must be Yes or No.")
    probability = probability_percent / 100
    observed = 1.0 if outcome is BinaryOutcome.YES else 0.0
    return (probability - observed) ** 2
