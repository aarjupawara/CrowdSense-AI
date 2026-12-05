"""
CrowdSense Backend Tests - Authentication API Endpoints
"""

from uuid import uuid4

from fastapi.testclient import TestClient


def test_user_registration_success(client: TestClient):
    """Verifies successful registration, password hashing, and token issuance."""
    email = f"newuser_{uuid4().hex[:8]}@crowdsense.ai"
    payload = {
        "email": email,
        "password": "StrongPassword2026!",
        "username": "crowd_explorer",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "Bearer"
    assert data["user"]["email"] == email.lower()
    assert "password" not in data["user"]
    assert "password_hash" not in data["user"]


def test_user_registration_duplicate_email(client: TestClient):
    """Verifies that duplicate email registration returns HTTP 400."""
    email = f"dup_{uuid4().hex[:8]}@crowdsense.ai"
    payload = {"email": email, "password": "StrongPassword2026!"}

    res1 = client.post("/api/v1/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/v1/auth/register", json=payload)
    assert res2.status_code == 400
    assert "already registered" in res2.json()["error"]["message"]


def test_user_registration_weak_password(client: TestClient):
    """Verifies that short or weak passwords are rejected with HTTP 400."""
    email = f"weak_{uuid4().hex[:8]}@crowdsense.ai"
    # Too short
    res1 = client.post("/api/v1/auth/register", json={"email": email, "password": "short"})
    assert res1.status_code == 422 or res1.status_code == 400

    # No numbers or symbols
    res2 = client.post("/api/v1/auth/register", json={"email": email, "password": "allletterspassword"})
    assert res2.status_code == 400
    assert "special character" in res2.json()["error"]["message"]


def test_user_login_success(client: TestClient):
    """Verifies that valid credentials return access & refresh tokens."""
    email = f"login_{uuid4().hex[:8]}@crowdsense.ai"
    password = "CorrectPassword123!"
    client.post("/api/v1/auth/register", json={"email": email, "password": password})

    login_res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_res.status_code == 200
    data = login_res.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_user_login_invalid_password(client: TestClient):
    """Verifies that incorrect passwords return generic HTTP 401."""
    email = f"wrongpw_{uuid4().hex[:8]}@crowdsense.ai"
    client.post("/api/v1/auth/register", json={"email": email, "password": "CorrectPassword123!"})

    login_res = client.post("/api/v1/auth/login", json={"email": email, "password": "WrongPassword999!"})
    assert login_res.status_code == 401
    assert "Invalid email or password" in login_res.json()["error"]["message"]


def test_user_login_nonexistent_email(client: TestClient):
    """Verifies that non-existent emails return generic HTTP 401 to prevent enumeration."""
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent_account@crowdsense.ai", "password": "SomePassword123!"},
    )
    assert login_res.status_code == 401
    assert "Invalid email or password" in login_res.json()["error"]["message"]


def test_get_current_user_profile(client: TestClient):
    """Verifies retrieving profile for authenticated user via GET /api/v1/auth/me."""
    email = f"me_{uuid4().hex[:8]}@crowdsense.ai"
    reg_res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "MySecretPassword1!", "username": "profile_user"},
    )
    token = reg_res.json()["access_token"]

    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    user_data = me_res.json()
    assert user_data["email"] == email.lower()
    assert user_data["username"] == "profile_user"


def test_patch_current_user_profile(client: TestClient):
    """Verifies updating account details via PATCH /api/v1/auth/me."""
    email = f"patchme_{uuid4().hex[:8]}@crowdsense.ai"
    reg_res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "MySecretPassword1!", "username": "orig_name"},
    )
    token = reg_res.json()["access_token"]

    # 1. Update username
    patch_res = client.patch(
        "/api/v1/auth/me",
        json={"username": "updated_name"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["username"] == "updated_name"

    # 2. Update email
    new_email = f"new_email_{uuid4().hex[:8]}@crowdsense.ai"
    patch_res2 = client.patch(
        "/api/v1/auth/me",
        json={"email": new_email},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patch_res2.status_code == 200
    assert patch_res2.json()["email"] == new_email.lower()

    # 3. Duplicate username rejection
    other_email = f"other_{uuid4().hex[:8]}@crowdsense.ai"
    client.post(
        "/api/v1/auth/register",
        json={"email": other_email, "password": "MySecretPassword1!", "username": "taken_username"},
    )
    patch_dup = client.patch(
        "/api/v1/auth/me",
        json={"username": "taken_username"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patch_dup.status_code == 400
    assert "already taken" in patch_dup.json()["error"]["message"]

    # 4. Unauthenticated patch rejected
    unauth_patch = client.patch("/api/v1/auth/me", json={"username": "hacker"})
    assert unauth_patch.status_code == 401



def test_refresh_token_rotation(client: TestClient):
    """Verifies that refresh token rotation issues new tokens and revokes the old token."""
    email = f"refresh_{uuid4().hex[:8]}@crowdsense.ai"
    reg_res = client.post("/api/v1/auth/register", json={"email": email, "password": "Password12345!"})
    initial_refresh = reg_res.json()["refresh_token"]

    # First refresh: valid
    ref_res1 = client.post("/api/v1/auth/refresh", json={"refresh_token": initial_refresh})
    assert ref_res1.status_code == 200
    new_tokens = ref_res1.json()
    assert new_tokens["refresh_token"] != initial_refresh

    # Second refresh using old token: must be rejected as token reuse!
    ref_res2 = client.post("/api/v1/auth/refresh", json={"refresh_token": initial_refresh})
    assert ref_res2.status_code == 401
    assert "revoked" in ref_res2.json()["error"]["message"].lower()


def test_user_logout(client: TestClient):
    """Verifies revoking refresh token on logout."""
    email = f"logout_{uuid4().hex[:8]}@crowdsense.ai"
    reg_res = client.post("/api/v1/auth/register", json={"email": email, "password": "Password12345!"})
    refresh_token = reg_res.json()["refresh_token"]

    logout_res = client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
    assert logout_res.status_code == 204

    # Subsequent refresh should fail
    ref_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert ref_res.status_code == 401


def test_delete_user_account(client: TestClient):
    """Verifies account deletion via DELETE /api/v1/auth/me."""
    email = f"delete_{uuid4().hex[:8]}@crowdsense.ai"
    reg_res = client.post("/api/v1/auth/register", json={"email": email, "password": "Password12345!"})
    access_token = reg_res.json()["access_token"]

    del_res = client.delete("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert del_res.status_code == 204

    # Subsequent login should fail
    login_res = client.post("/api/v1/auth/login", json={"email": email, "password": "Password12345!"})
    assert login_res.status_code == 401
