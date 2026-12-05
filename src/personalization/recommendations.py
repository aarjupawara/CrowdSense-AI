"""
CrowdSense - Module 4: Quieter-Time Recommendations Engine
Identifies supported alternative visiting times when footfall forecasts predict calmer conditions.
"""

import logging
from typing import Any

import pandas as pd

from src.models.footfall.predict import FootfallPredictor
from src.personalization.comfort_engine import PersonalizedComfortEngine
from src.personalization.profile_schema import PersonalComfortProfile

logger = logging.getLogger(__name__)


class QuieterTimeRecommender:
    """
    Generates ranked alternative visiting windows using the Footfall Forecasting Engine.
    """

    def __init__(self, predictor: FootfallPredictor | None = None):
        self.predictor = predictor or FootfallPredictor()

    def recommend_alternative_hours(
        self,
        user_profile: PersonalComfortProfile,
        location_name: str,
        current_timestamp: str,
        recent_counts: list[float],
        search_horizons: list[int] | None = None,
    ) -> dict[str, Any]:
        """
        Explores candidate forecast horizons and identifies optimal low-crowd periods.
        """
        if search_horizons is None:
            search_horizons = [1, 2, 3, 4, 6, 8, 12]
        curr_ts = pd.to_datetime(current_timestamp)
        evaluations = []

        for h in search_horizons:
            try:
                forecast = self.predictor.predict_next_hours(
                    location_name=location_name,
                    current_timestamp=curr_ts,
                    recent_counts=recent_counts,
                    horizon_hours=h
                )
                assessment = PersonalizedComfortEngine.assess_destination_comfort(
                    user_profile=user_profile,
                    destination_name=location_name,
                    footfall_forecast=forecast
                )
                evaluations.append({
                    "horizon_hours": h,
                    "target_timestamp": forecast["forecast_timestamp"],
                    "forecasted_count": forecast["forecasted_pedestrians"],
                    "match_score": assessment["preference_match_score"],
                    "status": assessment["assessment_status"],
                    "reason": assessment["reasons"][0] if assessment["reasons"] else "Calm conditions expected."
                })
            except (ValueError, KeyError, RuntimeError) as exc:
                logger.debug("Horizon %d failed: %s", h, exc)
                continue

        if not evaluations:
            return {
                "location_name": location_name,
                "alternatives_available": False,
                "message": f"Could not generate forecast alternatives for '{location_name}'.",
                "recommended_times": []
            }

        # Rank by highest preference match score and lowest predicted footfall
        ranked = sorted(evaluations, key=lambda x: (-x["match_score"], x["forecasted_count"]))

        return {
            "location_name": location_name,
            "base_timestamp": curr_ts.isoformat(),
            "alternatives_available": True,
            "best_recommended_time": ranked[0],
            "all_evaluated_windows": ranked,
            "disclaimer": "Alternative times are based on statistical footfall forecasts within the model's horizon."
        }
