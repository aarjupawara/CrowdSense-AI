"""
CrowdSense Backend - PostgreSQL Refresh Token Repository
Manages token storage, rotation tracking, reuse detection, and revocation.
"""

from datetime import datetime
from uuid import NAMESPACE_DNS, UUID, uuid4, uuid5

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.refresh_token import RefreshTokenModel


def _to_uuid(val: str | UUID) -> UUID:
    if isinstance(val, UUID):
        return val
    try:
        return UUID(str(val))
    except (ValueError, AttributeError):
        return uuid5(NAMESPACE_DNS, str(val))


class PostgresRefreshTokenRepository:
    """Manages refresh token persistence, validation, and revocation."""

    def __init__(self, session: Session):
        self.session = session

    def create_token(
        self,
        user_id: str | UUID,
        token_identifier: str,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshTokenModel:
        """Stores a new hashed refresh token."""
        uid = _to_uuid(user_id)
        record = RefreshTokenModel(
            id=uuid4(),
            user_id=uid,
            token_identifier=token_identifier,
            token_hash=token_hash,
            expires_at=expires_at,
            revoked_at=None,
            created_at=utc_now(),
            replaced_by_token_id=None,
        )
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_identifier(self, token_identifier: str) -> RefreshTokenModel | None:
        """Retrieves a refresh token by unique JTI identifier."""
        stmt = select(RefreshTokenModel).where(
            RefreshTokenModel.token_identifier == token_identifier
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def revoke_token(
        self, token_identifier: str, replaced_by_id: UUID | None = None
    ) -> bool:
        """Revokes a refresh token and tracks replacement during rotation."""
        record = self.get_by_identifier(token_identifier)
        if record and record.revoked_at is None:
            record.revoked_at = utc_now()
            if replaced_by_id:
                record.replaced_by_token_id = replaced_by_id
            self.session.add(record)
            self.session.flush()
            return True
        return False

    def revoke_all_for_user(self, user_id: str | UUID) -> int:
        """Revokes all active refresh tokens for a user (e.g., security incident or logout all devices)."""
        uid = _to_uuid(user_id)
        stmt = (
            update(RefreshTokenModel)
            .where(
                RefreshTokenModel.user_id == uid,
                RefreshTokenModel.revoked_at.is_(None),
            )
            .values(revoked_at=utc_now())
        )
        result = self.session.execute(stmt)
        self.session.flush()
        return result.rowcount
