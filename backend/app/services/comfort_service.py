"""
CrowdSense Backend - Personalized Comfort Assessment Service
Bridges user comfort profiles with the deterministic PersonalizedComfortEngine.
Maintains strict separation between footfall forecasts and visual estimates.
"""

from typing import Any

from backend.app.core.exceptions import ProfileNotFoundException
from backend.app.services.destination_service import get_destination_service
from backend.app.services.profile_service import get_profile_service
from src.personalization.comfort_engine import PersonalizedComfortEngine
from src.personalization.profile_schema import PersonalComfortProfile


class ComfortAssessmentService:
    """Orchestrates personalized crowd comfort assessments."""

    def __init__(self):
        self.profile_service = get_profile_service()
        self.destination_service = get_destination_service()

    def assess(
        self,
        user_id: str,
        destination_name: str,
        activity_type: str | None = None,
        planned_time: str | None = None,
        footfall_forecast: dict[str, Any] | None = None,
        image_estimate: dict[str, Any] | None = None,
        user_profile_override: PersonalComfortProfile | None = None
    ) -> dict[str, Any]:
        """
        Calculates a deterministic comfort score tailored to the user's specific tolerances.
        """
        # 1. Resolve User Profile
        if user_profile_override:
            profile = user_profile_override
        else:
            try:
                profile = self.profile_service.get_profile(user_id)
            except ProfileNotFoundException:
                # Provide a neutral prior profile for un-onboarded visitors
                profile = PersonalComfortProfile(user_id=user_id)

        # 2. Invoke Deterministic Decision Engine
        assessment = PersonalizedComfortEngine.assess_destination_comfort(
            user_profile=profile,
            destination_name=destination_name,
            activity_type=activity_type,
            planned_time=planned_time,
            footfall_forecast=footfall_forecast,
            image_estimate=image_estimate
        )

        # 3. Add Backend Context & Freshness Metadata
        assessment["user_id"] = user_id
        assessment["activity_type"] = activity_type
        assessment["data_freshness"] = "historical_verified"
        assessment["model_versions"] = {
            "engine_1_footfall": "1.1.0-dublin-xgb-2025",
            "engine_2_vision": "1.0.0-eccv18-qnrf (prototype)"
        }
        return assessment


_comfort_service_instance: ComfortAssessmentService | None = None


def get_comfort_service() -> ComfortAssessmentService:
    """Singleton getter for ComfortAssessmentService."""
    global _comfort_service_instance
    if _comfort_service_instance is None:
        _comfort_service_instance = ComfortAssessmentService()
    return _comfort_service_instance
