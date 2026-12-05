"""
CrowdSense Backend Tests - Crowd Vision API Endpoints
"""

import io

from fastapi.testclient import TestClient
from PIL import Image

from backend.app.services.model_registry import get_model_registry


def _create_test_image_bytes(format="JPEG", size=(100, 100), color="blue") -> bytes:
    """Helper creating valid in-memory image bytes."""
    img = Image.new("RGB", size, color=color)
    buf = io.BytesIO()
    img.save(buf, format=format)
    buf.seek(0)
    return buf.read()


def test_vision_estimate_valid_image(client: TestClient):
    """Verifies valid JPEG upload returns count, heatmap, and prototype evaluation status."""
    img_bytes = _create_test_image_bytes(format="JPEG", size=(128, 128))
    files = {"file": ("test_crowd.jpg", img_bytes, "image/jpeg")}
    data = {"generate_heatmap": "true"}

    response = client.post("/api/v1/vision/estimate", files=files, data=data)
    assert response.status_code == 200, response.text
    res = response.json()
    assert "estimated_people_count" in res
    assert res["measurement_type"] == "visible_people_in_image"
    assert res["evaluation_status"] == "prototype"
    assert "density_heatmap" in res
    assert res["density_heatmap"].startswith("data:image/png;base64,")
    assert res["original_dimensions"] == {"width": 128, "height": 128}
    assert "PILOT PROTOTYPE ONLY" in res["limitations"]


def test_vision_corrupt_image(client: TestClient):
    """Verifies that un-parseable corrupt file data returns HTTP 400."""
    corrupt_bytes = b"NOT_A_VALID_IMAGE_HEADER_RANDOM_GARBAGE"
    files = {"file": ("corrupt.jpg", corrupt_bytes, "image/jpeg")}

    response = client.post("/api/v1/vision/estimate", files=files)
    assert response.status_code == 400
    err = response.json()
    assert err["error"]["code"] == "INVALID_IMAGE_FILE"


def test_vision_unsupported_extension(client: TestClient):
    """Verifies that unsupported file extensions return HTTP 400."""
    fake_bytes = b"Executable fake binary"
    files = {"file": ("malicious.exe", fake_bytes, "application/octet-stream")}

    response = client.post("/api/v1/vision/estimate", files=files)
    assert response.status_code == 400
    err = response.json()
    assert err["error"]["code"] == "INVALID_IMAGE_FILE"


def test_vision_file_too_large(client: TestClient, monkeypatch):
    """Verifies that an image exceeding size limit returns HTTP 413."""
    from backend.app.core.config import get_settings
    settings = get_settings()
    # Temporarily set max upload to 100 bytes to test ceiling without allocating 10MB in test
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_BYTES", 100)

    large_bytes = _create_test_image_bytes(format="JPEG", size=(200, 200))
    files = {"file": ("large.jpg", large_bytes, "image/jpeg")}

    response = client.post("/api/v1/vision/estimate", files=files)
    assert response.status_code == 413
    err = response.json()
    assert err["error"]["code"] == "FILE_TOO_LARGE"


def test_vision_model_status_endpoint(client: TestClient):
    """Verifies that GET /api/v1/vision/model-status discloses prototype and calibration limitations."""
    response = client.get("/api/v1/vision/model-status")
    assert response.status_code == 200
    data = response.json()
    assert data["model_name"] == "CSRNet Dilated CNN"
    assert data["evaluation_status"] == "prototype"
    assert data["training_stage"] == "calibration_suite_only"
    assert "disclaimer" in data


def test_vision_mock_predictor_adapter(client: TestClient, mock_vision_predictor):
    """Verifies dependency injection of mock vision predictor."""
    registry = get_model_registry()
    orig_predictor = registry._vision_predictor
    try:
        registry.set_vision_predictor(mock_vision_predictor)
        img_bytes = _create_test_image_bytes()
        files = {"file": ("crowd.jpg", img_bytes, "image/jpeg")}

        response = client.post("/api/v1/vision/estimate", files=files)
        assert response.status_code == 200
        res = response.json()
        assert res["estimated_people_count"] == 42
        assert res["model_version"] == "1.0.0-mock"
    finally:
        registry.set_vision_predictor(orig_predictor)
