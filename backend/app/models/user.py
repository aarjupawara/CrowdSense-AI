"""
CrowdSense Backend - User SQLAlchemy 2.0 ORM Model
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base, utc_now


class UserModel(Base):
    """User account entity representing registered platform users."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(100), unique=True, index=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="user", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # User-private relationships (cascades strictly to user personal data)
    profile: Mapped["UserProfileModel | None"] = relationship(  # noqa: F821
        "UserProfileModel", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    conversations: Mapped[list["ConversationModel"]] = relationship(  # noqa: F821
        "ConversationModel", back_populates="user", cascade="all, delete-orphan"
    )
    feedbacks: Mapped[list["VisitFeedbackModel"]] = relationship(  # noqa: F821
        "VisitFeedbackModel", back_populates="user", cascade="all, delete-orphan"
    )
    saved_destinations: Mapped[list["SavedDestinationModel"]] = relationship(  # noqa: F821
        "SavedDestinationModel", back_populates="user", cascade="all, delete-orphan"
    )
    assessments: Mapped[list["ComfortAssessmentModel"]] = relationship(  # noqa: F821
        "ComfortAssessmentModel", back_populates="user", cascade="all, delete-orphan"
    )
    refresh_tokens: Mapped[list["RefreshTokenModel"]] = relationship(  # noqa: F821
        "RefreshTokenModel", back_populates="user", cascade="all, delete-orphan"
    )
