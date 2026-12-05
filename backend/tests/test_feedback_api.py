"""
CrowdSense Backend Tests - User Feedback API Endpoints
"""

from fastapi.testclient import TestClient


def test_submit_valid_feedback(client: TestClient):
    """Verifies that submitting post-visit feedback stores report and returns confirmation."""
    payload = {
        "user_id": "feedback_user_1",
        "destination_name": "Grafton Street",
        "visit_timestamp": "2025-10-15T16:00:00Z",
        "expected_assessment_status": "likely_comfortable",
        "reported_experience": "just_right",
        "free_text_comment": "Pleasant afternoon walk. Ample walking buffer near St Stephen's Green.",
        "consent_for_model_tuning": True
    }
    response = client.post("/api/v1/feedback/submit", json=payload)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "received"
    assert "feedback_id" in data


def test_get_user_feedback_history(client: TestClient):
    """Verifies retrieving user feedback history."""
    # Submit 2 reports
    client.post("/api/v1/feedback/submit", json={
        "user_id": "history_user_1",
        "destination_name": "Henry Street",
        "visit_timestamp": "2025-10-14T11:00:00Z",
        "reported_experience": "more_crowded"
    })
    client.post("/api/v1/feedback/submit", json={
        "user_id": "history_user_1",
        "destination_name": "Aston Quay",
        "visit_timestamp": "2025-10-15T18:00:00Z",
        "reported_experience": "just_right"
    })

    history_res = client.get("/api/v1/feedback/history/history_user_1")
    assert history_res.status_code == 200
    history = history_res.json()
    assert len(history) == 2
    destinations = [h["destination_name"] for h in history]
    assert "Henry Street" in destinations
    assert "Aston Quay" in destinations


def test_submit_invalid_reported_experience(client: TestClient):
    """Verifies that an unsupported enum string in reported_experience returns HTTP 422."""
    payload = {
        "user_id": "feedback_user_err",
        "destination_name": "Grafton Street",
        "visit_timestamp": "2025-10-15T16:00:00Z",
        "reported_experience": "totally_insane_unsupported_string"
    }
    response = client.post("/api/v1/feedback/submit", json=payload)
    assert response.status_code == 422
    err = response.json()
    assert err["error"]["code"] == "VALIDATION_ERROR"
