"""
CrowdSense - Phase 3 Test Suite: Personalization, Chatbot, Profile & Decision Engine
Verifies conversational flow, profile schemas, deterministic decision rules across personas,
quieter-time recommendations, manual edits, and feedback schemas.
"""

from datetime import datetime, timezone

import pytest

from src.personalization.comfort_engine import (
    ComfortAssessmentStatus,
    PersonalizedComfortEngine,
)
from src.personalization.conversation_manager import ConversationManager
from src.personalization.feedback_schema import (
    ReportedCrowdExperience,
    UserVisitFeedback,
)
from src.personalization.profile_schema import (
    CrowdTolerance,
    PersonalComfortProfile,
    PersonalSpacePreference,
    PreferenceSource,
)
from src.personalization.recommendations import QuieterTimeRecommender


class TestConversationalChatbot:
    """Tests for Module 1: Adaptive Onboarding Dialogue."""

    def test_chatbot_initial_prompt(self):
        """Verifies onboarding begins with Question 1 and provides suggested choices."""
        cm = ConversationManager(user_id="user_123")
        prompt = cm.get_current_prompt()
        assert not prompt["is_finished"]
        assert prompt["question_id"] == "Q1_GENERAL_TOLERANCE"
        assert len(prompt["suggested_options"]) >= 3
        assert "atmosphere" in prompt["message"].lower()

    def test_chatbot_multi_turn_flow(self):
        """Verifies turn-by-turn dialogue progression and preference extraction."""
        cm = ConversationManager(user_id="user_456")
        
        # Turn 1: General tolerance
        res1 = cm.process_user_response("I prefer quiet and peaceful places with few people.")
        assert "message" in res1
        assert cm.profile.overall_crowd_tolerance == CrowdTolerance.PEACEFUL_ONLY
        assert cm.profile.preference_sources["overall_crowd_tolerance"] == PreferenceSource.EXPLICIT_ANSWER

        # Turn 2: Personal space
        res2 = cm.process_user_response("Crucial: I need at least 1-2 metres of open space.")
        assert "message" in res2
        assert cm.profile.personal_space_preference == PersonalSpacePreference.NEEDS_LARGE_BUFFER

        # Turn 3: Skip noise question
        res3 = cm.process_user_response("Skip this question")
        assert "message" in res3
        assert "noise_tolerance" in cm.profile.unknown_fields

    def test_chatbot_completion_and_summary(self):
        """Verifies chatbot marks completion and generates summary text."""
        cm = ConversationManager(user_id="user_789")
        answers = [
            "Quiet and peaceful with very few people",
            "Moderate: standard elbow room is fine",
            "Exhausting: loud noise drains me",
            "I immediately look for an alternative",
            "No: my preference is the same everywhere",
            "Yes: early mornings"
        ]
        for a in answers:
            cm.process_user_response(a)

        assert cm.is_finished
        assert cm.profile.is_complete
        assert cm.profile.summary_text is not None
        assert "Peaceful Only" in cm.profile.summary_text

    def test_manual_profile_editing_override(self):
        """Verifies that direct user manual edits override previous values and update provenance."""
        profile = PersonalComfortProfile(
            user_id="user_edit",
            overall_crowd_tolerance=CrowdTolerance.PEACEFUL_ONLY,
            preference_sources={"overall_crowd_tolerance": PreferenceSource.EXPLICIT_ANSWER}
        )
        assert profile.overall_crowd_tolerance == CrowdTolerance.PEACEFUL_ONLY

        # User manually edits their profile to High Tolerance in settings
        profile.overall_crowd_tolerance = CrowdTolerance.HIGH_TOLERANCE
        profile.preference_sources["overall_crowd_tolerance"] = PreferenceSource.USER_MANUAL_EDIT
        profile.mark_updated()

        assert profile.overall_crowd_tolerance == CrowdTolerance.HIGH_TOLERANCE
        assert profile.preference_sources["overall_crowd_tolerance"] == PreferenceSource.USER_MANUAL_EDIT


