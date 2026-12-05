"""
CrowdSense API v1 - Crowd Vision Endpoints
"""

from fastapi import APIRouter, Depends, File, Form, UploadFile

from backend.app.schemas.vision import VisionEstimateResponse, VisionModelStatusResponse
from backend.app.services.crowd_vision_service import (
    CrowdVisionService,
    get_crowd_vision_service,
)
from backend.app.services.model_registry import ModelRegistry, get_model_registry

router = APIRouter()


@router.post("/estimate", response_model=VisionEstimateResponse, summary="Estimate crowd count and generate heatmap from image")
async def estimate_crowd_from_image(
    file: UploadFile = File(..., description="Crowd image file (JPEG, PNG, WebP up to 10MB)"),
    generate_heatmap: bool = Form(default=True, description="Whether to render Base64 density heatmap overlay"),
    service: CrowdVisionService = Depends(get_crowd_vision_service)
) -> VisionEstimateResponse:
    """
    Accepts an uploaded crowd image, verifies structure, and computes head counts and density heatmap.
    NOTE: Engine 2 operates under 'prototype' evaluation status (calibration pilot weights).
    """
    contents = await file.read()
    result = service.estimate_from_bytes(
        image_bytes=contents,
        filename=file.filename,
        content_type=file.content_type,
        generate_heatmap=generate_heatmap
    )
    return VisionEstimateResponse(**result)


@router.get("/model-status", response_model=VisionModelStatusResponse, summary="Inspect crowd vision model status")
def get_vision_model_status(
    registry: ModelRegistry = Depends(get_model_registry)
) -> VisionModelStatusResponse:
    """Inspects Engine 2 (CSRNet) artifact availability, prototype status, and limitations."""
    status_info = registry.check_vision_status()
    return VisionModelStatusResponse(**status_info)
