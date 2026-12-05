"""
CrowdSense - Phase A Complete Runtime & Persistence Verification
Executes comprehensive end-to-end audit of local full-stack runtime on SQLite:
1. Configuration resolution (dev SQLite default, prod SQLite prohibition)
2. Credential masking
3. Database schema auto-migration
4. Health (/health) and Readiness (/ready) with database probe
5. Full authentication lifecycle (register, dup rejection, login, bad pw, me, unauth, patch, refresh, logout, reuse rejection)
6. Cross-process restart persistence
"""

import sys
from pathlib import Path
from uuid import uuid4

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient

from backend.app.core.config import Settings
from backend.app.database.session import (
    check_database_connectivity,
    close_db_engine,
    get_session_maker,
    sanitize_db_url,
)
from backend.app.main import app, init_database_schema
from backend.app.repositories.postgres.profile_repository import PostgresProfileRepository
from backend.app.repositories.postgres.user_repository import PostgresUserRepository
from src.personalization.profile_schema import CrowdTolerance, PersonalComfortProfile


def run_verification():
    print("=" * 70)
    print("CROWDSENSE PHASE A: LOCAL FULL-STACK RUNTIME AUDIT")
    print("=" * 70)

    # 1. Config & Dev Default Verification
    print("\n[Step 1] Configuration Resolution & Environment Enforcement...")
    s_dev = Settings(APP_ENV="development", DATABASE_URL=None)
    assert s_dev.DATABASE_URL.startswith("sqlite:///")
    assert "crowdsense_dev.db" in s_dev.DATABASE_URL
    print(f"  ✓ Development mode defaulted to SQLite: {s_dev.masked_database_url}")

    # Production safeguards
    try:
        Settings(APP_ENV="production", DATABASE_URL=None)
        assert False, "Production mode without DATABASE_URL should have failed"
    except ValueError:
        print("  ✓ Production mode without DATABASE_URL rejected.")

    try:
        Settings(APP_ENV="production", DATABASE_URL="sqlite:///./prod.db")
        assert False, "Production mode with SQLite should have failed"
    except ValueError:
        print("  ✓ Production mode with SQLite strictly rejected.")

    # Credential masking
    masked = sanitize_db_url("postgresql+psycopg://user:super_secret_pw@db:5432/crowdsense")
    assert "super_secret_pw" not in masked
    assert "user:***@" in masked
    print(f"  ✓ Credential masking operational: {masked}")

    # 2. Database Schema Auto-Migration
    print("\n[Step 2] Database Schema Initialization & Alembic Migrations...")
    init_database_schema()
    connectivity = check_database_connectivity()
    assert connectivity["connected"] is True
    assert connectivity["dialect"] == "sqlite"
    print(f"  ✓ Database connected: {connectivity['database']} ({connectivity['dialect']}) - Latency: {connectivity['latency_ms']}ms")

    # 3. HTTP Endpoints & System Readiness
    print("\n[Step 3] Application Health and Readiness Probes...")
    with TestClient(app) as client:
        # /health
        res_h = client.get("/health")
        assert res_h.status_code == 200
        h_data = res_h.json()
        assert h_data["status"] == "healthy"
        print(f"  ✓ /health: {h_data['status']} (v{h_data['version']})")

        # /ready
        res_r = client.get("/ready")
        assert res_r.status_code == 200
        r_data = res_r.json()
        assert r_data["application_ready"] is True
        assert r_data["database"]["connected"] is True
        assert r_data["models"]["footfall_forecasting"]["status"] == "ready"
        assert r_data["models"]["crowd_vision"]["status"] == "ready"
        print(f"  ✓ /ready: application_ready={r_data['application_ready']}, db_connected={r_data['database']['connected']}")

        # 4. Complete Authentication Lifecycle
        print("\n[Step 4] Full Authentication & Session Lifecycle...")
        test_email = f"runtime_audit_{uuid4().hex[:8]}@crowdsense.ai"
        test_password = "SecurePassword2026!"
        test_username = f"user_{uuid4().hex[:6]}"

        # 4a. Register
        res_reg = client.post("/api/v1/auth/register", json={
            "email": test_email,
            "password": test_password,
            "username": test_username
        })
        assert res_reg.status_code == 201
        tokens = res_reg.json()
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]
        user_id = tokens["user"]["id"]
        print(f"  ✓ Registered user: {test_email} (ID: {user_id})")

        # 4b. Duplicate registration rejection
        res_dup = client.post("/api/v1/auth/register", json={
            "email": test_email,
            "password": test_password
        })
        assert res_dup.status_code == 400
        print(f"  ✓ Duplicate registration rejected (HTTP {res_dup.status_code})")

        # 4c. Login with valid credentials
        res_login = client.post("/api/v1/auth/login", json={
            "email": test_email,
            "password": test_password
        })
        assert res_login.status_code == 200
        tokens = res_login.json()
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]
        print(f"  ✓ Login succeeded (HTTP {res_login.status_code})")

        # 4d. Login with bad password
        res_bad_login = client.post("/api/v1/auth/login", json={
            "email": test_email,
            "password": "WrongPassword999!"
        })
        assert res_bad_login.status_code == 401
        print(f"  ✓ Invalid password rejected (HTTP {res_bad_login.status_code})")

        # 4e. Access /auth/me with Bearer token
        res_me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_token}"})
        assert res_me.status_code == 200
        assert res_me.json()["email"] == test_email.lower()
        print(f"  ✓ /auth/me returned profile: {res_me.json()['email']}")

        # 4f. Access /auth/me without token
        res_unauth = client.get("/api/v1/auth/me")
        assert res_unauth.status_code in (401, 403)
        print(f"  ✓ Unauthenticated access rejected (HTTP {res_unauth.status_code})")

        # 4g. Update profile
        new_username = f"updated_{uuid4().hex[:6]}"
        res_patch = client.patch(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
            json={"username": new_username}
        )
        assert res_patch.status_code == 200
        assert res_patch.json()["username"] == new_username
        print(f"  ✓ Profile updated: username='{new_username}'")

        # 4h. Refresh token rotation
        res_ref = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert res_ref.status_code == 200
        new_tokens = res_ref.json()
        new_access_token = new_tokens["access_token"]
        assert len(new_access_token) > 0
        new_refresh_token = new_tokens["refresh_token"]
        assert new_refresh_token != refresh_token
        print("  ✓ Token rotation successful (New refresh token issued)")

        # 4i. Old refresh token reuse rejection
        res_reuse = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert res_reuse.status_code == 401
        print(f"  ✓ Old refresh token reuse rejected (HTTP {res_reuse.status_code})")

        # 4j. Logout
        res_logout = client.post("/api/v1/auth/logout", json={"refresh_token": new_refresh_token})
        assert res_logout.status_code in (200, 204)
        print(f"  ✓ Logout successful (HTTP {res_logout.status_code})")

        # 4k. Revoked token reuse rejected
        res_post_logout = client.post("/api/v1/auth/refresh", json={"refresh_token": new_refresh_token})
        assert res_post_logout.status_code == 401
        print(f"  ✓ Revoked token after logout rejected (HTTP {res_post_logout.status_code})")

    # 5. Cross-Restart Persistence Verification
    print("\n[Step 5] Cross-Restart Persistence Verification...")
    # Simulate complete backend shutdown & engine disposal
    close_db_engine()

    # Re-initialize engine and query directly from dev SQLite database
    maker = get_session_maker()
    with maker() as session:
        user_repo = PostgresUserRepository(session)
        persisted_user = user_repo.get_by_email(test_email)
        assert persisted_user is not None
        assert str(persisted_user.id) == user_id
        assert persisted_user.username == new_username
        print(f"  ✓ User persisted across restart: ID={persisted_user.id}, username='{persisted_user.username}'")

        # Also verify personal comfort profile persistence
        profile_repo = PostgresProfileRepository(session)
        comfort_profile = PersonalComfortProfile(
            user_id=str(persisted_user.id),
            overall_crowd_tolerance=CrowdTolerance.MODERATE_TOLERANCE,
            summary_text="Verified dev profile persistence."
        )
        profile_repo.save(comfort_profile)
        session.commit()

    # Simulate second restart
    close_db_engine()
    with get_session_maker()() as session2:
        profile_repo2 = PostgresProfileRepository(session2)
        loaded_profile = profile_repo2.get(user_id)
        assert loaded_profile is not None
        assert loaded_profile.overall_crowd_tolerance == CrowdTolerance.MODERATE_TOLERANCE
        assert loaded_profile.summary_text == "Verified dev profile persistence."
        print(f"  ✓ Comfort profile persisted across second restart: tolerance={loaded_profile.overall_crowd_tolerance.value}")

    print("\n" + "=" * 70)
    print("ALL PHASE A RUNTIME & PERSISTENCE VERIFICATIONS PASSED (100%)")
    print("=" * 70)


if __name__ == "__main__":
    run_verification()
