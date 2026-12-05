"""
CrowdSense Backend Tests - Middleware and Error Handling Standardization
"""

from fastapi.testclient import TestClient

from backend.app.services.model_registry import get_model_registry


def test_request_id_middleware_generated(client: TestClient):
    """Verifies that every response contains a generated X-Request-ID header."""
    response = client.get("/health")
    assert response.status_code == 200
    assert "X-Request-ID" in response.headers
    assert len(response.headers["X-Request-ID"]) > 10


def test_request_id_middleware_propagated(client: TestClient):
    """Verifies that an incoming X-Request-ID is preserved and echoed back."""
    custom_id = "trace-uuid-12345-abcdef"
    response = client.get("/health", headers={"X-Request-ID": custom_id})
    assert response.status_code == 200
    assert response.headers.get("X-Request-ID") == custom_id


def test_standard_404_error_envelope(client: TestClient):
    """Verifies that undefined routes return standardized error JSON envelope."""
    response = client.get("/api/v1/non_existent_route")
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"]["code"] == "RESOURCE_NOT_FOUND"
    assert "request_id" in data["error"]


def test_standard_422_validation_error_envelope(client: TestClient):
    """Verifies that Pydantic body validation failures return structured error envelope."""
    response = client.post("/api/v1/forecast/predict", json={})
    assert response.status_code == 422
    data = response.json()
    assert "error" in data
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "validation_errors" in data["error"]["details"]
    assert len(data["error"]["details"]["validation_errors"]) > 0


def test_model_unavailable_exception_handling(client: TestClient):
    """Verifies that ModelUnavailableException triggers HTTP 503 with standard envelope."""
    registry = get_model_registry()
    orig_predictor = registry._footfall_predictor
    orig_error = registry._footfall_error

    try:
        registry._footfall_predictor = None
        registry._footfall_error = "Checkpoint deleted for maintenance"

        payload = {
            "location_name": "Grafton Street",
            "target_timestamp": "2025-10-15T15:00:00",
            "horizon_hours": 1,
            "recent_counts": [350.0, 400.0]
        }
        response = client.post("/api/v1/forecast/predict", json=payload)
        assert response.status_code == 503
        err = response.json()
        assert err["error"]["code"] == "MODEL_UNAVAILABLE"
        assert "Checkpoint deleted" in err["error"]["message"]
    finally:
        registry._footfall_predictor = orig_predictor
        registry._footfall_error = orig_error
