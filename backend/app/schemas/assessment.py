"""
CrowdSense Backend - Comfort Assessment Record Schemas
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AssessmentRecordResponse(BaseModel):
    """Historical persisted comfort assessment record."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    destination_reference: str
    activity_type: str | None = None
    planned_time: datetime | None = None
    assessment_status: str
    preference_match_score: float
    reasons: list[str] = Field(default_factory=list)
    factors_considered: list[str] = Field(default_factory=list)
    unavailable_factors: list[str] = Field(default_factory=list)
    evidence_metadata: dict[str, Any] = Field(default_factory=dict)
    model_versions: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