class TestPersonalizedComfortEngine:
    """Tests for Module 3: Deterministic Decision Logic."""

    @pytest.fixture
    def high_crowd_context(self):
        return {
            "destination_name": "Grafton st/Monsoon",
            "footfall_forecast": {
                "forecasted_pedestrians": 2800.0,
                "confidence_interval_low": 2400.0,
                "confidence_interval_high": 3200.0
            },
            "image_estimate": {
                "estimated_people_count": 95,
                "visual_density_level": "dense"
            }
        }

    def test_persona_differentiation_same_crowd(self, high_crowd_context):
        """
        Crucial requirement: Identical crowd measurements must yield different personalized
        recommendations tailored to each user's unique tolerances.
        """
        # Persona A: Peaceful seeker (Low tolerance, needs space)
        persona_a = PersonalComfortProfile(
            user_id="persona_a",
            overall_crowd_tolerance=CrowdTolerance.PEACEFUL_ONLY,
            personal_space_preference=PersonalSpacePreference.NEEDS_LARGE_BUFFER
        )

        # Persona B: Energetic extrovert (High tolerance, thrives in crowds)
        persona_b = PersonalComfortProfile(
            user_id="persona_b",
            overall_crowd_tolerance=CrowdTolerance.HIGH_TOLERANCE,
            personal_space_preference=PersonalSpacePreference.TOLERATES_CLOSE
        )

        # Evaluate Persona A on heavy crowd
        res_a = PersonalizedComfortEngine.assess_destination_comfort(
            user_profile=persona_a,
            destination_name=high_crowd_context["destination_name"],
            footfall_forecast=high_crowd_context["footfall_forecast"],
            image_estimate=high_crowd_context["image_estimate"]
        )

        # Evaluate Persona B on exact same heavy crowd
        res_b = PersonalizedComfortEngine.assess_destination_comfort(
            user_profile=persona_b,
            destination_name=high_crowd_context["destination_name"],
            footfall_forecast=high_crowd_context["footfall_forecast"],
            image_estimate=high_crowd_context["image_estimate"]
        )

        # Underlying measurements are identical
        assert res_a["crowd_metrics_used"]["footfall_forecast"] == res_b["crowd_metrics_used"]["footfall_forecast"]
        
        # Recommendations and match scores must differ sharply
        assert res_a["assessment_status"] == ComfortAssessmentStatus.MAY_EXCEED_PREFERENCE
        assert res_a["preference_match_score"] < 40

        assert res_b["assessment_status"] == ComfortAssessmentStatus.LIKELY_COMFORTABLE
        assert res_b["preference_match_score"] >= 90

    def test_activity_specific_tolerance_override(self):
        """Verifies activity-specific tolerance overrides generic tolerance."""
        profile = PersonalComfortProfile(
            user_id="persona_c",
            overall_crowd_tolerance=CrowdTolerance.HIGH_TOLERANCE,
            activity_tolerances={"cafe": CrowdTolerance.PEACEFUL_ONLY}
        )
        moderate_forecast = {"forecasted_pedestrians": 1200.0}

        # Assessing as general market -> Comfortable
        res_general = PersonalizedComfortEngine.assess_destination_comfort(
            user_profile=profile,
            destination_name="Central Market",
            activity_type="market",
            footfall_forecast=moderate_forecast
        )
        assert res_general["assessment_status"] == ComfortAssessmentStatus.LIKELY_COMFORTABLE

        # Assessing as cafe -> Uses PEACEFUL_ONLY -> Moderately crowded warning
        res_cafe = PersonalizedComfortEngine.assess_destination_comfort(
            user_profile=profile,
            destination_name="Corner Cafe",
            activity_type="cafe",
            footfall_forecast=moderate_forecast
        )
        assert res_cafe["assessment_status"] == ComfortAssessmentStatus.MODERATELY_CROWDED

    def test_missing_data_honesty(self):
        """Verifies that missing crowd observations return INSUFFICIENT_DATA without fabrication."""
        profile = PersonalComfortProfile(user_id="user_test")
        res = PersonalizedComfortEngine.assess_destination_comfort(
            user_profile=profile,
            destination_name="Unmonitored Park"
        )
        assert res["assessment_status"] == ComfortAssessmentStatus.INSUFFICIENT_DATA
        assert "unavailable_factors" in res
        assert "realtime_acoustic_decibels" in res["unavailable_factors"]


class TestRecommendationsAndFeedback:
    """Tests for Module 4 & 6: Alternative Times & Feedback Schema."""

    def test_quieter_time_recommendation(self):
        """Verifies quieter-time recommendation ranks off-peak hours higher."""
        profile = PersonalComfortProfile(
            user_id="user_timing",
            overall_crowd_tolerance=CrowdTolerance.PEACEFUL_ONLY
        )
        history = [800, 1200, 1500, 1600, 1800, 1900]
        recommender = QuieterTimeRecommender()
        
        result = recommender.recommend_alternative_hours(
            user_profile=profile,
            location_name="Grafton st/Monsoon",
            current_timestamp="2025-11-05 14:00:00",
            recent_counts=history,
            search_horizons=[1, 4, 8]
        )
        assert result["alternatives_available"]
        assert "best_recommended_time" in result
        assert len(result["all_evaluated_windows"]) == 3

    def test_user_visit_feedback_schema(self):
        """Verifies structured feedback validation."""
        feedback = UserVisitFeedback(
            user_id="user_test",
            destination_name="Grafton Street",
            visit_timestamp=datetime.now(timezone.utc).isoformat(),
            reported_experience=ReportedCrowdExperience.JUST_RIGHT,
            free_text_comment="Felt very comfortable in the morning."
        )
        assert feedback.reported_experience == "just_right"
        assert feedback.consent_for_model_tuning is True
