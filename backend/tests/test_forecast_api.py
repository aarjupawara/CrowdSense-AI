"""
CrowdSense Backend Tests - Footfall Forecasting API Endpoints
"""

from fastapi.testclient import TestClient


def test_list_forecast_locations(client: TestClient):
    """Verifies that GET /api/v1/forecast/locations returns verified Dublin counter locations."""
    response = client.get("/api/v1/forecast/locations")
    assert response.status_code == 200
    locations = response.json()
    assert len(locations) > 0
    first = locations[0]
    assert "name" in first
    assert "sensor_channel_name" in first
    assert "latitude" in first
    assert "longitude" in first
    assert first["supported_for_forecast"] is True


def test_forecast_all_supported_horizons(client: TestClient):
    """Verifies that POST /api/v1/forecast/predict succeeds for all supported horizons [1, 3, 6, 12, 24]."""
    recent_counts = [300.0, 350.0, 420.0, 500.0, 520.0, 480.0, 450.0]

    for horizon in [1, 3, 6, 12, 24]:
        payload = {
            "location_name": "Grafton Street",
            "target_timestamp": "2025-10-15T15:00:00",
            "horizon_hours": horizon,
            "recent_counts": recent_counts
        }
        response = client.post("/api/v1/forecast/predict", json=payload)
        assert response.status_code == 200, f"Failed for horizon {horizon}: {response.text}"
        data = response.json()
        assert data["horizon_hours"] == horizon
        assert data["location_name"] == "Grafton Street"
        assert "forecasted_pedestrians" in data
        assert data["forecasted_pedestrians"] >= 0.0
        assert data["confidence_interval_low"] <= data["confidence_interval_high"]
        assert data["measurement_unit"] == "pedestrians_per_hour"
        assert data["data_freshness"] == "historical_archive_2023_2025"
        assert data["status"] == "forecast_generated"


def test_forecast_unsupported_horizon(client: TestClient):
    """Verifies that an unsupported forecast horizon (e.g. 5h) returns HTTP 422 with UNSUPPORTED_HORIZON."""
    payload = {
        "location_name": "Grafton Street",
        "target_timestamp": "2025-10-15T15:00:00",
        "horizon_hours": 5,
        "recent_counts": [300.0, 400.0]
    }
    response = client.post("/api/v1/forecast/predict", json=payload)
    assert response.status_code == 422
    err = response.json()
    assert "error" in err
    # Either structural schema validation or domain validation rejects it
    assert err["error"]["code"] in ["UNSUPPORTED_HORIZON", "VALIDATION_ERROR"]


def test_forecast_unknown_location(client: TestClient):
    """Verifies that an unknown corridor returns HTTP 404 with LOCATION_NOT_FOUND."""
    payload = {
        "location_name": "Fantasy Island Boulevard",
        "target_timestamp": "2025-10-15T15:00:00",
        "horizon_hours": 1,
        "recent_counts": [300.0, 400.0]
    }
    response = client.post("/api/v1/forecast/predict", json=payload)
    assert response.status_code == 404
    err = response.json()
    assert err["error"]["code"] == "LOCATION_NOT_FOUND"
    assert "Fantasy Island Boulevard" in err["error"]["message"]


def test_forecast_missing_recent_counts(client: TestClient):
    """Verifies that empty recent counts return HTTP 400."""
    payload = {
        "location_name": "Grafton Street",
        "target_timestamp": "2025-10-15T15:00:00",
        "horizon_hours": 1,
        "recent_counts": []
    }
    response = client.post("/api/v1/forecast/predict", json=payload)
    assert response.status_code == 400
    err = response.json()
    assert err["error"]["code"] == "INVALID_REQUEST"


def test_forecast_invalid_timestamp(client: TestClient):
    """Verifies that invalid timestamp strings return HTTP 400."""
    payload = {
        "location_name": "Grafton Street",
        "target_timestamp": "not-a-valid-timestamp",
        "horizon_hours": 1,
        "recent_counts": [300.0]
    }
    response = client.post("/api/v1/forecast/predict", json=payload)
    assert response.status_code == 400
    err = response.json()
    assert err["error"]["code"] == "INVALID_REQUEST"


def test_forecast_model_status_endpoint(client: TestClient):
    """Verifies that GET /api/v1/forecast/model-status exposes Engine 1 metadata and dataset boundaries."""
    response = client.get("/api/v1/forecast/model-status")
    assert response.status_code == 200
    data = response.json()
    assert data["model_name"] == "XGBoost Footfall Regressor"
    assert data["status"] == "ready"
    assert data["horizons_supported"] == [1, 3, 6, 12, 24]
    assert data["data_coverage_end"] == "2025-12-31T23:00:00"
