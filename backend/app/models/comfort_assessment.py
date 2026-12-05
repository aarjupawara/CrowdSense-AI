"""
CrowdSense Backend - Comfort Assessment History SQLAlchemy 2.0 ORM Model
"""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Float, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base, JSONBType, utc_now


class ComfortAssessmentModel(Base):
    """Historical crowd comfort assessment record preserving explanation evidence."""

    __tablename__ = "comfort_assessments"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    destination_reference: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    activity_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    planned_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    assessment_status: Mapped[str] = mapped_column(String(50), nullable=False)
    preference_match_score: Mapped[float] = mapped_column(Float, nullable=False)
    reasons: Mapped[list[str]] = mapped_column(JSONBType, default=list, nullable=False)
    factors_considered: Mapped[list[str]] = mapped_column(JSONBType, default=list, nullable=False)
    unavailable_factors: Mapped[list[str]] = mapped_column(JSONBType, default=list, nullable=False)
    evidence_metadata: Mapped[dict[str, Any]] = mapped_column(JSONBType, default=dict, nullable=False)
    model_versions: Mapped[dict[str, Any]] = mapped_column(JSONBType, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["UserModel"] = relationship("UserModel", back_populates="assessments")  # noqa: F821
