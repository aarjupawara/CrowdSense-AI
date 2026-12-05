"""
CrowdSense Backend Tests - Cross-User Authorization & Security Isolation
Verifies that User A cannot read, modify, or delete resources belonging to User B.
"""

from uuid import uuid4

from fastapi.testclient import TestClient


def _create_user(client: TestClient, prefix: str) -> tuple[str, str]:
    """Helper to register a user and return (user_id, access_token)."""
    uid_suffix = uuid4().hex[:8]
    email = f"{prefix}_{uid_suffix}@crowdsense.ai"
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "username": f"{prefix}_{uid_suffix[:6]}"},
    )
    data = res.json()
    return data["user"]["id"], data["access_token"]



def test_cross_user_profile_read_blocked(client: TestClient):
    """Verifies User A cannot read User B's profile."""
    _user_a_id, token_a = _create_user(client, "user_a")
    user_b_id, token_b = _create_user(client, "user_b")

    # Seed User B profile
    client.put(
        f"/api/v1/profiles/{user_b_id}",
        json={"user_id": user_b_id, "overall_crowd_tolerance": "peaceful_only"},
        headers={"Authorization": f"Bearer {token_b}"},
    )

    # User A attempts to read User B profile -> 403 Forbidden
    res = client.get(
        f"/api/v1/profiles/{user_b_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res.status_code == 403
    assert "Forbidden" in res.json()["error"]["message"]


def test_cross_user_profile_write_blocked(client: TestClient):
    """Verifies User A cannot overwrite User B's profile."""
    _user_a_id, token_a = _create_user(client, "user_a")
    user_b_id, _token_b = _create_user(client, "user_b")

    res = client.put(
        f"/api/v1/profiles/{user_b_id}",
        json={"user_id": user_b_id, "overall_crowd_tolerance": "high_tolerance"},
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res.status_code == 403
    assert "Forbidden" in res.json()["error"]["message"]


def test_cross_user_conversation_read_blocked(client: TestClient):
    """Verifies User A cannot read User B's onboarding conversation."""
    _user_a_id, token_a = _create_user(client, "user_a")
    user_b_id, token_b = _create_user(client, "user_b")

    # Start conversation for User B
    start_res = client.post(
        "/api/v1/onboarding/start",
        json={"user_id": user_b_id},
        headers={"Authorization": f"Bearer {token_b}"},
    )
    conv_id = start_res.json()["conversation_id"]

    # User A tries to read User B's conversation -> 403 Forbidden
    res = client.get(
        f"/api/v1/onboarding/{conv_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res.status_code == 403
    assert "Forbidden" in res.json()["error"]["message"]


def test_cross_user_feedback_history_blocked(client: TestClient):
    """Verifies User A cannot inspect User B's feedback history."""
    _user_a_id, token_a = _create_user(client, "user_a")
    user_b_id, _token_b = _create_user(client, "user_b")

    res = client.get(
        f"/api/v1/feedback/history/{user_b_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res.status_code == 403
    assert "Forbidden" in res.json()["error"]["message"]


def test_cross_user_saved_destination_deletion_blocked(client: TestClient):
    """Verifies User A cannot remove User B's bookmarked destinations."""
    _user_a_id, token_a = _create_user(client, "user_a")
    _user_b_id, token_b = _create_user(client, "user_b")

    # User B bookmarks a destination
    save_res = client.post(
        "/api/v1/destinations/saved",
        json={"destination_reference": "Grafton Street"},
        headers={"Authorization": f"Bearer {token_b}"},
    )
    saved_id = save_res.json()["id"]

    # User A attempts to delete User B's bookmark -> 404/403
    del_res = client.delete(
        f"/api/v1/destinations/saved/{saved_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert del_res.status_code == 404
