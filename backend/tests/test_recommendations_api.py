"""
CrowdSense Backend Tests - Quieter-Time Recommendations API Endpoints
"""

from fastapi.testclient import TestClient


def test_quieter_times_valid_request(client: TestClient):
    """Verifies that POST /api/v1/comfort/quieter-times returns ranked calmer forward hours."""
    # Seed user profile
    client.put("/api/v1/profiles/rec_user_1", json={
        "user_id": "rec_user_1",
        "overall_crowd_tolerance": "peaceful_only"
    })

    payload = {
        "user_id": "rec_user_1",
        "location_name": "Grafton Street",
        "current_time": "2025-10-15T12:00:00",
        "recent_counts": [600.0, 750.0, 850.0, 920.0, 950.0]
    }
    response = client.post("/api/v1/comfort/quieter-times", json=payload)
    assert response.status_code == 200, response.text
    data = response.json()
    assert "alternatives_available" in data
    assert "all_evaluated_windows" in data
    assert data["requested_location"] == "Grafton Street"
    assert "Grafton Street" in data["location_name"]
    assert data["data_freshness"] == "historical_archive_verified"


def test_quieter_times_unknown_location(client: TestClient):
    """Verifies unknown location returns HTTP 404."""
    payload = {
        "user_id": "rec_user_1",
        "location_name": "Mysterious Foggy Lane",
        "current_time": "2025-10-15T12:00:00",
        "recent_counts": [100.0, 200.0]
    }
    response = client.post("/api/v1/comfort/quieter-times", json=payload)
    assert response.status_code == 404
    err = response.json()
    assert err["error"]["code"] == "LOCATION_NOT_FOUND"


def test_quieter_times_missing_recent_counts(client: TestClient):
    """Verifies empty recent counts return HTTP 400."""
    payload = {
        "user_id": "rec_user_1",
        "location_name": "Grafton Street",
        "current_time": "2025-10-15T12:00:00",
        "recent_counts": []
    }
    response = client.post("/api/v1/comfort/quieter-times", json=payload)
    assert response.status_code == 400
    err = response.json()
    assert err["error"]["code"] == "INVALID_REQUEST"
