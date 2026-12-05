"""
CrowdSense Backend - Refresh Token SQLAlchemy 2.0 ORM Model
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base, utc_now


class RefreshTokenModel(Base):
    """Hashed refresh token entity for rotation, reuse detection, and revocation."""

    __tablename__ = "refresh_tokens"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_identifier: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)  # JTI
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    replaced_by_token_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)

    user: Mapped["UserModel"] = relationship("UserModel", back_populates="refresh_tokens")  # noqa: F821
