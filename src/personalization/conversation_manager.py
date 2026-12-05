"""
CrowdSense - Module 1: Conversational Comfort Assistant & State Orchestrator
Provides adaptive conversation management, structured preference extraction, and mock/LLM modes.
"""

import logging
from typing import Any
from uuid import uuid4

from src.personalization.profile_schema import (
    CrowdTolerance,
    NoiseTolerance,
    PersonalComfortProfile,
    PersonalSpacePreference,
    PreferenceSource,
    QueueTolerance,
    TimePreference,
)
from src.personalization.question_strategy import (
    QuestionItem,
    QuestionStrategy,
)

logger = logging.getLogger("ConversationManager")


class MockLLMProvider:
    """
    High-fidelity local deterministic NLP extraction engine.
    Used for local development, unit tests, and offline mode without requiring paid API keys.
    """

    @staticmethod
    def extract_preference_from_text(question_id: str, user_text: str) -> dict[str, Any]:
        """Maps free-text or selected options to structured profile dimensions."""
        text = user_text.lower().strip()
        extracted = {}

        # Handle Skip
        if "skip" in text:
            return {"skipped": True}

        if question_id == "Q1_GENERAL_TOLERANCE":
            if any(w in text for w in ["peaceful", "quiet", "very few", "calm", "solitude", "hate crowd", "dislike crowd"]):
                extracted["overall_crowd_tolerance"] = CrowdTolerance.PEACEFUL_ONLY
            elif any(w in text for w in ["bustling", "lively", "lots of people", "love crowd", "energetic"]):
                extracted["overall_crowd_tolerance"] = CrowdTolerance.HIGH_TOLERANCE
            elif any(w in text for w in ["moderate", "medium", "gentle", "some people", "normal"]):
                extracted["overall_crowd_tolerance"] = CrowdTolerance.MODERATE_TOLERANCE
            else:
                extracted["overall_crowd_tolerance"] = CrowdTolerance.MODERATE_TOLERANCE

        elif question_id == "Q2_PERSONAL_SPACE":
            if any(w in text for w in ["crucial", "buffer", "1-2 metre", "space to walk", "bumping", "need space"]):
                extracted["personal_space_preference"] = PersonalSpacePreference.NEEDS_LARGE_BUFFER
            elif any(w in text for w in ["shoulder", "don't mind", "tight", "close"]):
                extracted["personal_space_preference"] = PersonalSpacePreference.TOLERATES_CLOSE
            else:
                extracted["personal_space_preference"] = PersonalSpacePreference.COMFORTABLE_NORMAL

        elif question_id == "Q3_NOISE_ENVIRONMENT":
            if any(w in text for w in ["exhausting", "loud noise drains", "prefers quiet", "overwhelm", "too loud"]):
                extracted["noise_tolerance"] = NoiseTolerance.PREFERS_QUIET
            elif any(w in text for w in ["energizing", "enjoy vibrant", "loud music", "bustling"]):
                extracted["noise_tolerance"] = NoiseTolerance.ENJOYS_LIVELY
            else:
                extracted["noise_tolerance"] = NoiseTolerance.MODERATE_NOISE

        elif question_id == "Q4_QUEUE_TOLERANCE":
            if any(w in text for w in ["immediately", "alternative", "avoid", "hate waiting", "no queue"]):
                extracted["queue_tolerance"] = QueueTolerance.AVOIDS_QUEUES
            elif any(w in text for w in ["long line", "patient", "wait as long"]):
                extracted["queue_tolerance"] = QueueTolerance.PATIENT
            else:
                extracted["queue_tolerance"] = QueueTolerance.SHORT_QUEUES_OK

        elif question_id == "Q5_ACTIVITY_NUANCES":
            act_dict = {}
            if "cafe" in text:
                act_dict["cafe"] = CrowdTolerance.PEACEFUL_ONLY if ("quiet" in text or "peace" in text) else CrowdTolerance.MODERATE_TOLERANCE
            if "market" in text:
                act_dict["market"] = CrowdTolerance.HIGH_TOLERANCE if ("busy" in text or "tolerate" in text or "enjoy" in text) else CrowdTolerance.MODERATE_TOLERANCE
            if "concert" in text or "festival" in text:
                act_dict["concert"] = CrowdTolerance.HIGH_TOLERANCE
            if not act_dict:
                act_dict["general"] = CrowdTolerance.MODERATE_TOLERANCE
            extracted["activity_tolerances"] = act_dict

        elif question_id == "Q6_TIME_PREFERENCE":
            time_list = []
            if any(w in text for w in ["morning", "early"]):
                time_list.append(TimePreference.EARLY_MORNING)
            if any(w in text for w in ["afternoon", "weekday"]):
                time_list.append(TimePreference.AFTERNOON)
            if any(w in text for w in ["evening", "after the rush"]):
                time_list.append(TimePreference.EVENING)
            if not time_list:
                time_list.append(TimePreference.NO_PREFERENCE)
            extracted["preferred_visit_times"] = time_list

        return extracted


