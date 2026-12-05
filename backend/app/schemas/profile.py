"""
CrowdSense Backend - Profile Schemas
"""


from pydantic import BaseModel

from src.personalization.profile_schema import (
    CrowdTolerance,
    EnvironmentType,
    NoiseTolerance,
    PersonalSpacePreference,
    QueueTolerance,
    TimePreference,
)


class ProfilePatchRequest(BaseModel):
    """Payload for partial user updates to comfort tolerances."""
    overall_crowd_tolerance: CrowdTolerance | None = None
    personal_space_preference: PersonalSpacePreference | None = None
    noise_tolerance: NoiseTolerance | None = None
    queue_tolerance: QueueTolerance | None = None
    preferred_environment: EnvironmentType | None = None
    preferred_visit_times: list[TimePreference] | None = None
    activity_tolerances: dict[str, CrowdTolerance] | None = None
    optional_max_crowd_threshold: int | None = None


class ProfileSummaryResponse(BaseModel):
    """Executive natural language comfort profile summary."""
    user_id: str
    summary_text: str
    overall_crowd_tolerance: CrowdTolerance
    personal_space_preference: PersonalSpacePreference
    is_complete: bool
    updated_at: str
