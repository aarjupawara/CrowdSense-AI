"""
CrowdSense Backend - Quieter-Time Recommendations Schemas
"""

from typing import Any

from pydantic import BaseModel, Field


class QuieterTimeRequest(BaseModel):
    """Payload to find calmer alternative visiting periods."""
    user_id: str = Field(description="User identifier")
    location_name: str = Field(description="Destination or street corridor")
    current_time: str = Field(description="Current reference time in ISO 8601 format")
    recent_counts: list[float] = Field(description="Recent hourly pedestrian observations")
    activity_type: str | None = Field(default=None, description="Optional activity context")


class QuieterTimeResponse(BaseModel):
    """Ranked lower-crowd alternative visiting windows."""
    user_id: str
    location_name: str
    requested_location: str
    alternatives_available: bool
    best_recommended_time: dict[str, Any] | None = None
    all_evaluated_windows: list[dict[str, Any]] = Field(default_factory=list)
    message: str | None = None
    data_freshness: str
    model_version: str
    limitations: str
