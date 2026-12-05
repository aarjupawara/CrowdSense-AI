"""
CrowdSense Backend - Saved Destination SQLAlchemy 2.0 ORM Model
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base, utc_now


class SavedDestinationModel(Base):
    """User-bookmarked destination entity."""

    __tablename__ = "saved_destinations"
    __table_args__ = (
        UniqueConstraint("user_id", "destination_reference", name="uq_user_saved_dest"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    destination_reference: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["UserModel"] = relationship("UserModel", back_populates="saved_destinations")  # noqa: F821
