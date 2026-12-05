"""
CrowdSense Backend - SQLAlchemy 2.0 Declarative Base and Cross-Dialect Types
Defines modern typed ORM foundations with PostgreSQL JSONB and native UUID mappings.
"""

from datetime import datetime, timezone

from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.types import JSON


def utc_now() -> datetime:
    """Returns timezone-aware current UTC datetime."""
    return datetime.now(timezone.utc)


# Cross-dialect JSONB type: compiles to native postgresql.JSONB on PostgreSQL, standard JSON elsewhere
JSONBType = JSON().with_variant(postgresql.JSONB(), "postgresql")


class Base(DeclarativeBase):
    """Base declarative class for all CrowdSense SQLAlchemy 2.0 models."""
