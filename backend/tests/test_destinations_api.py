"""
CrowdSense Backend Tests - Destination and Location API Endpoints
"""

from fastapi.testclient import TestClient


def test_list_destinations_endpoint(client: TestClient):
    """Verifies that GET /api/v1/destinations returns verified Dublin destinations."""
    response = client.get("/api/v1/destinations")
    assert response.status_code == 200
    dests = response.json()
    assert len(dests) > 0
    first = dests[0]
    assert "destination_id" in first
    assert "name" in first
    assert "latitude" in first
    assert "longitude" in first
    assert first["city"] == "Dublin"


def test_search_destinations_endpoint(client: TestClient):
    """Verifies searching destinations by query string."""
    response = client.get("/api/v1/destinations/search?q=Grafton")
    assert response.status_code == 200
    results = response.json()
    assert len(results) > 0
    for r in results:
        assert "grafton" in r["name"].lower() or "grafton" in r["sensor_channel_name"].lower()


def test_get_single_destination_by_id(client: TestClient):
    """Verifies fetching a single destination by ID."""
    response = client.get("/api/v1/destinations/1")
    assert response.status_code == 200
    dest = response.json()
    assert dest["destination_id"] == "1"
    assert "Henry Street" in dest["name"]


def test_get_nonexistent_destination_id(client: TestClient):
    """Verifies that querying an invalid destination ID returns HTTP 404."""
    response = client.get("/api/v1/destinations/999999")
    assert response.status_code == 404
    err = response.json()
    assert err["error"]["code"] == "LOCATION_NOT_FOUND"
