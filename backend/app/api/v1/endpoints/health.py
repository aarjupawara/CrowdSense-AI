"""
CrowdSense API v1 - System Health and Readiness Endpoints
"""

from fastapi import APIRouter, Depends

from backend.app.core.config import Settings, get_settings
from backend.app.database.session import check_database_connectivity
from backend.app.schemas.common import HealthResponse, ReadinessResponse
from backend.app.services.model_registry import ModelRegistry, get_model_registry

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def get_health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Returns basic service alive status and environment."""
    return HealthResponse(
        status="healthy",
        application=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV
    )


@router.get("/ready", response_model=ReadinessResponse, tags=["Health"])
def get_readiness(registry: ModelRegistry = Depends(get_model_registry)) -> ReadinessResponse:
    """Checks operational readiness of application, database, and critical ML models."""
    readiness = registry.get_system_readiness()
    db_status = check_database_connectivity()

    # Application readiness strictly requires both operational models and database connectivity
    app_ready = bool(readiness["application_ready"] and db_status.get("connected", False))

    if not db_status.get("connected", False):
        overall = "unavailable" if not readiness.get("application_ready") else "degraded"
    else:
        overall = readiness["overall_status"]

    return ReadinessResponse(
        application_ready=app_ready,
        overall_status=overall,
        models=readiness["models"],
        database=db_status
    )


@router.get("/system/status", tags=["Health"])
def get_system_status(
    registry: ModelRegistry = Depends(get_model_registry),
    settings: Settings = Depends(get_settings)
):
    """Provides comprehensive diagnostic view of backend runtime, database, paths, and models."""
    readiness = registry.get_system_readiness()
    db_status = check_database_connectivity()

    app_ready = bool(readiness["application_ready"] and db_status.get("connected", False))
    overall = readiness["overall_status"] if db_status.get("connected", False) else "degraded"

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "database": {
            "connected": db_status.get("connected", False),
            "dialect": db_status.get("dialect", "unknown"),
            "database": db_status.get("database", "unknown"),
            "url": settings.masked_database_url,
            "latency_ms": db_status.get("latency_ms"),
            "error": db_status.get("error")
        },
        "project_root": str(settings.PROJECT_ROOT_PATH),
        "data_directory": str(settings.DATA_DIRECTORY),
        "model_artifact_directory": str(settings.MODEL_ARTIFACT_DIRECTORY),
        "overall_status": overall,
        "application_ready": app_ready,
        "models": readiness["models"],
        "limits": {
            "max_upload_size_mb": settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024),
            "allowed_extensions": settings.ALLOWED_IMAGE_EXTENSIONS,
            "supported_horizons": settings.SUPPORTED_FORECAST_HORIZONS
        }
    }
