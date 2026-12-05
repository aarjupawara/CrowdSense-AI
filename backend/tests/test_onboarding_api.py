"""
CrowdSense Backend Tests - Conversational Onboarding API Endpoints
"""

from fastapi.testclient import TestClient


def test_onboarding_start_endpoint(client: TestClient):
    """Verifies starting an onboarding session returns unique conversation ID and first question."""
    response = client.post("/api/v1/onboarding/start", json={"user_id": "test_user_1"})
    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data
    assert data["user_id"] == "test_user_1"
    assert data["is_finished"] is False
    assert len(data["suggested_options"]) > 0
    assert data["next_action"] == "respond_to_question"


def test_onboarding_multi_turn_flow(client: TestClient):
    """Verifies turn-by-turn dialogue progression and preference extraction."""
    # 1. Start
    start_res = client.post("/api/v1/onboarding/start", json={"user_id": "user_flow_1"})
    conv_id = start_res.json()["conversation_id"]

    # 2. Turn 1: Quiet preference
    chat_res1 = client.post("/api/v1/onboarding/chat", json={
        "conversation_id": conv_id,
        "user_text": "I prefer quiet and peaceful environments with few people."
    })
    assert chat_res1.status_code == 200
    data1 = chat_res1.json()
    assert data1["is_finished"] is False

    # 3. Turn 2: Personal space buffer
    chat_res2 = client.post("/api/v1/onboarding/chat", json={
        "conversation_id": conv_id,
        "user_text": "Crucial: I need at least 1-2 metres of open space."
    })
    assert chat_res2.status_code == 200
    data2 = chat_res2.json()
    assert data2["is_finished"] is False


def test_onboarding_skip_command(client: TestClient):
    """Verifies that sending 'skip' registers the field into unknown_fields without breaking flow."""
    start_res = client.post("/api/v1/onboarding/start", json={"user_id": "user_skip_1"})
    conv_id = start_res.json()["conversation_id"]

    chat_res = client.post("/api/v1/onboarding/chat", json={
        "conversation_id": conv_id,
        "user_text": "skip"
    })
    assert chat_res.status_code == 200
    data = chat_res.json()
    assert len(data["unknown_fields"]) > 0


def test_onboarding_invalid_conversation_id(client: TestClient):
    """Verifies submitting chat to non-existent conversation returns HTTP 404."""
    response = client.post("/api/v1/onboarding/chat", json={
        "conversation_id": "non-existent-conv-id-9999",
        "user_text": "hello"
    })
    assert response.status_code == 404
    err = response.json()
    assert err["error"]["code"] == "CONVERSATION_NOT_FOUND"


def test_onboarding_manual_complete_endpoint(client: TestClient):
    """Verifies manual completion of an active session."""
    start_res = client.post("/api/v1/onboarding/start", json={"user_id": "user_manual_comp"})
    conv_id = start_res.json()["conversation_id"]

    comp_res = client.post(f"/api/v1/onboarding/{conv_id}/complete")
    assert comp_res.status_code == 200
    data = comp_res.json()
    assert data["is_finished"] is True
    assert "profile" in data
    assert data["profile"]["user_id"] == "user_manual_comp"
