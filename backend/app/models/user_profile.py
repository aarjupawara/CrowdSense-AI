"""
CrowdSense Backend - User Profile SQLAlchemy 2.0 ORM Model
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base, JSONBType, utc_now


class UserProfileModel(Base):
    """Personal comfort profile entity mapping directly to PersonalComfortProfile schema."""

    __tablename__ = "user_profiles"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    profile_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    overall_crowd_tolerance: Mapped[str] = mapped_column(String(50), nullable=False)
    personal_space_preference: Mapped[str] = mapped_column(String(50), nullable=False)
    noise_tolerance: Mapped[str] = mapped_column(String(50), nullable=False)
    queue_tolerance: Mapped[str] = mapped_column(String(50), nullable=False)
    preferred_environment: Mapped[str | None] = mapped_column(String(50), nullable=True)
    preferred_visit_times: Mapped[list[str]] = mapped_column(JSONBType, default=list, nullable=False)
    activity_tolerances: Mapped[dict[str, str]] = mapped_column(JSONBType, default=dict, nullable=False)
    preference_sources: Mapped[dict[str, str]] = mapped_column(JSONBType, default=dict, nullable=False)
    unknown_fields: Mapped[list[str]] = mapped_column(JSONBType, default=list, nullable=False)
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    summary_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user: Mapped["UserModel"] = relationship("UserModel", back_populates="profile")  # noqa: F821
