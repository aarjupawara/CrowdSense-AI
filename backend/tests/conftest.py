"""
CrowdSense Backend - Test Configuration & Fixtures
Provides reusable fixtures for FastAPI TestClient, in-memory repository resets, and mock predictors.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.database.base import Base
from backend.app.database.dependencies import get_db_session
from backend.app.main import app
from backend.app.services.conversation_service import (
    _default_conversation_repo,
    _default_profile_repo,
)
from backend.app.services.feedback_service import _default_feedback_repo

# Create shared in-memory SQLite database for testing
_test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(_test_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


_TestSessionLocal = sessionmaker(
    bind=_test_engine,
    class_=Session,
    expire_on_commit=False,
    autoflush=False,
)

# Initialize schema in test database
Base.metadata.create_all(bind=_test_engine)


@pytest.fixture(scope="session")
def test_engine():
    """Provides test database engine."""
    return _test_engine


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Provides an isolated database session per test with automatic rollback."""
    connection = _test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    """Yields FastAPI TestClient for integration and endpoint testing."""
    # Wire database override to shared test sessionmaker
    def override_get_db():
        session = _TestSessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_db_session] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_db_session, None)


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    """Registers a primary test user and returns authorization Bearer header."""
    email = "primary_test_user@crowdsense.ai"
    reg_res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "SecurePassword123!", "username": "primary_user"},
    )
    if reg_res.status_code == 201:
        token = reg_res.json()["access_token"]
    else:
        # If already exists from prior test, login
        login_res = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "SecurePassword123!"},
        )
        token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_user_b_headers(client: TestClient) -> dict[str, str]:
    """Registers a secondary test user for cross-user authorization tests."""
    email = "secondary_test_user@crowdsense.ai"
    reg_res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "SecurePassword456!", "username": "secondary_user"},
    )
    if reg_res.status_code == 201:
        token = reg_res.json()["access_token"]
    else:
        login_res = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "SecurePassword456!"},
        )
        token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}



@pytest.fixture(autouse=True)
def reset_in_memory_state():
    """Resets all in-memory repository stores before each test."""
    _default_conversation_repo.clear()
    _default_profile_repo.clear()
    _default_feedback_repo.clear()
    yield


@pytest.fixture
def mock_footfall_predictor():
    """Provides a deterministic mock FootfallPredictor."""
    class MockFootfall:
        def predict_next_hours(self, location_name, current_timestamp, recent_counts, horizon_hours=1):
            return {
                "location_name": location_name,
                "base_timestamp": "2025-10-15T12:00:00",
                "forecast_timestamp": "2025-10-15T13:00:00",
                "horizon_hours": horizon_hours,
                "forecasted_pedestrians": 550.0,
                "confidence_interval_low": 450.0,
                "confidence_interval_high": 650.0,
                "uncertainty_method": "empirical_residual_quantiles_q10_q90",
                "model_type": "MockXGBoost",
                "model_version": "1.1.0-mock",
                "unit": "pedestrians_per_hour",
                "disclaimer": "Mock forecast for testing."
            }
    return MockFootfall()


@pytest.fixture
def mock_vision_predictor():
    """Provides a deterministic mock CrowdVisionPredictor."""
    class MockVision:
        def predict_image(self, image_input, target_size=(512, 512), generate_heatmap=True):
            return {
                "estimated_people_count": 42,
                "density_heatmap_base64": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                "original_dimensions": {"width": 640, "height": 480},
                "input_resolution": list(target_size),
                "model_architecture": "CSRNet-DilatedCNN",
                "model_version": "1.0.0-mock",
                "disclaimer": "Mock vision estimate."
            }
    return MockVision()
