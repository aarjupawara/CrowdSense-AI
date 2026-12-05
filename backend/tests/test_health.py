"""
CrowdSense Backend Tests - Health, Readiness, and System Status Endpoints
"""

from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    """Verifies that GET /health returns application name, version, and healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["application"] == "CrowdSense Backend API"
    assert "version" in data
    assert data["environment"] == "development"


def test_readiness_endpoint(client: TestClient):
    """Verifies that GET /ready checks model registry and readiness flags."""
    response = client.get("/ready")
    assert response.status_code == 200
    data = response.json()
    assert "application_ready" in data
    assert "overall_status" in data
    assert "models" in data
    assert "database" in data
    assert data["database"]["connected"] is True
    assert "footfall_forecasting" in data["models"]
    assert "crowd_vision" in data["models"]


def test_root_endpoint(client: TestClient):
    """Verifies root endpoint documentation pointers."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["docs"] == "/docs"
    assert data["openapi"] == "/openapi.json"
    assert data["tagline"] == "Know before you go. Go where you feel comfortable."


def test_system_status_endpoint(client: TestClient):
    """Verifies /api/v1/system/status diagnostics and path configuration."""
    response = client.get("/api/v1/system/status")
    assert response.status_code == 200
    data = response.json()
    assert data["version"] == "1.0.0"
    assert "database" in data
    assert data["database"]["connected"] is True
    assert "limits" in data
    assert data["limits"]["supported_horizons"] == [1, 3, 6, 12, 24]
