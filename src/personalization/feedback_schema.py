"""
CrowdSense - Module 6: User Crowd Experience Feedback Schema
Stores retrospective post-visit user reports to support future preference adaptation.
Completely separated from core ML training data to prevent unverified data pollution.
"""

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class ReportedCrowdExperience(str, Enum):
    MUCH_QUIETER = "much_quieter"          # Place was noticeably calmer than expected
    JUST_RIGHT = "just_right"              # Crowd conditions felt ideal
    MORE_CROWDED = "more_crowded"          # Moderately busier than anticipated
    EXTREMELY_CROWDED = "extremely_crowded"# Uncomfortably overcrowded or overwhelming


class UserVisitFeedback(BaseModel):
    """
    Structured schema capturing post-visit empirical feedback from authenticated users.
    """
    model_config = ConfigDict(use_enum_values=True)

    feedback_id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: str = Field(description="Identifier of reporting user")
    destination_name: str = Field(description="Venue, street, or destination visited")
    visit_timestamp: str = Field(description="ISO 8601 timestamp of the actual visit")
    expected_assessment_status: str | None = Field(default=None, description="System's prior prediction status")
    reported_experience: ReportedCrowdExperience = Field(description="User's subjective assessment")
    free_text_comment: str | None = Field(default=None, max_length=1000)
    consent_for_model_tuning: bool = Field(default=True, description="Explicit privacy consent")
    submitted_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
