"""Read access to supported five-quantile Numeric Predictions.

Mutations and immutable history live in QuantilePredictionRepository. Historical
interval-v1 tables remain migration/storage infrastructure, not a second editor.
"""

from reckonsolve.domain.predictions import NumericPrediction

from .database import Database
from .quantiles import read_latest_prediction
from .quantiles import read_prediction as read_quantile_prediction


class NumericPredictionRepository:
    """Load current Numeric detail through the supported-model database gate."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def contains(self, prediction_id: int) -> bool:
        with self._database.read_snapshot() as connection:
            return (
                connection.execute(
                    "SELECT 1 FROM prediction_forecast_contracts WHERE prediction_id = ? AND forecast_model = 'numeric-quantiles-5-v2'",
                    (prediction_id,),
                ).fetchone()
                is not None
            )

    def get_prediction(self, prediction_id: int) -> NumericPrediction | None:
        with self._database.read_snapshot() as connection:
            exists = connection.execute(
                "SELECT 1 FROM predictions WHERE id = ? AND prediction_type = 'numeric' AND id IN (SELECT prediction_id FROM prediction_forecast_contracts WHERE forecast_model = 'numeric-quantiles-5-v2')",
                (prediction_id,),
            ).fetchone()
            return (
                None
                if exists is None
                else read_quantile_prediction(connection, prediction_id)
            )

    def get_latest_prediction(self) -> NumericPrediction | None:
        with self._database.read_snapshot() as connection:
            return read_latest_prediction(connection)
