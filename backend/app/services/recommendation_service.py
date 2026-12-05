"""
CrowdSense Backend - Quieter-Time Recommendations Service
Explores forward forecast horizons using the QuieterTimeRecommender to identify calmer visiting times.
"""

from typing import Any

import pandas as pd

from backend.app.core.config import get_settings
from backend.app.core.exceptions import (
    InvalidRequestException,
    LocationNotFoundException,
    ProfileNotFoundException,
)
from backend.app.services.destination_service import get_destination_service
from backend.app.services.model_registry import get_model_registry
from backend.app.services.profile_service import get_profile_service
from src.personalization.profile_schema import PersonalComfortProfile
from src.personalization.recommendations import QuieterTimeRecommender


class RecommendationService:
    """Business service orchestrating quieter-time suggestions."""

    def __init__(self):
        self.settings = get_settings()
        self.registry = get_model_registry()
        self.profile_service = get_profile_service()
        self.destination_service = get_destination_service()

    def find_quieter_times(
        self,
        user_id: str,
        location_name: str,
        current_time: str,
        recent_counts: list[float],
        activity_type: str | None = None
    ) -> dict[str, Any]:
        """
        Evaluates future hours to recommend lower-density visiting windows.
        """
        # 1. Validate Location
        if not self.destination_service.is_supported_location(location_name):
            raise LocationNotFoundException(location_name)

        resolved_channel = self.destination_service.resolve_sensor_name(location_name)

        # 2. Validate Timestamp
        try:
            curr_dt = pd.to_datetime(current_time)
        except (ValueError, TypeError) as e:
            raise InvalidRequestException(
                f"Invalid current_time format: '{current_time}'. Expected ISO 8601: {e}"
            ) from e

        # 3. Validate Recent Counts
        if not recent_counts or len(recent_counts) == 0:
            raise InvalidRequestException(
                "recent_counts cannot be empty. Historical observations required to compute lag features."
            )

        # 4. Resolve User Profile
        try:
            profile = self.profile_service.get_profile(user_id)
        except ProfileNotFoundException:
            profile = PersonalComfortProfile(user_id=user_id)

        # 5. Invoke QuieterTimeRecommender
        recommender = QuieterTimeRecommender(predictor=self.registry.footfall_predictor)
        result = recommender.recommend_alternative_hours(
            user_profile=profile,
            location_name=resolved_channel,
            current_timestamp=curr_dt.isoformat(),
            recent_counts=recent_counts,
            search_horizons=self.settings.SUPPORTED_FORECAST_HORIZONS
        )

        result["user_id"] = user_id
        result["requested_location"] = location_name
        result["data_freshness"] = "historical_archive_verified"
        result["model_version"] = "1.1.0-dublin-xgb-2025"
        result["limitations"] = (
            "Recommendations are based on forecasted street-level pedestrian trends. "
            "Local real-time events, construction, or weather changes may impact conditions."
        )
        return result


_recommendation_service_instance: RecommendationService | None = None


def get_recommendation_service() -> RecommendationService:
    """Singleton getter for RecommendationService."""
    global _recommendation_service_instance
    if _recommendation_service_instance is None:
        _recommendation_service_instance = RecommendationService()
    return _recommendation_service_instance
