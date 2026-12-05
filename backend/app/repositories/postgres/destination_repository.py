"""
CrowdSense Backend - PostgreSQL Saved Destination Repository
"""

from uuid import NAMESPACE_DNS, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.saved_destination import SavedDestinationModel


def _to_uuid(val: str | UUID) -> UUID:
    if isinstance(val, UUID):
        return val
    try:
        return UUID(str(val))
    except (ValueError, AttributeError):
        return uuid5(NAMESPACE_DNS, str(val))


class PostgresDestinationRepository:
    """Manages bookmarking and retrieval of saved user destinations."""

    def __init__(self, session: Session):
        self.session = session

    def save_destination(self, user_id: str | UUID, destination_reference: str) -> SavedDestinationModel:
        """Saves a destination reference for a user if not already bookmarked."""
        uid = _to_uuid(user_id)
        norm_ref = destination_reference.strip()

        stmt = select(SavedDestinationModel).where(
            SavedDestinationModel.user_id == uid,
            SavedDestinationModel.destination_reference == norm_ref,
        )
        existing = self.session.execute(stmt).scalar_one_or_none()
        if existing:
            return existing

        record = SavedDestinationModel(
            id=uuid4(),
            user_id=uid,
            destination_reference=norm_ref,
            created_at=utc_now(),
        )
        self.session.add(record)
        self.session.flush()
        return record

    def get_saved_by_user(self, user_id: str | UUID) -> list[SavedDestinationModel]:
        """Retrieves all destinations bookmarked by a user."""
        uid = _to_uuid(user_id)
        stmt = (
            select(SavedDestinationModel)
            .where(SavedDestinationModel.user_id == uid)
            .order_by(SavedDestinationModel.created_at.desc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def remove_saved(self, user_id: str | UUID, destination_reference: str) -> bool:
        """Removes a bookmarked destination by reference name."""
        uid = _to_uuid(user_id)
        stmt = select(SavedDestinationModel).where(
            SavedDestinationModel.user_id == uid,
            SavedDestinationModel.destination_reference == destination_reference.strip(),
        )
        record = self.session.execute(stmt).scalar_one_or_none()
        if record:
            self.session.delete(record)
            self.session.flush()
            return True
        return False

    def remove_saved_by_id(self, user_id: str | UUID, saved_id: str | UUID) -> bool:
        """Removes a bookmarked destination by UUID ensuring user ownership."""
        uid = _to_uuid(user_id)
        sid = _to_uuid(saved_id)
        stmt = select(SavedDestinationModel).where(
            SavedDestinationModel.id == sid,
            SavedDestinationModel.user_id == uid,
        )
        record = self.session.execute(stmt).scalar_one_or_none()
        if record:
            self.session.delete(record)
            self.session.flush()
            return True
        return False
