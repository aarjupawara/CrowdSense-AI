"""
CrowdSense Backend - Crowd Vision Schemas
"""


from pydantic import BaseModel, Field


class VisionEstimateResponse(BaseModel):
    """Estimated person count and density overlay for an uploaded crowd image."""
    estimated_people_count: int = Field(description="Total visible individuals detected in image")
    measurement_type: str = Field(
        default="visible_people_in_image",
        description="Explicit measurement semantics distinguishing image counts from venue capacity"
    )
    density_heatmap: str | None = Field(
        default=None,
        description="Base64-encoded PNG density heatmap overlay data URI"
    )
    original_dimensions: dict[str, int] = Field(description="Original width and height in pixels")
    input_resolution: list[int] = Field(description="Resolution fed into CSRNet grid")
    model_name: str
    model_version: str
    generated_at: str
    inference_latency_ms: float
    engine_status: str
    evaluation_status: str = Field(
        default="prototype",
        description="Explicit disclaimer status: prototype, calibration-only"
    )
    limitations: str


class VisionModelStatusResponse(BaseModel):
    """Operational status and experimental disclaimer for Engine 2."""
    model_name: str
    model_version: str
    artifact_path: str
    status: str
    evaluation_status: str
    training_stage: str
    disclaimer: str
    error: str | None = None
