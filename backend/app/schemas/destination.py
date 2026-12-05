"""
CrowdSense Backend - Destination Metadata Schemas
"""

from pydantic import BaseModel, Field


class DestinationResponse(BaseModel):
    """Verified Dublin destination and pedestrian counter corridor."""
    destination_id: str
    name: str = Field(description="Display name of street or junction")
    sensor_channel_name: str = Field(description="Official sensor data column name")
    latitude: float
    longitude: float
    city: str
    country: str
    setup_date: str
    has_live_sensor: bool
    has_historical_data: bool
    data_freshness: str
    supported_for_forecast: bool
    data_source: str
