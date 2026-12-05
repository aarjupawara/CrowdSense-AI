"""
CrowdSense Backend - Footfall Forecasting Schemas
"""

from pydantic import BaseModel, Field, field_validator


class ForecastRequest(BaseModel):
    """Payload for requesting forward pedestrian footfall forecast."""
    location_name: str = Field(
        description="Name of the corridor or street (e.g. 'Grafton Street', 'Aston Quay')",
        examples=["Grafton Street", "Henry Street/Coles Lane/Dunnes"]
    )
    target_timestamp: str = Field(
        description="ISO 8601 target time for which the prediction is requested",
        examples=["2025-10-15T14:00:00"]
    )
    horizon_hours: int = Field(
        default=1,
        description="Forward forecast horizon in hours. Supported horizons: 1, 3, 6, 12, 24",
        examples=[1, 3, 6, 12, 24]
    )
    recent_counts: list[float] = Field(
        description="Historical hourly counts leading up to target forecast horizon (minimum 1 observation)",
        examples=[[320.0, 410.0, 560.0, 680.0, 720.0]]
    )
    sensor_id: str | None = Field(
        default=None,
        description="Optional sensor counter identifier if targeting a specific hardware box"
    )

    @field_validator("horizon_hours")
    @classmethod
    def validate_horizon(cls, v: int) -> int:
        supported = [1, 3, 6, 12, 24]
        if v not in supported:
            raise ValueError(f"Horizon '{v}h' is not supported. Must be one of {supported}.")
        return v


class ForecastResponse(BaseModel):
    """Structured response containing footfall forecast and uncertainty intervals."""
    location_name: str
    sensor_channel_name: str
    requested_timestamp: str
    base_observation_timestamp: str
    horizon_hours: int
    forecasted_pedestrians: float
    confidence_interval_low: float
    confidence_interval_high: float
    uncertainty_method: str
    measurement_unit: str
    model_name: str
    model_version: str
    generated_at: str
    source_period_start: str
    source_period_end: str
    latest_available_observation: str
    data_freshness: str
    status: str
    limitations: str


class ForecastModelStatusResponse(BaseModel):
    """Operational status of Engine 1."""
    model_name: str
    model_version: str
    artifact_path: str
    status: str
    horizons_supported: list[int]
    data_source: str
    data_coverage_end: str
    error: str | None = None
