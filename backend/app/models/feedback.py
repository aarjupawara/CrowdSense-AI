"""
CrowdSense Backend - Visit Feedback SQLAlchemy 2.0 ORM Model
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base, utc_now


class VisitFeedbackModel(Base):
    """Post-visit user perception and comfort feedback."""

    __tablename__ = "visit_feedback"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    destination_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    reported_experience: Mapped[str] = mapped_column(String(50), nullable=False)
    perceived_crowd_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    related_assessment_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["UserModel"] = relationship("UserModel", back_populates="feedbacks")  # noqa: F821
