"""
CrowdSense API v1 - Footfall Forecasting Endpoints
"""


from fastapi import APIRouter, Depends

from backend.app.schemas.destination import DestinationResponse
from backend.app.schemas.forecast import (
    ForecastModelStatusResponse,
    ForecastRequest,
    ForecastResponse,
)
from backend.app.services.footfall_service import FootfallService, get_footfall_service
from backend.app.services.model_registry import ModelRegistry, get_model_registry

router = APIRouter()


@router.get("/locations", response_model=list[DestinationResponse], summary="List supported forecast corridors")
def list_forecast_locations(
    service: FootfallService = Depends(get_footfall_service)
) -> list[DestinationResponse]:
    """Returns all verified Dublin pedestrian counter locations available for forecasting."""
    return service.get_supported_locations()


@router.post("/predict", response_model=ForecastResponse, summary="Generate pedestrian footfall forecast")
def predict_footfall(
    request: ForecastRequest,
    service: FootfallService = Depends(get_footfall_service)
) -> ForecastResponse:
    """
    Generates forward pedestrian forecast for 1, 3, 6, 12, or 24 hours.
    Requires recent historical observations leading up to the forecast timestamp.
    """
    result = service.predict(
        location_name=request.location_name,
        target_timestamp=request.target_timestamp,
        horizon_hours=request.horizon_hours,
        recent_counts=request.recent_counts,
        sensor_id=request.sensor_id
    )
    return ForecastResponse(**result)


@router.get("/model-status", response_model=ForecastModelStatusResponse, summary="Inspect footfall model status")
def get_footfall_model_status(
    registry: ModelRegistry = Depends(get_model_registry)
) -> ForecastModelStatusResponse:
    """Inspects Engine 1 (XGBoost) artifact availability and data freshness metadata."""
    status_info = registry.check_footfall_status()
    return ForecastModelStatusResponse(**status_info)
