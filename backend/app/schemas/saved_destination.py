"""
CrowdSense Backend - Saved Destination Schemas
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SavedDestinationCreate(BaseModel):
    """Payload to bookmark a destination."""
    destination_reference: str = Field(..., min_length=1, max_length=255, description="Location identifier or corridor name")


class SavedDestinationResponse(BaseModel):
    """Representation of a saved destination record."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    destination_reference: str
    created_at: datetime
