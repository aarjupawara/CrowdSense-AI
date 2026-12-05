"""
CrowdSense Backend - Conversational Onboarding Schemas
"""

from typing import Any

from pydantic import BaseModel, Field


class OnboardingStartRequest(BaseModel):
    """Payload to initiate a new onboarding dialogue."""
    user_id: str | None = Field(
        default=None,
        description="Optional client-provided user identifier. Generates UUID if omitted."
    )
    language_preference: str = Field(default="en", description="ISO 639-1 language code")


class OnboardingStartResponse(BaseModel):
    """Initial dialogue prompt returned to user."""
    conversation_id: str
    user_id: str
    assistant_message: str
    suggested_options: list[str]
    question_id: str | None = None
    target_field: str | None = None
    is_finished: bool
    current_progress: str
    unknown_fields: list[str]
    next_action: str


class OnboardingChatRequest(BaseModel):
    """User message turn submitted during onboarding."""
    conversation_id: str = Field(description="Active onboarding session ID")
    user_text: str = Field(description="Natural language user response or selected option text")


class OnboardingChatResponse(BaseModel):
    """Assistant reaction and subsequent question prompt."""
    conversation_id: str
    assistant_message: str
    suggested_options: list[str]
    question_id: str | None = None
    target_field: str | None = None
    is_finished: bool
    current_progress: str
    current_profile_summary: str | None = None
    unknown_fields: list[str]
    profile: dict[str, Any] | None = None
    next_action: str


class OnboardingCompleteResponse(BaseModel):
    """Confirmation payload upon finalized onboarding."""
    conversation_id: str
    is_finished: bool
    message: str
    profile: dict[str, Any]
