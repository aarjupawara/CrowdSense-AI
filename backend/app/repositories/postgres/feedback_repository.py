"""
CrowdSense Backend - PostgreSQL Feedback Repository Adapter
Implements IFeedbackRepository with persistence to visit_feedback table.
"""

from uuid import NAMESPACE_DNS, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.feedback import VisitFeedbackModel
from backend.app.repositories.interfaces import IFeedbackRepository
from src.personalization.feedback_schema import UserVisitFeedback


def _to_uuid(val: str | UUID) -> UUID:
    """Safely converts string or UUID to a valid UUID."""
    if isinstance(val, UUID):
        return val
    try:
        return UUID(str(val))
    except (ValueError, AttributeError):
        return uuid5(NAMESPACE_DNS, str(val))


class PostgresFeedbackRepository(IFeedbackRepository):
    """PostgreSQL-backed adapter for user visit feedback submissions."""

    def __init__(self, session: Session):
        self.session = session

    def save(self, feedback: UserVisitFeedback) -> None:
        """Stores a post-visit feedback submission."""
        uid = _to_uuid(feedback.user_id)
        rel_assessment = getattr(feedback, "related_assessment_id", None)
        rel_id = _to_uuid(rel_assessment) if rel_assessment else None
        comment_text = getattr(feedback, "free_text_comment", None) or getattr(feedback, "comments", None)
        perceived = getattr(feedback, "perceived_crowd_level", None)

        record = VisitFeedbackModel(
            id=uuid4(),
            user_id=uid,
            destination_name=feedback.destination_name,
            reported_experience=feedback.reported_experience,
            perceived_crowd_level=perceived,
            comments=comment_text,
            related_assessment_id=rel_id,
            created_at=utc_now(),
        )
        self.session.add(record)
        self.session.flush()

    def get_by_user(self, user_id: str) -> list[UserVisitFeedback]:
        """Retrieves feedback records submitted by a specific user."""
        uid = _to_uuid(user_id)
        stmt = (
            select(VisitFeedbackModel)
            .where(VisitFeedbackModel.user_id == uid)
            .order_by(VisitFeedbackModel.created_at.desc())
        )
        records = self.session.execute(stmt).scalars().all()
        return [
            UserVisitFeedback(
                user_id=str(r.user_id),
                destination_name=r.destination_name,
                visit_timestamp=r.created_at.isoformat() if r.created_at else utc_now().isoformat(),
                reported_experience=r.reported_experience,
                free_text_comment=r.comments,
                submitted_at=r.created_at.isoformat() if r.created_at else utc_now().isoformat(),
            )
            for r in records
        ]

    def get_by_destination(self, destination_name: str) -> list[UserVisitFeedback]:
        """Retrieves feedback records submitted for a specific destination."""
        norm_name = destination_name.strip().lower()
        stmt = (
            select(VisitFeedbackModel)
            .order_by(VisitFeedbackModel.created_at.desc())
        )
        records = self.session.execute(stmt).scalars().all()
        matching = [r for r in records if r.destination_name.strip().lower() == norm_name]
        return [
            UserVisitFeedback(
                user_id=str(r.user_id),
                destination_name=r.destination_name,
                visit_timestamp=r.created_at.isoformat() if r.created_at else utc_now().isoformat(),
                reported_experience=r.reported_experience,
                free_text_comment=r.comments,
                submitted_at=r.created_at.isoformat() if r.created_at else utc_now().isoformat(),
            )
            for r in matching
        ]

