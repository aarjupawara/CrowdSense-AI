"""
CrowdSense Backend - Post-Visit Feedback Service
Captures structured user impressions to support future model evaluation and Bayesian personalization.
"""

from typing import Any

from backend.app.repositories.interfaces import IFeedbackRepository
from backend.app.repositories.memory import InMemoryFeedbackRepository
from src.personalization.feedback_schema import UserVisitFeedback

_default_feedback_repo = InMemoryFeedbackRepository()


class FeedbackService:
    """Manages post-visit user feedback submissions."""

    def __init__(self, feedback_repo: IFeedbackRepository | None = None):
        self.repo = feedback_repo or _default_feedback_repo

    def submit_feedback(self, feedback: UserVisitFeedback) -> dict[str, Any]:
        """Validates and stores user feedback submission."""
        self.repo.save(feedback)
        return {
            "feedback_id": feedback.feedback_id,
            "status": "received",
            "message": "Thank you for your feedback! Your report helps improve CrowdSense comfort recommendations.",
            "submitted_at": feedback.submitted_at
        }

    def get_user_history(self, user_id: str) -> list[dict[str, Any]]:
        """Retrieves feedback submissions for a specific user."""
        records = self.repo.get_by_user(user_id)
        return [r.model_dump() for r in records]


_feedback_service_instance: FeedbackService | None = None


def get_feedback_service() -> FeedbackService:
    """Singleton getter for FeedbackService."""
    global _feedback_service_instance
    if _feedback_service_instance is None:
        _feedback_service_instance = FeedbackService(feedback_repo=_default_feedback_repo)
    return _feedback_service_instance
