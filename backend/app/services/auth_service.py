"""
CrowdSense Backend - Authentication and User Service
Orchestrates registration, Argon2 verification, JWT issuance, token rotation, and account lifecycle.
"""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from jwt import PyJWTError
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    normalize_email,
    validate_password_strength,
    verify_password,
)
from backend.app.database.base import utc_now
from backend.app.models.user import UserModel
from backend.app.repositories.postgres.token_repository import PostgresRefreshTokenRepository
from backend.app.repositories.postgres.user_repository import PostgresUserRepository
from backend.app.schemas.auth import TokenResponse, UserResponse, UserUpdateRequest


class AuthService:
    """Business service governing authentication and account identity."""

    def __init__(self, session: Session):
        self.session = session
        self.user_repo = PostgresUserRepository(session)
        self.token_repo = PostgresRefreshTokenRepository(session)
        self.settings = get_settings()

    def register(self, email: str, password: str, username: str | None = None) -> TokenResponse:
        """Registers a new user account, hashes credentials with Argon2, and issues initial tokens."""
        norm_email = normalize_email(email)

        # 1. Validate password complexity
        is_valid, msg = validate_password_strength(password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=msg,
            )

        # 2. Check for duplicate email
        existing_user = self.user_repo.get_by_email(norm_email)
        if existing_user is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email address is already registered.",
            )

        # 3. Check for duplicate username if provided
        if username and self.user_repo.get_by_username(username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This username is already taken.",
            )

        # 4. Hash password with Argon2
        hashed = hash_password(password)
        user = self.user_repo.create(
            email=norm_email,
            password_hash=hashed,
            username=username,
            role="user",
        )

        return self._issue_token_bundle(user)

    def login(self, email: str, password: str) -> TokenResponse:
        """Authenticates user credentials and returns new token bundle."""
        norm_email = normalize_email(email)
        user = self.user_repo.get_by_email(norm_email)

        # Generic error message to prevent account enumeration
        invalid_credentials_exc = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

        if user is None:
            raise invalid_credentials_exc

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive. Please contact support.",
            )

        if not verify_password(password, user.password_hash):
            raise invalid_credentials_exc

        # Update last login timestamp
        user.last_login_at = utc_now()
        self.user_repo.update(user)

        return self._issue_token_bundle(user)

    def refresh(self, raw_refresh_token: str) -> TokenResponse:
        """
        Validates refresh token, executes rotation, revokes previous token,
        and detects potential reuse attacks.
        """
        payload = decode_token(raw_refresh_token, expected_type="refresh")
        jti = payload.get("jti")
        user_id = payload.get("sub")

        token_record = self.token_repo.get_by_identifier(jti)

        # Token reuse detection: if a revoked token is presented, revoke all active sessions for this user!
        if token_record and token_record.revoked_at is not None:
            self.token_repo.revoke_all_for_user(user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Revoked refresh token presented. Security alert: All active sessions have been terminated.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        now_utc = datetime.now(timezone.utc)
        record_exp = token_record.expires_at if token_record else None
        if record_exp and record_exp.tzinfo is None:
            record_exp = record_exp.replace(tzinfo=timezone.utc)

        if token_record is None or record_exp < now_utc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token is invalid or expired.",
                headers={"WWW-Authenticate": "Bearer"},
            )


        user = self.user_repo.get_by_id(user_id)
        if user is None or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account not found or inactive.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Issue new token bundle
        new_bundle = self._issue_token_bundle(user)

        # Mark old token as revoked and track replacement
        new_token_payload = decode_token(new_bundle.refresh_token, expected_type="refresh")
        new_record = self.token_repo.get_by_identifier(new_token_payload["jti"])
        new_record_id = new_record.id if new_record else None
        self.token_repo.revoke_token(jti, replaced_by_id=new_record_id)

        return new_bundle

    def logout(self, raw_refresh_token: str) -> None:
        """Revokes refresh token on user logout."""
        try:
            payload = decode_token(raw_refresh_token, expected_type="refresh")
            jti = payload.get("jti")
            if jti:
                self.token_repo.revoke_token(jti)
        except (PyJWTError, HTTPException):
            # Tolerant logout: even if token is already expired/invalid, logout is idempotent
            pass


    def get_current_user_profile(self, user_id: str | UUID) -> UserResponse:
        """Retrieves public user profile."""
        user = self.user_repo.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        return UserResponse(
            id=str(user.id),
            email=user.email,
            username=user.username,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
        )

    def update_user_profile(
        self,
        user_id: str | UUID,
        updates: UserUpdateRequest,
    ) -> UserResponse:
        """Applies partial updates to authenticated user's account with uniqueness validation."""
        user = self.user_repo.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )

        # Update username if provided
        if updates.username is not None and updates.username.strip():
            clean_username = updates.username.strip()
            if clean_username != user.username:
                existing_uname = self.user_repo.get_by_username(clean_username)
                if existing_uname and str(existing_uname.id) != str(user.id):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="This username is already taken.",
                    )
                user.username = clean_username

        # Update email if provided
        if updates.email is not None and updates.email.strip():
            clean_email = normalize_email(updates.email)
            if clean_email != user.email:
                existing_email = self.user_repo.get_by_email(clean_email)
                if existing_email and str(existing_email.id) != str(user.id):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="An account with this email address is already registered.",
                    )
                user.email = clean_email

        self.user_repo.update(user)
        return UserResponse(
            id=str(user.id),
            email=user.email,
            username=user.username,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
        )


    def delete_account(self, user_id: str | UUID) -> bool:
        """Deletes user account (cascades to user-private personal data; sensor data untouched)."""
        return self.user_repo.delete(user_id)

    def _issue_token_bundle(self, user: UserModel) -> TokenResponse:
        """Internal helper to mint access & refresh tokens and persist refresh token hash."""
        access_tok, _, _exp_access = create_access_token(
            user_id=user.id,
            email=user.email,
            role=user.role,
        )
        refresh_tok, jti, token_hash, exp_refresh = create_refresh_token(user_id=user.id)

        # Persist refresh token hash
        self.token_repo.create_token(
            user_id=user.id,
            token_identifier=jti,
            token_hash=token_hash,
            expires_at=exp_refresh,
        )

        user_resp = UserResponse(
            id=str(user.id),
            email=user.email,
            username=user.username,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
        )

        expires_in = int(self.settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
        return TokenResponse(
            access_token=access_tok,
            refresh_token=refresh_tok,
            token_type="Bearer",
            expires_in=expires_in,
            user=user_resp,
        )
