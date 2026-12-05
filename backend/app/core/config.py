"""
CrowdSense Backend - Core Configuration Settings
Uses pydantic-settings to manage environment variables and application paths.
"""

import os
import tempfile

# Ensure matplotlib uses a writable temp directory in sandbox/dev environments
os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

import json
import re
from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base repository root: 2 levels up from backend/app/core (i.e. repo root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    APP_NAME: str = "CrowdSense Backend API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"

    # CORS Configuration
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str):
            v_strip = v.strip()
            if v_strip.startswith("[") and v_strip.endswith("]"):
                try:
                    return json.loads(v_strip)
                except (json.JSONDecodeError, ValueError):
                    pass
            return [i.strip() for i in v_strip.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return []

    # Logging
    LOG_LEVEL: str = "INFO"

    # Database Configuration
    DATABASE_URL: str | None = None
    ASYNC_DATABASE_URL: str | None = None
    TEST_DATABASE_URL: str = "sqlite+aiosqlite:///:memory:"
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30

    @model_validator(mode="after")
    def validate_and_resolve_database_url(self) -> "Settings":
        """
        Enforces development SQLite default and strictly forbids SQLite in production.
        In development/test: zero-configuration fallback to root crowdsense_dev.db.
        In production: requires an explicit, non-SQLite PostgreSQL DATABASE_URL.
        """
        env = (self.APP_ENV or "development").strip().lower()
        default_pg_placeholder = "postgresql+psycopg://crowdsense_user:change_me@localhost:5432/crowdsense"

        if env == "production":
            if not self.DATABASE_URL or self.DATABASE_URL == default_pg_placeholder:
                raise ValueError(
                    "Production environment (APP_ENV=production) requires an explicit production DATABASE_URL."
                )
            if "sqlite" in self.DATABASE_URL.lower():
                raise ValueError(
                    "SQLite is strictly prohibited in production mode (APP_ENV=production). "
                    "A valid PostgreSQL connection string is required."
                )
        else:
            # Development / test / staging: fallback to local SQLite if unset or left at placeholder
            if not self.DATABASE_URL or self.DATABASE_URL.strip() == "" or self.DATABASE_URL == default_pg_placeholder:
                default_sqlite_path = (self.PROJECT_ROOT_PATH / "crowdsense_dev.db").resolve()
                self.DATABASE_URL = f"sqlite:///{default_sqlite_path.as_posix()}"

        return self

    @property
    def masked_database_url(self) -> str:
        """Returns database connection string with credentials sanitized for secure logging."""
        if not self.DATABASE_URL:
            return ""
        return re.sub(r"://([^:]+):([^@]+)@", r"://\1:***@", self.DATABASE_URL)

    # Authentication & JWT Configuration
    JWT_SECRET_KEY: str = "crowdsense_dev_super_secret_jwt_key_2026_change_in_production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_HASHING_ALGORITHM: str = "argon2"

    @property
    def effective_async_database_url(self) -> str:
        """Returns the appropriate async connection URL for SQLAlchemy async engine."""
        if self.ASYNC_DATABASE_URL:
            return self.ASYNC_DATABASE_URL

        url = self.DATABASE_URL
        if url.startswith("postgresql+psycopg://"):
            return url.replace("postgresql+psycopg://", "postgresql+psycopg_async://", 1)
        elif url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+psycopg_async://", 1)
        elif url.startswith("sqlite:///"):
            return url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
        return url

    # Directory Paths
    PROJECT_ROOT_PATH: Path = PROJECT_ROOT
    MODEL_ARTIFACT_DIRECTORY: Path = PROJECT_ROOT / "artifacts"
    DATA_DIRECTORY: Path = PROJECT_ROOT / "data"

    # Storage & Upload Limits
    MAX_UPLOAD_SIZE_BYTES: int = Field(default=10 * 1024 * 1024, description="10 MB max image upload")
    ALLOWED_IMAGE_MIME_TYPES: list[str] = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]
    ALLOWED_IMAGE_EXTENSIONS: list[str] = [".jpg", ".jpeg", ".png", ".webp"]

    # LLM & Conversation Provider
    LLM_PROVIDER: str = "mock"
    LLM_API_KEY: str = ""

    # Supported Forecast Horizons
    SUPPORTED_FORECAST_HORIZONS: list[int] = [1, 3, 6, 12, 24]

    # Data Freshness & Historical Boundaries
    DUBLIN_DATA_END_DATE: str = "2025-12-31T23:00:00"
    DUBLIN_DATA_START_DATE: str = "2023-01-01T00:00:00"


@lru_cache
def get_settings() -> Settings:
    """Provides cached singleton settings instance."""
    return Settings()


# Default singleton instance for direct access
settings: Settings = get_settings()

