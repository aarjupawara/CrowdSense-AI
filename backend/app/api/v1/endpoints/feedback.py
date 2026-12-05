"""
CrowdSense API v1 - User Post-Visit Feedback Endpoints
"""

from typing import Any

from fastapi import APIRouter, Depends

from backend.app.core.security import (
    AuthenticatedUser,
    get_current_active_user,
    verify_user_ownership,
)
from backend.app.schemas.feedback import FeedbackSubmitRequest, FeedbackSubmitResponse
from backend.app.services.feedback_service import FeedbackService, get_feedback_service
from src.personalization.feedback_schema import UserVisitFeedback

router = APIRouter()


@router.post("/submit", response_model=FeedbackSubmitResponse, summary="Submit post-visit crowd comfort feedback")
def submit_visit_feedback(
    request: FeedbackSubmitRequest,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: FeedbackService = Depends(get_feedback_service),
) -> FeedbackSubmitResponse:
    """Submits retrospective user impressions after visiting a destination."""
    effective_user_id = request.user_id
    if current_user.is_authenticated and effective_user_id:
        verify_user_ownership(effective_user_id, current_user)
    elif not effective_user_id:
        effective_user_id = current_user.id

    feedback_obj = UserVisitFeedback(
        user_id=effective_user_id,
        destination_name=request.destination_name,
        visit_timestamp=request.visit_timestamp,
        expected_assessment_status=request.expected_assessment_status,
        reported_experience=request.reported_experience,
        free_text_comment=request.free_text_comment,
        consent_for_model_tuning=request.consent_for_model_tuning
    )
    result = service.submit_feedback(feedback_obj)
    return FeedbackSubmitResponse(**result)


@router.get("/history/{user_id}", response_model=list[dict[str, Any]], summary="Retrieve user feedback history")
def get_user_feedback_history(
    user_id: str,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: FeedbackService = Depends(get_feedback_service),
) -> list[dict[str, Any]]:
    """Lists prior feedback reports submitted by this user."""
    verify_user_ownership(user_id, current_user)
    return service.get_user_history(user_id)

