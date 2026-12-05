"""
CrowdSense Backend - Model Registry & Lifecycle Manager
Manages lazy-loading, health inspection, and status reporting for ML models.
Ensures missing optional models (like CSRNet checkpoint) do not crash the application.
"""

import logging
from typing import Any

from backend.app.core.config import get_settings
from src.models.crowd_vision.predict import CrowdVisionPredictor
from src.models.footfall.predict import FootfallPredictor

logger = logging.getLogger("ModelRegistry")


class ModelRegistry:
    """
    Centralized registry for ML models and predictors.
    Supports lazy instantiation and runtime status inspection.
    """

    def __init__(self):
        self.settings = get_settings()
        self._footfall_predictor: FootfallPredictor | None = None
        self._vision_predictor: CrowdVisionPredictor | None = None

        self._footfall_initialized: bool = False
        self._footfall_error: str | None = None

        self._vision_initialized: bool = False
        self._vision_error: str | None = None

    @property
    def footfall_predictor(self) -> FootfallPredictor:
        """Returns or lazily loads the footfall forecasting predictor."""
        if self._footfall_predictor is None and not self._footfall_error:
            try:
                model_path = self.settings.MODEL_ARTIFACT_DIRECTORY / "footfall" / "footfall_model.joblib"
                if not model_path.exists():
                    self._footfall_error = f"Model artifact not found at {model_path}"
                    logger.warning(self._footfall_error)
                else:
                    logger.info("Initializing FootfallPredictor from registry...")
                    self._footfall_predictor = FootfallPredictor(model_path=model_path)
                    self._footfall_initialized = True
            except (RuntimeError, OSError, ValueError) as e:
                self._footfall_error = f"Initialization error: {e!s}"
                logger.error(f"Failed to initialize FootfallPredictor: {e}")

        if self._footfall_predictor is None:
            from backend.app.core.exceptions import ModelUnavailableException
            raise ModelUnavailableException(
                model_name="FootfallPredictor",
                reason=self._footfall_error or "Model not loaded"
            )
        return self._footfall_predictor

    @property
    def vision_predictor(self) -> CrowdVisionPredictor:
        """Returns or lazily loads the crowd vision predictor."""
        if self._vision_predictor is None and not self._vision_error:
            try:
                ckpt_path = self.settings.MODEL_ARTIFACT_DIRECTORY / "crowd_vision" / "csrnet_checkpoint.pth"
                if not ckpt_path.exists():
                    logger.warning(f"CSRNet weights not found at {ckpt_path}. Operating in unweighted prototype mode.")
                logger.info("Initializing CrowdVisionPredictor from registry...")
                self._vision_predictor = CrowdVisionPredictor(checkpoint_path=ckpt_path)
                self._vision_initialized = True
            except (RuntimeError, OSError, ValueError) as e:
                self._vision_error = f"Initialization error: {e!s}"
                logger.error(f"Failed to initialize CrowdVisionPredictor: {e}")

        if self._vision_predictor is None:
            from backend.app.core.exceptions import ModelUnavailableException
            raise ModelUnavailableException(
                model_name="CrowdVisionPredictor",
                reason=self._vision_error or "Vision model unavailable"
            )
        return self._vision_predictor

    def set_footfall_predictor(self, predictor: Any) -> None:
        """Allows injecting mock predictors for testing."""
        self._footfall_predictor = predictor
        self._footfall_initialized = True
        self._footfall_error = None

    def set_vision_predictor(self, predictor: Any) -> None:
        """Allows injecting mock vision predictors for testing."""
        self._vision_predictor = predictor
        self._vision_initialized = True
        self._vision_error = None

    def check_footfall_status(self) -> dict[str, Any]:
        """Inspects availability and metadata of Engine 1."""
        model_path = self.settings.MODEL_ARTIFACT_DIRECTORY / "footfall" / "footfall_model.joblib"
        is_available = model_path.exists()
        return {
            "model_name": "XGBoost Footfall Regressor",
            "model_version": "1.1.0-dublin-xgb-2025",
            "artifact_path": str(model_path),
            "status": "ready" if is_available else "unavailable",
            "horizons_supported": self.settings.SUPPORTED_FORECAST_HORIZONS,
            "data_source": "Smart Dublin Pedestrian Counters (CC-BY 4.0)",
            "data_coverage_end": self.settings.DUBLIN_DATA_END_DATE,
            "error": self._footfall_error
        }

    def check_vision_status(self) -> dict[str, Any]:
        """Inspects availability and metadata of Engine 2."""
        ckpt_path = self.settings.MODEL_ARTIFACT_DIRECTORY / "crowd_vision" / "csrnet_checkpoint.pth"
        is_available = ckpt_path.exists()
        return {
            "model_name": "CSRNet Dilated CNN",
            "model_version": "1.0.0-eccv18-qnrf",
            "artifact_path": str(ckpt_path),
            "status": "ready" if is_available else "unavailable",
            "evaluation_status": "prototype",
            "training_stage": "calibration_suite_only",
            "disclaimer": "Pilot calibration weights only. Full UCF-QNRF benchmark GPU training pending. Measures visible people in frame, not venue occupancy.",
            "error": self._vision_error
        }

    def get_system_readiness(self) -> dict[str, Any]:
        """Calculates global application readiness and degradation status."""
        footfall_status = self.check_footfall_status()
        vision_status = self.check_vision_status()

        footfall_ready = footfall_status["status"] == "ready"
        vision_ready = vision_status["status"] == "ready"

        # Footfall is critical for core functionality; vision is experimental/optional
        is_ready = footfall_ready
        overall_status = "healthy"
        if not vision_ready:
            overall_status = "degraded (vision unavailable)"
        if not footfall_ready:
            overall_status = "unavailable (footfall missing)"

        return {
            "application_ready": is_ready,
            "overall_status": overall_status,
            "models": {
                "footfall_forecasting": footfall_status,
                "crowd_vision": vision_status
            }
        }


# Singleton registry instance
_registry_instance: ModelRegistry | None = None


def get_model_registry() -> ModelRegistry:
    """Returns singleton ModelRegistry instance."""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = ModelRegistry()
    return _registry_instance
