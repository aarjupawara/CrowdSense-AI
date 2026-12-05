"""
CrowdSense Backend Tests - Personal Comfort Profile API Endpoints
"""

from fastapi.testclient import TestClient


def test_profile_not_found(client: TestClient):
    """Verifies that querying an un-created profile returns HTTP 404 with PROFILE_NOT_FOUND."""
    response = client.get("/api/v1/profiles/unknown_user_999")
    assert response.status_code == 404
    err = response.json()
    assert err["error"]["code"] == "PROFILE_NOT_FOUND"


def test_profile_create_and_retrieve(client: TestClient):
    """Verifies storing and retrieving a validated PersonalComfortProfile."""
    profile_data = {
        "user_id": "profile_user_1",
        "profile_version": "1.0.0",
        "overall_crowd_tolerance": "peaceful_only",
        "personal_space_preference": "needs_large_buffer",
        "noise_tolerance": "prefers_quiet",
        "queue_tolerance": "avoids_queues",
        "activity_tolerances": {"dining": "peaceful_only", "shopping": "moderate_tolerance"},
        "preference_sources": {"overall_crowd_tolerance": "explicit_answer"}
    }

    put_res = client.put("/api/v1/profiles/profile_user_1", json=profile_data)
    assert put_res.status_code == 200
    created = put_res.json()
    assert created["user_id"] == "profile_user_1"
    assert created["overall_crowd_tolerance"] == "peaceful_only"

    # Retrieve
    get_res = client.get("/api/v1/profiles/profile_user_1")
    assert get_res.status_code == 200
    retrieved = get_res.json()
    assert retrieved["overall_crowd_tolerance"] == "peaceful_only"
    assert retrieved["activity_tolerances"]["dining"] == "peaceful_only"


def test_profile_patch_update(client: TestClient):
    """Verifies partial updates to user profile and provenance recording."""
    # First seed
    client.put("/api/v1/profiles/user_patch_1", json={
        "user_id": "user_patch_1",
        "overall_crowd_tolerance": "moderate_tolerance"
    })

    # Apply patch
    patch_payload = {
        "overall_crowd_tolerance": "high_tolerance",
        "personal_space_preference": "tolerates_close"
    }
    patch_res = client.patch("/api/v1/profiles/user_patch_1", json=patch_payload)
    assert patch_res.status_code == 200
    patched = patch_res.json()
    assert patched["overall_crowd_tolerance"] == "high_tolerance"
    assert patched["personal_space_preference"] == "tolerates_close"
    assert patched["preference_sources"]["overall_crowd_tolerance"] == "user_manual_edit"


def test_profile_summary_endpoint(client: TestClient):
    """Verifies executive summary endpoint."""
    client.put("/api/v1/profiles/user_summary_1", json={
        "user_id": "user_summary_1",
        "overall_crowd_tolerance": "peaceful_only",
        "personal_space_preference": "needs_large_buffer",
        "summary_text": "Prefers tranquil, low-density settings with 2m+ walking room."
    })

    response = client.get("/api/v1/profiles/user_summary_1/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == "user_summary_1"
    assert "summary_text" in data
    assert "tranquil" in data["summary_text"]
