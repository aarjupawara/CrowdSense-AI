"""
CrowdSense - Module 1: Adaptive Question Strategy & Conversational Flow
Defines interview categories, suggested responses, and dynamic follow-up selection.
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class QuestionItem:
    question_id: str
    category: str
    question_text: str
    suggested_options: list[str]
    target_field: str
    description: str


# Core Question Bank
ONBOARDING_QUESTIONS: list[QuestionItem] = [
    QuestionItem(
        question_id="Q1_GENERAL_TOLERANCE",
        category="general_tolerance",
        question_text="When you go out for leisure, shopping, or dining, what kind of atmosphere feels most comfortable to you?",
        suggested_options=[
            "Quiet and peaceful with very few people",
            "Moderate activity with gentle background energy",
            "Lively and bustling with lots of people",
            "Depends on the place"
        ],
        target_field="overall_crowd_tolerance",
        description="Assesses high-level baseline tolerance for public density."
    ),
    QuestionItem(
        question_id="Q2_PERSONAL_SPACE",
        category="personal_space",
        question_text="How important is having personal physical buffer space around you when walking or sitting?",
        suggested_options=[
            "Crucial: I need at least 1-2 metres of open space to feel calm",
            "Moderate: Standard elbow room is fine, but bumping into others bothers me",
            "Low: I don't mind standing shoulder-to-shoulder in tight spaces",
            "Skip this question"
        ],
        target_field="personal_space_preference",
        description="Identifies spatial buffer sensitivity."
    ),
    QuestionItem(
        question_id="Q3_NOISE_ENVIRONMENT",
        category="noise",
        question_text="How do high ambient noise levels (loud chatter, clatter, music) affect your experience?",
        suggested_options=[
            "Exhausting: Loud noise drains me quickly and makes me leave",
            "Acceptable: Normal busy hum is fine for an hour or two",
            "Energizing: I enjoy vibrant, loud, bustling environments",
            "Skip this question"
        ],
        target_field="noise_tolerance",
        description="Detects acoustic sensory overwhelm."
    ),
    QuestionItem(
        question_id="Q4_QUEUE_TOLERANCE",
        category="queues",
        question_text="If your chosen cafe, restaurant, or venue has a queue to enter or order, how do you usually react?",
        suggested_options=[
            "I immediately look for an alternative",
            "I'm fine waiting 5-10 minutes if it moves steadily",
            "I don't mind waiting in long lines",
            "Skip this question"
        ],
        target_field="queue_tolerance",
        description="Evaluates impatience / stress regarding waiting in lines."
    ),
    QuestionItem(
        question_id="Q5_ACTIVITY_NUANCES",
        category="activities",
        question_text="Are there specific places where you feel differently? For example, do you prefer quiet cafes but enjoy busy markets?",
        suggested_options=[
            "Yes: I like quiet cafes/restaurants but tolerate busy markets",
            "Yes: I enjoy concerts/events, but daily errands must be quiet",
            "No: My comfort preference is the same everywhere",
            "Skip this question"
        ],
        target_field="activity_tolerances",
        description="Captures activity-specific context."
    ),
    QuestionItem(
        question_id="Q6_TIME_PREFERENCE",
        category="time",
        question_text="Do you intentionally prefer visiting places during specific quieter hours?",
        suggested_options=[
            "Yes: Early mornings or off-peak weekday afternoons",
            "Yes: Evenings after the rush has passed",
            "No: I visit whenever it fits my schedule",
            "Skip this question"
        ],
        target_field="preferred_visit_times",
        description="Identifies schedule flexibility for quieter-time recommendations."
    )
]


class QuestionStrategy:
    """Selects the next most relevant question dynamically based on conversation state."""

    @staticmethod
    def get_next_question(
        asked_ids: list[str],
        discovered_fields: dict[str, Any]
    ) -> QuestionItem | None:
        """
        Determines the next question to pose to the user.
        Adapts dynamically to skipped or answered topics.
        """
        for q in ONBOARDING_QUESTIONS:
            if q.question_id not in asked_ids:
                # Check if the target field is already known from free-text
                if q.target_field in discovered_fields and discovered_fields[q.target_field] != "unknown":
                    continue
                return q
        return None
