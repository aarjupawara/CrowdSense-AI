"""
CrowdSense - Module 2: Structured Personal Comfort Profile Schema
Defines versioned Pydantic schemas for validated user sensory preferences, activity tolerances,
and preference sources (explicit vs inferred vs user-edited).
"""

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class CrowdTolerance(str, Enum):
    PEACEFUL_ONLY = "peaceful_only"          # Avoids crowds strictly, seeks quiet/tranquil spaces
    LOW_TOLERANCE = "low_tolerance"          # Tolerates light activity, stressed by dense crowds
    MODERATE_TOLERANCE = "moderate_tolerance"# Comfortable in everyday busy environments (standard cafes/markets)
    HIGH_TOLERANCE = "high_tolerance"        # Enjoys bustling, vibrant crowds (festivals, popular streets)
    THRIVES_IN_CROWDS = "thrives_in_crowds"  # Actively seeks dense, energetic gatherings
    UNKNOWN = "unknown"


class PersonalSpacePreference(str, Enum):
    NEEDS_LARGE_BUFFER = "needs_large_buffer"  # Distressed by proximity, needs 2m+ walking buffer
    COMFORTABLE_NORMAL = "comfortable_normal"  # Standard arm-length personal space
    TOLERATES_CLOSE = "tolerates_close"        # Comfortable in tight queues or standing close
    UNKNOWN = "unknown"


class NoiseTolerance(str, Enum):
    PREFERS_QUIET = "prefers_quiet"      # Overwhelmed by high noise, prefers acoustic calm
    MODERATE_NOISE = "moderate_noise"    # Normal background hum acceptable
    ENJOYS_LIVELY = "enjoys_lively"      # Enjoys loud music, chatter, and vibrant acoustic energy
    UNKNOWN = "unknown"


class QueueTolerance(str, Enum):
    AVOIDS_QUEUES = "avoids_queues"      # Will leave or bypass places with queues
    SHORT_QUEUES_OK = "short_queues_ok"  # Tolerates 5-10 minute wait
    PATIENT = "patient"                  # Willing to wait in lengthy queues for desired venues
    UNKNOWN = "unknown"


class EnvironmentType(str, Enum):
    INDOOR_ONLY = "indoor_only"
    OUTDOOR_PREFERRED = "outdoor_preferred"
    ANY_ENVIRONMENT = "any_environment"
    UNKNOWN = "unknown"


class TimePreference(str, Enum):
    EARLY_MORNING = "early_morning"  # 06:00 - 10:00
    MIDDAY = "midday"                # 11:00 - 14:00
    AFTERNOON = "afternoon"          # 14:00 - 17:00
    EVENING = "evening"              # 18:00 - 21:00
    LATE_NIGHT = "late_night"        # 21:00+
    NO_PREFERENCE = "no_preference"


class PreferenceSource(str, Enum):
    EXPLICIT_ANSWER = "explicit_answer"
    INFERRED_BY_LLM = "inferred_by_llm"
    USER_MANUAL_EDIT = "user_manual_edit"


class PersonalComfortProfile(BaseModel):
    """
    Structured, versioned representation of an individual's crowd comfort preferences.
    """
    user_id: str = Field(description="Unique user identifier")
    profile_version: str = Field(default="1.0.0", description="Schema version")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    # Core Sensory & Space Dimensions
    overall_crowd_tolerance: CrowdTolerance = Field(default=CrowdTolerance.UNKNOWN)
    personal_space_preference: PersonalSpacePreference = Field(default=PersonalSpacePreference.UNKNOWN)
    noise_tolerance: NoiseTolerance = Field(default=NoiseTolerance.UNKNOWN)
    queue_tolerance: QueueTolerance = Field(default=QueueTolerance.UNKNOWN)
    preferred_environment: EnvironmentType = Field(default=EnvironmentType.UNKNOWN)
    preferred_visit_times: list[TimePreference] = Field(default_factory=list)

    # Activity-Specific Nuances (e.g., {'cafe': 'low_tolerance', 'concert': 'high_tolerance'})
    activity_tolerances: dict[str, CrowdTolerance] = Field(default_factory=dict)

    # Optional quantitative ceiling
    optional_max_crowd_threshold: int | None = Field(default=None, description="Optional upper count threshold")

    # Provenance tracking: distinguishes direct user answers from LLM inferences
    preference_sources: dict[str, PreferenceSource] = Field(default_factory=dict)
    unknown_fields: list[str] = Field(default_factory=list)
    is_complete: bool = Field(default=False)
    summary_text: str | None = Field(default=None)

    def mark_updated(self):
        self.updated_at = datetime.now(timezone.utc).isoformat()
