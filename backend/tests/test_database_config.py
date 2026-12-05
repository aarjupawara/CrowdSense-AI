"""
CrowdSense Backend Tests - Database Configuration and Resolution
Verifies zero-configuration SQLite in development, strict rejection of SQLite in production,
credential masking, and database connectivity probing.
"""

import pytest

from backend.app.core.config import Settings
from backend.app.database.session import (
    check_database_connectivity,
    get_engine,
    sanitize_db_url,
)


def test_dev_mode_defaults_to_sqlite():
    """Verifies that development mode automatically defaults to crowdsense_dev.db if unset."""
    s = Settings(APP_ENV="development", DATABASE_URL=None)
    assert s.DATABASE_URL is not None
    assert s.DATABASE_URL.startswith("sqlite:///")
    assert "crowdsense_dev.db" in s.DATABASE_URL


def test_dev_mode_accepts_explicit_postgres():
    """Verifies that development mode accepts an explicit PostgreSQL URL."""
    pg_url = "postgresql+psycopg://user:pass@localhost:5432/crowdsense_dev"
    s = Settings(APP_ENV="development", DATABASE_URL=pg_url)
    assert s.DATABASE_URL == pg_url


def test_prod_mode_rejects_missing_url():
    """Verifies that production mode raises ValueError if DATABASE_URL is missing."""
    with pytest.raises(ValueError, match="Production environment .* requires an explicit"):
        Settings(APP_ENV="production", DATABASE_URL="")


def test_prod_mode_rejects_sqlite():
    """Verifies that production mode strictly prohibits SQLite."""
    with pytest.raises(ValueError, match="SQLite is strictly prohibited in production mode"):
        Settings(APP_ENV="production", DATABASE_URL="sqlite:///./prod.db")


def test_prod_mode_accepts_valid_postgres():
    """Verifies that production mode accepts a valid PostgreSQL URL."""
    pg_url = "postgresql+psycopg://prod_user:secret_prod_pw@pgcluster.internal:5432/crowdsense_prod"
    s = Settings(APP_ENV="production", DATABASE_URL=pg_url)
    assert s.DATABASE_URL == pg_url
    assert "secret_prod_pw" not in s.masked_database_url
    assert "prod_user:***@" in s.masked_database_url


def test_sanitize_db_url_credential_masking():
    """Verifies that passwords are not exposed in logs."""
    raw = "postgresql+psycopg://alice:SuperSecretPassword123!@db.host.net:5432/db_name"
    masked = sanitize_db_url(raw)
    assert "SuperSecretPassword123!" not in masked
    assert "alice:***@db.host.net:5432/db_name" in masked

    sqlite_url = "sqlite:///C:/Users/app/crowdsense_dev.db"
    assert sanitize_db_url(sqlite_url) == sqlite_url


def test_database_connectivity_probe():
    """Verifies that check_database_connectivity probes the engine successfully."""
    engine = get_engine()
    probe = check_database_connectivity(engine)
    assert probe["connected"] is True
    assert probe["dialect"] == "sqlite"
    assert "crowdsense_dev.db" in probe["database"]
    assert probe["latency_ms"] is not None
    assert probe["latency_ms"] >= 0.0
    assert probe["error"] is None
