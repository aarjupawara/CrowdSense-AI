"""
CrowdSense Backend - PostgreSQL Comfort Assessment Repository
"""

from uuid import NAMESPACE_DNS, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.comfort_assessment import ComfortAssessmentModel


def _to_uuid(val: str | UUID) -> UUID:
    if isinstance(val, UUID):
        return val
    try:
        return UUID(str(val))
    except (ValueError, AttributeError):
        return uuid5(NAMESPACE_DNS, str(val))


class PostgresAssessmentRepository:
    """Manages persistence of historical comfort assessments."""

    def __init__(self, session: Session):
        self.session = session

    def save_assessment(
        self,
        user_id: str | UUID,
        destination_reference: str,
        assessment_status: str,
        preference_match_score: float,
        activity_type: str | None = None,
        planned_time=None,
        reasons: list[str] | None = None,
        factors_considered: list[str] | None = None,
        unavailable_factors: list[str] | None = None,
        evidence_metadata: dict | None = None,
        model_versions: dict | None = None,
    ) -> ComfortAssessmentModel:
        """Stores a new comfort assessment record."""
        uid = _to_uuid(user_id)
        record = ComfortAssessmentModel(
            id=uuid4(),
            user_id=uid,
            destination_reference=destination_reference.strip(),
            activity_type=activity_type,
            planned_time=planned_time,
            assessment_status=assessment_status,
            preference_match_score=preference_match_score,
            reasons=reasons or [],
            factors_considered=factors_considered or [],
            unavailable_factors=unavailable_factors or [],
            evidence_metadata=evidence_metadata or {},
            model_versions=model_versions or {},
            created_at=utc_now(),
        )
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_user(
        self, user_id: str | UUID, limit: int = 20, offset: int = 0
    ) -> list[ComfortAssessmentModel]:
        """Retrieves paginated comfort assessments for an authenticated user."""
        uid = _to_uuid(user_id)
        stmt = (
            select(ComfortAssessmentModel)
            .where(ComfortAssessmentModel.user_id == uid)
            .order_by(ComfortAssessmentModel.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())

    def get_by_id(self, assessment_id: str | UUID) -> ComfortAssessmentModel | None:
        """Retrieves a single assessment by ID."""
        aid = _to_uuid(assessment_id)
        stmt = select(ComfortAssessmentModel).where(ComfortAssessmentModel.id == aid)
        return self.session.execute(stmt).scalar_one_or_none()
