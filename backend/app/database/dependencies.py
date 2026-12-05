"""
CrowdSense Backend - FastAPI Database Dependency
Provides request-scoped Session with automatic transaction commit/rollback.
"""

from collections.abc import Generator

from sqlalchemy.orm import Session

from backend.app.database.session import get_session_maker


def get_db_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency yielding a managed Session per request.
    Automatically commits on normal completion and rolls back on unhandled error.
    """
    session_maker = get_session_maker()
    with session_maker() as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
