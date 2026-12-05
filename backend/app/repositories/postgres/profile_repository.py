"""
CrowdSense Backend - PostgreSQL Profile Repository Adapter
Implements IProfileRepository with full round-trip conversion to PersonalComfortProfile.
"""

from uuid import NAMESPACE_DNS, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.user_profile import UserProfileModel
from backend.app.repositories.interfaces import IProfileRepository
from src.personalization.profile_schema import (
    CrowdTolerance,
    EnvironmentType,
    NoiseTolerance,
    PersonalComfortProfile,
    PersonalSpacePreference,
    PreferenceSource,
    QueueTolerance,
    TimePreference,
)


def _to_uuid(user_id: str | UUID) -> UUID:
    """Safely converts string or UUID to a valid UUID."""
    if isinstance(user_id, UUID):
        return user_id
    try:
        return UUID(str(user_id))
    except (ValueError, AttributeError):
        return uuid5(NAMESPACE_DNS, str(user_id))


class PostgresProfileRepository(IProfileRepository):
    """PostgreSQL-backed adapter for user comfort profiles."""

    def __init__(self, session: Session):
        self.session = session

    def get(self, user_id: str) -> PersonalComfortProfile | None:
        """Retrieves and deserializes PersonalComfortProfile from PostgreSQL."""
        uid = _to_uuid(user_id)
        stmt = select(UserProfileModel).where(UserProfileModel.user_id == uid)
        record = self.session.execute(stmt).scalar_one_or_none()
        if record is None:
            return None

        # Reconstruct typed enums
        try:
            overall = CrowdTolerance(record.overall_crowd_tolerance)
        except ValueError:
            overall = CrowdTolerance.MODERATE_TOLERANCE

        try:
            space = PersonalSpacePreference(record.personal_space_preference)
        except ValueError:
            space = PersonalSpacePreference.COMFORTABLE_NORMAL

        try:
            noise = NoiseTolerance(record.noise_tolerance)
        except ValueError:
            noise = NoiseTolerance.MODERATE_NOISE

        try:
            queue = QueueTolerance(record.queue_tolerance)
        except ValueError:
            queue = QueueTolerance.MODERATE_WAIT

        env = None
        if record.preferred_environment:
            try:
                env = EnvironmentType(record.preferred_environment)
            except ValueError:
                env = None

        times = []
        for t in record.preferred_visit_times or []:
            try:
                times.append(TimePreference(t))
            except ValueError:
                pass

        act_tol = {}
        for k, v in (record.activity_tolerances or {}).items():
            try:
                act_tol[k] = CrowdTolerance(v)
            except ValueError:
                pass

        pref_sources = {}
        for k, v in (record.preference_sources or {}).items():
            try:
                pref_sources[k] = PreferenceSource(v)
            except ValueError:
                pass

        profile = PersonalComfortProfile(
            user_id=str(user_id),
            profile_version=record.profile_version,
            overall_crowd_tolerance=overall,
            personal_space_preference=space,
            noise_tolerance=noise,
            queue_tolerance=queue,
            preferred_environment=env,
            preferred_visit_times=times,
            activity_tolerances=act_tol,
            preference_sources=pref_sources,
            unknown_fields=record.unknown_fields or [],
            is_complete=record.is_complete,
            summary_text=record.summary_text,
            created_at=record.created_at.isoformat() if record.created_at else utc_now().isoformat(),
            updated_at=record.updated_at.isoformat() if record.updated_at else utc_now().isoformat(),
        )
        return profile

    def save(self, profile: PersonalComfortProfile) -> None:
        """Serializes and persists PersonalComfortProfile to PostgreSQL."""
        uid = _to_uuid(profile.user_id)
        stmt = select(UserProfileModel).where(UserProfileModel.user_id == uid)
        record = self.session.execute(stmt).scalar_one_or_none()

        times_raw = [t.value if hasattr(t, "value") else str(t) for t in profile.preferred_visit_times]
        act_raw = {k: (v.value if hasattr(v, "value") else str(v)) for k, v in profile.activity_tolerances.items()}
        src_raw = {k: (v.value if hasattr(v, "value") else str(v)) for k, v in profile.preference_sources.items()}

        if record is None:
            record = UserProfileModel(
                id=uuid4(),
                user_id=uid,
                profile_version=profile.profile_version,
                overall_crowd_tolerance=profile.overall_crowd_tolerance.value,
                personal_space_preference=profile.personal_space_preference.value,
                noise_tolerance=profile.noise_tolerance.value,
                queue_tolerance=profile.queue_tolerance.value,
                preferred_environment=profile.preferred_environment.value if profile.preferred_environment else None,
                preferred_visit_times=times_raw,
                activity_tolerances=act_raw,
                preference_sources=src_raw,
                unknown_fields=list(profile.unknown_fields),
                is_complete=profile.is_complete,
                summary_text=profile.summary_text,
                created_at=utc_now(),
                updated_at=utc_now(),
            )
            self.session.add(record)
        else:
            record.profile_version = profile.profile_version
            record.overall_crowd_tolerance = profile.overall_crowd_tolerance.value
            record.personal_space_preference = profile.personal_space_preference.value
            record.noise_tolerance = profile.noise_tolerance.value
            record.queue_tolerance = profile.queue_tolerance.value
            record.preferred_environment = profile.preferred_environment.value if profile.preferred_environment else None
            record.preferred_visit_times = times_raw
            record.activity_tolerances = act_raw
            record.preference_sources = src_raw
            record.unknown_fields = list(profile.unknown_fields)
            record.is_complete = profile.is_complete
            record.summary_text = profile.summary_text
            record.updated_at = utc_now()
            self.session.add(record)

        self.session.flush()

    def delete(self, user_id: str) -> bool:
        """Deletes comfort profile for a user."""
        uid = _to_uuid(user_id)
        stmt = select(UserProfileModel).where(UserProfileModel.user_id == uid)
        record = self.session.execute(stmt).scalar_one_or_none()
        if record:
            self.session.delete(record)
            self.session.flush()
            return True
        return False