class ConversationManager:
    """
    Orchestrates the onboarding dialogue turn-by-turn.
    Maintains conversational memory, queries question strategy, and compiles the PersonalComfortProfile.
    """

    def __init__(self, user_id: str, conversation_id: str | None = None):
        self.user_id = user_id
        self.conversation_id = conversation_id or str(uuid4())
        self.profile = PersonalComfortProfile(user_id=user_id)
        self.asked_question_ids: list[str] = []
        self.dialogue_history: list[dict[str, str]] = []
        self.current_question: QuestionItem | None = None
        self.is_finished: bool = False
        self.llm_provider = MockLLMProvider()

        # Start by selecting the first question
        self._advance_question()

    def _advance_question(self):
        """Pulls the next unasked question from strategy."""
        next_q = QuestionStrategy.get_next_question(
            asked_ids=self.asked_question_ids,
            discovered_fields=self.profile.model_dump()
        )
        if next_q is None:
            self.is_finished = True
            self.profile.is_complete = True
            self._compile_summary()
        self.current_question = next_q

    def get_current_prompt(self) -> dict[str, Any]:
        """Returns the current active question and suggested options for client display."""
        if self.is_finished or self.current_question is None:
            return {
                "conversation_id": self.conversation_id,
                "is_finished": True,
                "message": "Thank you! Your personalized CrowdSense profile has been compiled.",
                "profile": self.profile.model_dump(),
                "suggested_options": []
            }

        return {
            "conversation_id": self.conversation_id,
            "is_finished": False,
            "question_id": self.current_question.question_id,
            "message": self.current_question.question_text,
            "suggested_options": self.current_question.suggested_options,
            "target_field": self.current_question.target_field
        }

    def process_user_response(self, user_text: str) -> dict[str, Any]:
        """
        Receives the user's natural language or option selection, extracts preferences,
        updates the profile, and advances the dialogue.
        """
        if self.is_finished:
            return self.get_current_prompt()

        current_q = self.current_question
        self.dialogue_history.append({"role": "user", "text": user_text, "question_id": current_q.question_id})
        self.asked_question_ids.append(current_q.question_id)

        # 1. NLP Extraction
        extraction = self.llm_provider.extract_preference_from_text(current_q.question_id, user_text)

        # 2. Update Profile with Provenance
        if extraction.get("skipped"):
            self.profile.unknown_fields.append(current_q.target_field)
            logger.info(f"User skipped {current_q.target_field}.")
        else:
            for field_name, value in extraction.items():
                if hasattr(self.profile, field_name):
                    setattr(self.profile, field_name, value)
                    self.profile.preference_sources[field_name] = PreferenceSource.EXPLICIT_ANSWER

        self.profile.mark_updated()

        # 3. Advance to Next Question
        self._advance_question()
        return self.get_current_prompt()

    def _compile_summary(self):
        """Constructs a natural language summary of the discovered profile."""
        lines = []
        lines.append(f"Overall Tolerance: {self.profile.overall_crowd_tolerance.value.replace('_', ' ').title()}")
        lines.append(f"Personal Space: {self.profile.personal_space_preference.value.replace('_', ' ').title()}")
        lines.append(f"Noise Tolerance: {self.profile.noise_tolerance.value.replace('_', ' ').title()}")
        lines.append(f"Queue Tolerance: {self.profile.queue_tolerance.value.replace('_', ' ').title()}")
        if self.profile.preferred_visit_times:
            times = ", ".join([t.value.replace("_", " ").title() for t in self.profile.preferred_visit_times])
            lines.append(f"Preferred Visiting Times: {times}")
        self.profile.summary_text = " | ".join(lines)
