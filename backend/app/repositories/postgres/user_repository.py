"""
CrowdSense Backend - PostgreSQL User Repository
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.user import UserModel


class PostgresUserRepository:
    """Manages user persistence operations in PostgreSQL."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, user_id: str | UUID) -> UserModel | None:
        """Retrieves a user by UUID."""
        uid = UUID(str(user_id)) if isinstance(user_id, str) else user_id
        stmt = select(UserModel).where(UserModel.id == uid)
        return self.session.execute(stmt).scalar_one_or_none()

    def get_by_email(self, email: str) -> UserModel | None:
        """Retrieves a user by normalized email."""
        norm_email = email.strip().lower()
        stmt = select(UserModel).where(UserModel.email == norm_email)
        return self.session.execute(stmt).scalar_one_or_none()

    def get_by_username(self, username: str) -> UserModel | None:
        """Retrieves a user by username."""
        stmt = select(UserModel).where(UserModel.username == username.strip())
        return self.session.execute(stmt).scalar_one_or_none()

    def create(
        self,
        email: str,
        password_hash: str,
        username: str | None = None,
        role: str = "user",
    ) -> UserModel:
        """Creates and stores a new user."""
        user = UserModel(
            email=email.strip().lower(),
            username=username.strip() if username else None,
            password_hash=password_hash,
            role=role,
            is_active=True,
            is_verified=False,
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        self.session.add(user)
        self.session.flush()
        return user

    def update(self, user: UserModel) -> UserModel:
        """Updates user timestamps and persists modifications."""
        user.updated_at = utc_now()
        self.session.add(user)
        self.session.flush()
        return user

    def delete(self, user_id: str | UUID) -> bool:
        """Deletes user account (cascades to user-private personal data)."""
        user = self.get_by_id(user_id)
        if user:
            self.session.delete(user)
            self.session.flush()
            return True
        return False
