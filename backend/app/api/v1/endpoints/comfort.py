"""
CrowdSense API v1 - Personalized Comfort & Quieter-Time Endpoints
"""

import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

logger = logging.getLogger("ComfortAPI")


from backend.app.core.security import AuthenticatedUser, get_current_active_user
from backend.app.database.dependencies import get_db_session
from backend.app.repositories.postgres.assessment_repository import PostgresAssessmentRepository
from backend.app.repositories.postgres.user_repository import PostgresUserRepository
from backend.app.schemas.assessment import AssessmentRecordResponse
from backend.app.schemas.comfort import (
    ComfortAssessmentRequest,
    ComfortAssessmentResponse,
)
from backend.app.schemas.recommendations import (
    QuieterTimeRequest,
    QuieterTimeResponse,
)
from backend.app.services.comfort_service import (
    ComfortAssessmentService,
    get_comfort_service,
)
from backend.app.services.recommendation_service import (
    RecommendationService,
    get_recommendation_service,
)

router = APIRouter()


@router.post("/assess", response_model=ComfortAssessmentResponse, summary="Assess destination comfort for a personalized profile")
def assess_destination_comfort(
    request: ComfortAssessmentRequest,
    service: ComfortAssessmentService = Depends(get_comfort_service),
    session: Session = Depends(get_db_session),
) -> ComfortAssessmentResponse:
    """
    Evaluates venue conditions against user's specific comfort profile.
    Produces a transparent score between 0 and 100 with explainable factor breakdown.
    Persists historical assessment record for the user.
    """
    result = service.assess(
        user_id=request.user_id,
        destination_name=request.destination_name,
        activity_type=request.activity_type,
        planned_time=request.planned_time,
        footfall_forecast=request.footfall_forecast,
        image_estimate=request.image_estimate
    )

    # Persist assessment record if user exists in the database
    if request.user_id:
        try:
            user_repo = PostgresUserRepository(session)
            if user_repo.get_by_id(request.user_id):
                repo = PostgresAssessmentRepository(session)
                repo.save_assessment(
                    user_id=request.user_id,
                    destination_reference=request.destination_name,
                    assessment_status=result.get("assessment_status", "insufficient_data"),
                    preference_match_score=float(result.get("preference_match_score", 0.0)),
                    activity_type=request.activity_type,
                    reasons=result.get("reasons", []),
                    factors_considered=result.get("factors_considered", []),
                    unavailable_factors=result.get("unavailable_factors", []),
                    evidence_metadata=result.get("crowd_metrics_used", {}),
                    model_versions=result.get("models_evaluated", {}),
                )
        except (SQLAlchemyError, ValueError) as exc:
            session.rollback()
            logger.warning("Could not persist comfort assessment record: %s", exc)



    return ComfortAssessmentResponse(**result)


@router.get(
    "/history",
    response_model=list[AssessmentRecordResponse],
    summary="Retrieve user's historical comfort assessments",
)
def get_assessment_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    session: Session = Depends(get_db_session),
) -> list[AssessmentRecordResponse]:
    """Retrieves paginated comfort assessment history for the authenticated user."""
    repo = PostgresAssessmentRepository(session)
    records = repo.get_by_user(user_id=current_user.id, limit=limit, offset=offset)
    return [
        AssessmentRecordResponse(
            id=str(r.id),
            user_id=str(r.user_id),
            destination_reference=r.destination_reference,
            activity_type=r.activity_type,
            planned_time=r.planned_time,
            assessment_status=r.assessment_status,
            preference_match_score=r.preference_match_score,
            reasons=r.reasons or [],
            factors_considered=r.factors_considered or [],
            unavailable_factors=r.unavailable_factors or [],
            evidence_metadata=r.evidence_metadata or {},
            model_versions=r.model_versions or {},
            created_at=r.created_at,
        )
        for r in records
    ]


@router.post("/quieter-times", response_model=QuieterTimeResponse, summary="Find quieter alternative visiting windows")

def find_quieter_times(
    request: QuieterTimeRequest,
    service: RecommendationService = Depends(get_recommendation_service)
) -> QuieterTimeResponse:
    """
    Explores forward forecast horizons to identify and rank candidate visiting hours
    where pedestrian crowd density is significantly calmer.
    """
    result = service.find_quieter_times(
        user_id=request.user_id,
        location_name=request.location_name,
        current_time=request.current_time,
        recent_counts=request.recent_counts,
        activity_type=request.activity_type
    )
    return QuieterTimeResponse(**result)
