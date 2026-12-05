"""
CrowdSense Backend - Footfall Forecasting Service
Integrates the existing FootfallPredictor ML engine with API validation,
location verification, and historical data freshness disclosures.
"""

import logging
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from backend.app.core.config import get_settings
from backend.app.core.exceptions import (
    InvalidRequestException,
    LocationNotFoundException,
    UnsupportedHorizonException,
)
from backend.app.services.destination_service import get_destination_service
from backend.app.services.model_registry import get_model_registry

logger = logging.getLogger("FootfallService")


class FootfallService:
    """Business service orchestrating pedestrian footfall predictions."""

    def __init__(self):
        self.settings = get_settings()
        self.registry = get_model_registry()
        self.destination_service = get_destination_service()

    def get_supported_locations(self) -> list[dict[str, Any]]:
        """Returns list of supported sensor corridors with location metadata."""
        return self.destination_service.list_destinations()

    def predict(
        self,
        location_name: str,
        target_timestamp: str,
        horizon_hours: int = 1,
        recent_counts: list[float] | None = None,
        sensor_id: str | None = None
    ) -> dict[str, Any]:
        """
        Validates request and generates multi-horizon pedestrian footfall forecast.
        """
        # 1. Validate Horizon
        if horizon_hours not in self.settings.SUPPORTED_FORECAST_HORIZONS:
            raise UnsupportedHorizonException(
                horizon=horizon_hours,
                supported=self.settings.SUPPORTED_FORECAST_HORIZONS
            )

        # 2. Validate Location
        if not self.destination_service.is_supported_location(location_name):
            raise LocationNotFoundException(location_name)

        # Map display name to standardized sensor name
        resolved_channel = self.destination_service.resolve_sensor_name(location_name)

        # 3. Validate Timestamp
        try:
            target_dt = pd.to_datetime(target_timestamp)
        except (ValueError, TypeError) as e:
            raise InvalidRequestException(
                message=f"Invalid target_timestamp format: '{target_timestamp}'. Expected ISO 8601.",
                details={"error": str(e)}
            ) from e

        # 4. Validate Recent Counts (Historical Lag Inputs)
        # If client does not provide recent counts, provide reasonable recent historical default
        # or require at least 1 observation
        if not recent_counts or len(recent_counts) == 0:
            raise InvalidRequestException(
                message="recent_counts is required to compute causal lag features. Provide historical counts leading up to target_timestamp.",
                details={"required_minimum_counts": 1}
            )

        # 5. Query Model Predictor
        predictor = self.registry.footfall_predictor
        # Predictor calculates base_timestamp + horizon_hours = forecast_timestamp.
        # If target_timestamp is the intended forecast_timestamp, base_timestamp = target_timestamp - horizon_hours
        base_dt = target_dt - pd.Timedelta(hours=horizon_hours)

        raw_pred = predictor.predict_next_hours(
            location_name=resolved_channel,
            current_timestamp=base_dt,
            recent_counts=recent_counts,
            horizon_hours=horizon_hours
        )

        now_utc = datetime.now(timezone.utc).isoformat()

        # 6. Build Comprehensive Response Schema
        return {
            "location_name": location_name,
            "sensor_channel_name": resolved_channel,
            "requested_timestamp": target_dt.isoformat(),
            "base_observation_timestamp": base_dt.isoformat(),
            "horizon_hours": horizon_hours,
            "forecasted_pedestrians": raw_pred["forecasted_pedestrians"],
            "confidence_interval_low": raw_pred["confidence_interval_low"],
            "confidence_interval_high": raw_pred["confidence_interval_high"],
            "uncertainty_method": raw_pred["uncertainty_method"],
            "measurement_unit": raw_pred["unit"],
            "model_name": raw_pred["model_type"],
            "model_version": raw_pred["model_version"],
            "generated_at": now_utc,
            "source_period_start": self.settings.DUBLIN_DATA_START_DATE,
            "source_period_end": self.settings.DUBLIN_DATA_END_DATE,
            "latest_available_observation": self.settings.DUBLIN_DATA_END_DATE,
            "data_freshness": "historical_archive_2023_2025",
            "status": "forecast_generated",
            "limitations": (
                "Forecast predicts pedestrian street flow through counter corridor; "
                "does not measure physical indoor venue occupancy or live instantaneous density. "
                "Dataset ends on 2025-12-31."
            )
        }


_footfall_service_instance: FootfallService | None = None


def get_footfall_service() -> FootfallService:
    """Singleton getter for FootfallService."""
    global _footfall_service_instance
    if _footfall_service_instance is None:
        _footfall_service_instance = FootfallService()
    return _footfall_service_instance
