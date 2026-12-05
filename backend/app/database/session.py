"""
CrowdSense Backend - Database Engine and Session Lifecycle Management
Implements SQLAlchemy 2.0 Engine and sessionmaker with connection pooling.
"""

import re
import time
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool, QueuePool

from backend.app.core.config import get_settings

_engine: Engine | None = None
_session_maker: sessionmaker[Session] | None = None


def sanitize_db_url(url: str) -> str:
    """Redacts user credentials (password) from database connection URL for secure logging."""
    if not url:
        return ""
    return re.sub(r"://([^:]+):([^@]+)@", r"://\1:***@", url)


def get_sync_url(url: str | None = None) -> str:
    """Normalizes database URL to ensure sync driver format."""
    settings = get_settings()
    raw = url or settings.DATABASE_URL
    if raw.startswith("postgresql+psycopg_async://"):
        return raw.replace("postgresql+psycopg_async://", "postgresql+psycopg://", 1)
    elif raw.startswith("postgresql+asyncpg://"):
        return raw.replace("postgresql+asyncpg://", "postgresql+psycopg://", 1)
    elif raw.startswith("sqlite+aiosqlite:///"):
        return raw.replace("sqlite+aiosqlite:///", "sqlite:///", 1)
    return raw


def get_engine(database_url: str | None = None) -> Engine:
    """Provides or initializes the singleton SQLAlchemy 2.0 Engine."""
    global _engine, _session_maker
    if _engine is not None and database_url is None:
        return _engine

    settings = get_settings()
    url = get_sync_url(database_url)

    engine_kwargs: dict[str, Any] = {
        "echo": settings.DB_ECHO,
        "future": True,
    }

    if "sqlite" in url:
        engine_kwargs["poolclass"] = NullPool
        engine_kwargs["connect_args"] = {"check_same_thread": False}
        from sqlalchemy import event

        engine = create_engine(url, **engine_kwargs)

        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    else:
        engine_kwargs["poolclass"] = QueuePool
        engine_kwargs["pool_size"] = settings.DB_POOL_SIZE
        engine_kwargs["max_overflow"] = settings.DB_MAX_OVERFLOW
        engine_kwargs["pool_timeout"] = settings.DB_POOL_TIMEOUT
        engine_kwargs["pool_pre_ping"] = True
        engine = create_engine(url, **engine_kwargs)

    if database_url is None:
        _engine = engine
        _session_maker = sessionmaker(
            bind=engine,
            class_=Session,
            expire_on_commit=False,
            autoflush=False,
        )
    return engine


def get_session_maker(database_url: str | None = None) -> sessionmaker[Session]:
    """Provides the sessionmaker configured for the active engine."""
    global _session_maker
    if _session_maker is None or database_url is not None:
        engine = get_engine(database_url)
        maker = sessionmaker(
            bind=engine,
            class_=Session,
            expire_on_commit=False,
            autoflush=False,
        )
        if database_url is None:
            _session_maker = maker
        return maker
    return _session_maker


def check_database_connectivity(engine: Engine | None = None) -> dict[str, Any]:
    """
    Probes database connectivity by executing a lightweight verification query (SELECT 1).
    Returns health status, latency_ms, dialect, and database identifier.
    """
    eng = engine or get_engine()
    start = time.perf_counter()
    try:
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        dialect_name = eng.dialect.name
        raw_db = eng.url.database or "default"
        if dialect_name == "sqlite" and raw_db:
            raw_db = Path(raw_db).name

        return {
            "connected": True,
            "dialect": dialect_name,
            "database": raw_db,
            "latency_ms": latency_ms,
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        dialect_name = getattr(getattr(eng, "dialect", None), "name", "unknown") if eng else "unknown"
        return {
            "connected": False,
            "dialect": dialect_name,
            "database": getattr(getattr(eng, "url", None), "database", "unknown") if eng else "unknown",
            "latency_ms": latency_ms,
            "error": str(exc),
        }


def close_db_engine() -> None:
    """Gracefully disposes connection pool upon application shutdown."""
    global _engine, _session_maker
    if _engine is not None:
        _engine.dispose()
        _engine = None
        _session_maker = None
