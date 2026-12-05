"""
CrowdSense - Module 3: Deterministic Personalized Comfort Decision Engine
Connects user sensory preferences with ML forecasts & vision estimates.
Fully explainable, deterministic, and unit-tested without LLM hallucination.
"""

import logging
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from src.personalization.profile_schema import (
    CrowdTolerance,
    PersonalComfortProfile,
    PersonalSpacePreference,
)

logger = logging.getLogger("ComfortEngine")


class ComfortAssessmentStatus(str, Enum):
    LIKELY_COMFORTABLE = "likely_comfortable"
    MODERATELY_CROWDED = "moderately_crowded"
    MAY_EXCEED_PREFERENCE = "may_exceed_preference"
    CONSIDER_VISITING_LATER = "consider_visiting_later"
    INSUFFICIENT_DATA = "insufficient_data"


class PersonalizedComfortEngine:
    """
    Evaluates venue crowd conditions against an individual's explicit comfort profile.
    Maintains strict separation between footfall counts, visual density estimates, and subjective comfort.
    """

    @classmethod
    def assess_destination_comfort(
        cls,
        user_profile: PersonalComfortProfile,
        destination_name: str,
        activity_type: str | None = None,
        planned_time: str | None = None,
        footfall_forecast: dict[str, Any] | None = None,
        image_estimate: dict[str, Any] | None = None,
        recent_observation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Computes a deterministic, explainable personalized assessment.
        """
        reasons = []
        factors_considered = []
        unavailable_factors = []

        # 1. Check Data Availability
        has_forecast = footfall_forecast is not None and "forecasted_pedestrians" in footfall_forecast
        has_image = image_estimate is not None and "estimated_people_count" in image_estimate
        has_obs = recent_observation is not None and "pedestrian_count" in recent_observation

        if not (has_forecast or has_image or has_obs):
            return {
                "destination_name": destination_name,
                "assessment_status": ComfortAssessmentStatus.INSUFFICIENT_DATA,
                "preference_match_score": 0,
                "reasons": [f"No recent crowd observations or forecasts exist for '{destination_name}'."],
                "factors_considered": [],
                "unavailable_factors": [
                    "footfall_forecast",
                    "visual_crowd_estimate",
                    "recent_observations",
                    "realtime_acoustic_decibels",
                    "physical_queue_length"
                ],
                "is_stale": False,
                "assessment_timestamp": datetime.now(timezone.utc).isoformat(),
                "disclaimer": "CrowdSense does not fabricate missing crowd observations."
            }

        # 2. Determine User's Applicable Tolerance Level
        # Activity-specific overrides general tolerance if configured
        effective_tolerance = user_profile.overall_crowd_tolerance
        if activity_type and activity_type.lower() in user_profile.activity_tolerances:
            effective_tolerance = user_profile.activity_tolerances[activity_type.lower()]
            factors_considered.append(f"activity_specific_tolerance:{activity_type.lower()}")
        else:
            factors_considered.append("overall_crowd_tolerance")

        # 3. Evaluate Footfall Forecast (if present)
        footfall_level = "unknown"
        forecast_count = None
        if has_forecast:
            forecast_count = float(footfall_forecast["forecasted_pedestrians"])
            factors_considered.append("footfall_forecast")
            if forecast_count < 500:
                footfall_level = "low"
            elif forecast_count < 1500:
                footfall_level = "moderate"
            elif forecast_count < 3500:
                footfall_level = "high"
            else:
                footfall_level = "very_high"

        # 4. Evaluate Visual Estimate (if present)
        visual_level = "unknown"
        visible_people = None
        if has_image:
            visible_people = int(image_estimate["estimated_people_count"])
            factors_considered.append("visual_crowd_estimate")
            if visible_people < 20:
                visual_level = "sparse"
            elif visible_people < 60:
                visual_level = "moderate"
            elif visible_people < 140:
                visual_level = "dense"
            else:
                visual_level = "congested"

        # 5. Core Deterministic Decision Matching
        match_score = 75  # Default baseline neutral score
        status = ComfortAssessmentStatus.LIKELY_COMFORTABLE

        if effective_tolerance == CrowdTolerance.PEACEFUL_ONLY:
            if footfall_level in ["high", "very_high"] or visual_level in ["dense", "congested"]:
                status = ComfortAssessmentStatus.MAY_EXCEED_PREFERENCE
                match_score = 25
                reasons.append("Expected crowd intensity significantly exceeds your preference for quiet, peaceful spaces.")
            elif footfall_level == "moderate" or visual_level == "moderate":
                status = ComfortAssessmentStatus.MODERATELY_CROWDED
                match_score = 55
                reasons.append("Moderate pedestrian flow expected; may feel somewhat busy for your peaceful preference.")
            else:
                status = ComfortAssessmentStatus.LIKELY_COMFORTABLE
                match_score = 95
                reasons.append("Expected footfall is light and tranquil, well-matched with your peaceful preference.")

        elif effective_tolerance in [CrowdTolerance.LOW_TOLERANCE, CrowdTolerance.UNKNOWN]:
            if footfall_level in ["high", "very_high"] or visual_level in ["dense", "congested"]:
                status = ComfortAssessmentStatus.MAY_EXCEED_PREFERENCE
                match_score = 35
                reasons.append("Bustling crowd flow expected; likely higher than your comfortable threshold.")
            elif footfall_level == "moderate" or visual_level == "moderate":
                status = ComfortAssessmentStatus.MODERATELY_CROWDED
                match_score = 65
                reasons.append("Moderate crowd activity expected; manageable but noticeably busy.")
            else:
                status = ComfortAssessmentStatus.LIKELY_COMFORTABLE
                match_score = 90
                reasons.append("Light footfall expected; comfortable for low-crowd preferences.")

        elif effective_tolerance == CrowdTolerance.MODERATE_TOLERANCE:
            if footfall_level == "very_high" or visual_level == "congested":
                status = ComfortAssessmentStatus.MAY_EXCEED_PREFERENCE
                match_score = 45
                reasons.append("Heavy peak crowd surge expected; higher than standard moderate levels.")
            elif footfall_level == "high" or visual_level == "dense":
                status = ComfortAssessmentStatus.MODERATELY_CROWDED
                match_score = 70
                reasons.append("Lively activity expected; should be acceptable for your moderate tolerance.")
            else:
                status = ComfortAssessmentStatus.LIKELY_COMFORTABLE
                match_score = 92
                reasons.append("Expected crowd levels are comfortable and within normal moderate ranges.")

        elif effective_tolerance in [CrowdTolerance.HIGH_TOLERANCE, CrowdTolerance.THRIVES_IN_CROWDS]:
            status = ComfortAssessmentStatus.LIKELY_COMFORTABLE
            match_score = 95
            if footfall_level in ["high", "very_high"]:
                reasons.append("Energetic, lively atmosphere expected; matches your high crowd tolerance.")
            else:
                reasons.append("Moderate to light activity expected; comfortable and easy to navigate.")

        # 6. Check Personal Space Buffer Warning
        if user_profile.personal_space_preference == PersonalSpacePreference.NEEDS_LARGE_BUFFER:
            factors_considered.append("personal_space_preference")
            if visual_level in ["dense", "congested"] or footfall_level in ["high", "very_high"]:
                reasons.append("Physical walking space may be constrained; personal buffer may be limited.")
                match_score = max(20, match_score - 20)
                if status == ComfortAssessmentStatus.MODERATELY_CROWDED:
                    status = ComfortAssessmentStatus.MAY_EXCEED_PREFERENCE

        # 7. Document Unavailable Sensory Dimensions Honestly
        unavailable_factors.append("realtime_acoustic_decibels")
        unavailable_factors.append("physical_queue_length")

        return {
            "destination_name": destination_name,
            "assessment_status": status,
            "preference_match_score": int(match_score),
            "reasons": reasons,
            "factors_considered": factors_considered,
            "unavailable_factors": unavailable_factors,
            "crowd_metrics_used": {
                "footfall_forecast": forecast_count,
                "footfall_intensity": footfall_level,
                "visible_people_estimate": visible_people,
                "visual_density_level": visual_level
            },
            "assessment_timestamp": datetime.now(timezone.utc).isoformat(),
            "disclaimer": "Preference match score is a heuristic decision-support indicator, not a clinical comfort probability."
        }
