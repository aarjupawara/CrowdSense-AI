"""
CrowdSense Backend - User Feedback Schemas
"""


from pydantic import BaseModel

from src.personalization.feedback_schema import ReportedCrowdExperience


class FeedbackSubmitRequest(BaseModel):
    """Payload submitted by user after visiting a destination."""
    user_id: str
    destination_name: str
    visit_timestamp: str
    expected_assessment_status: str | None = None
    reported_experience: ReportedCrowdExperience
    free_text_comment: str | None = None
    consent_for_model_tuning: bool = True


class FeedbackSubmitResponse(BaseModel):
    """Confirmation payload returned upon feedback receipt."""
    feedback_id: str
    status: str
    message: str
    submitted_at: str
