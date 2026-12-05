"""
CrowdSense Backend - Crowd Vision Service
Validates uploaded crowd images, manages PIL parsing, and invokes the CSRNet predictor.
Explicitly enforces the 'prototype' evaluation status and safety disclosures.
"""

import io
import logging
import time
from datetime import datetime, timezone
from typing import Any

from PIL import Image

from backend.app.core.config import get_settings
from backend.app.core.exceptions import (
    FileTooLargeException,
    InvalidImageException,
)
from backend.app.services.model_registry import get_model_registry

logger = logging.getLogger("CrowdVisionService")


class CrowdVisionService:
    """Business service orchestrating computer vision crowd density estimation."""

    def __init__(self):
        self.settings = get_settings()
        self.registry = get_model_registry()

    def estimate_from_bytes(
        self,
        image_bytes: bytes,
        filename: str | None = None,
        content_type: str | None = None,
        generate_heatmap: bool = True
    ) -> dict[str, Any]:
        """
        Validates raw image bytes and runs CSRNet inference.
        """
        # 1. Size Validation
        file_size = len(image_bytes)
        if file_size == 0:
            raise InvalidImageException("Uploaded image payload is empty (0 bytes).")

        if file_size > self.settings.MAX_UPLOAD_SIZE_BYTES:
            raise FileTooLargeException(
                max_bytes=self.settings.MAX_UPLOAD_SIZE_BYTES,
                actual_bytes=file_size
            )

        # 2. Extension & MIME Validation (if provided)
        if filename:
            ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
            if ext not in self.settings.ALLOWED_IMAGE_EXTENSIONS:
                raise InvalidImageException(
                    f"Unsupported file extension '{ext}'. Allowed extensions: {self.settings.ALLOWED_IMAGE_EXTENSIONS}"
                )

        if (
            content_type
            and content_type.lower() not in self.settings.ALLOWED_IMAGE_MIME_TYPES
            and not content_type.startswith("image/")
        ):
            raise InvalidImageException(
                f"Unsupported MIME type '{content_type}'. Allowed: {self.settings.ALLOWED_IMAGE_MIME_TYPES}"
            )

        # 3. Safe Decoding and Image Dimension Validation
        try:
            pil_img = Image.open(io.BytesIO(image_bytes))
            pil_img.verify()  # Verifies file integrity
            # Reopen after verify() as recommended by PIL
            pil_img = Image.open(io.BytesIO(image_bytes))
            orig_w, orig_h = pil_img.size
        except (OSError, ValueError) as e:
            raise InvalidImageException(
                message=f"Failed to decode image data. File appears corrupt or invalid: {e!s}"
            ) from e

        if orig_w < 32 or orig_h < 32:
            raise InvalidImageException(
                f"Image dimensions ({orig_w}x{orig_h}) are too small. Minimum supported resolution is 32x32 pixels."
            )

        # 4. Predictor Invocation & Latency Measurement
        start_time = time.perf_counter()
        predictor = self.registry.vision_predictor

        raw_pred = predictor.predict_image(
            image_input=pil_img,
            target_size=(512, 512),
            generate_heatmap=generate_heatmap
        )
        latency_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
        now_utc = datetime.now(timezone.utc).isoformat()

        # 5. Build Standard Vision Response Envelope
        return {
            "estimated_people_count": raw_pred["estimated_people_count"],
            "measurement_type": "visible_people_in_image",
            "density_heatmap": raw_pred.get("density_heatmap_base64"),
            "original_dimensions": raw_pred["original_dimensions"],
            "input_resolution": raw_pred["input_resolution"],
            "model_name": "CSRNet Dilated CNN",
            "model_version": raw_pred["model_version"],
            "generated_at": now_utc,
            "inference_latency_ms": latency_ms,
            "engine_status": "ready",
            "evaluation_status": "prototype",
            "limitations": (
                "PILOT PROTOTYPE ONLY: CSRNet model weights were trained on a synthetic calibration suite. "
                "Output reflects visible people within the uploaded image camera frame, "
                "not calibrated people/m², indoor venue occupancy, or physical queue lengths."
            )
        }


_crowd_vision_service_instance: CrowdVisionService | None = None


def get_crowd_vision_service() -> CrowdVisionService:
    """Singleton getter for CrowdVisionService."""
    global _crowd_vision_service_instance
    if _crowd_vision_service_instance is None:
        _crowd_vision_service_instance = CrowdVisionService()
    return _crowd_vision_service_instance
