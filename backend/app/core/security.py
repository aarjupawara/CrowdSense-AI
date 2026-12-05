"""
CrowdSense Backend - Authentication and Security Utilities
Implements Argon2id password hashing, JWT access token issuance, refresh token rotation,
and FastAPI Bearer authentication dependencies.
"""

import hashlib
import re
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.core.config import get_settings

# Argon2id password hasher singleton
_password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
)

# HTTP Bearer scheme
bearer_scheme = HTTPBearer(auto_error=False)


# --- Password Hashing & Validation ---

def hash_password(password: str) -> str:
    """Hashes a plaintext password using Argon2id."""
    return _password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against an Argon2id hash with constant-time safety."""
    try:
        return _password_hasher.verify(hashed_password, plain_password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Enforces minimum security requirements for user passwords:
    - At least 8 characters
    - At least one letter
    - At least one digit or special character
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password):
        return False, "Password must contain at least one letter."
    if not re.search(r"[\d\W_]", password):
        return False, "Password must contain at least one number or special character."
    return True, ""


def normalize_email(email: str) -> str:
    """Normalizes an email address by stripping whitespace and converting to lowercase."""
    return email.strip().lower()


def hash_token(raw_token: str) -> str:
    """Creates a deterministic SHA-256 hash of a refresh token for safe storage."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


# --- JWT Token Generation & Verification ---

def create_access_token(
    user_id: str | UUID,
    email: str | None = None,
    role: str = "user",
    expires_delta: timedelta | None = None
) -> tuple[str, str, datetime]:
    """
    Creates a signed JWT access token.
    Returns: (encoded_jwt, jti, expiry_datetime)
    """
    settings = get_settings()
    now = datetime.now(timezone.utc)
    delta = expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expires_at = now + delta
    jti = str(uuid4())

    payload: dict[str, Any] = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "type": "access",
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }

    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, jti, expires_at


def create_refresh_token(
    user_id: str | UUID,
    expires_delta: timedelta | None = None
) -> tuple[str, str, str, datetime]:
    """
    Creates a cryptographically secure refresh token.
    Returns: (raw_refresh_token, jti, token_hash, expiry_datetime)
    """
    settings = get_settings()
    now = datetime.now(timezone.utc)
    delta = expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    expires_at = now + delta
    jti = str(uuid4())

    payload: dict[str, Any] = {
        "sub": str(user_id),
        "type": "refresh",
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }

    raw_token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    token_hash = hash_token(raw_token)
    return raw_token, jti, token_hash, expires_at


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    """
    Decodes and validates a JWT token signature, expiry, and token type claim.
    Raises HTTPException(401) on failure.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["sub", "exp", "iat", "jti", "type"]}
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired. Please authenticate again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or malformed authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if payload.get("type") != expected_type:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token type. Expected '{expected_type}' token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return payload


# --- Authentication Dependencies ---

class AuthenticatedUser:
    """Lightweight value object representing the verified identity of a request."""

    def __init__(
        self,
        id: str,
        email: str | None = None,
        role: str = "user",
        is_active: bool = True,
        is_authenticated: bool = True,
    ):
        self.id = id
        self.email = email
        self.role = role
        self.is_active = is_active
        self.is_authenticated = is_authenticated

    @property
    def user_id(self) -> str:
        return self.id


async def get_current_user(
    auth: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    x_user_id: str | None = Header(default=None, alias="X-User-ID"),
) -> AuthenticatedUser:
    """
    FastAPI dependency resolving the current user from Bearer JWT.
    In development/test environments, supports X-User-ID and dev fallback for Phase 4 compatibility.
    """
    # 1. Preferred: Bearer JWT token
    if auth and auth.credentials:
        payload = decode_token(auth.credentials, expected_type="access")
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token payload missing user subject claim.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return AuthenticatedUser(
            id=str(user_id),
            email=payload.get("email"),
            role=payload.get("role", "user"),
            is_active=True,
            is_authenticated=True,
        )

    # 2. Development / test with explicit X-User-ID
    settings = get_settings()
    if settings.APP_ENV in ("development", "test") and x_user_id and x_user_id.strip():
        return AuthenticatedUser(
            id=x_user_id.strip(),
            email=f"{x_user_id.strip()}@example.com",
            role="user",
            is_active=True,
            is_authenticated=True,
        )

    # 3. Development / test default fallback
    if settings.APP_ENV in ("development", "test"):
        return AuthenticatedUser(
            id="dev_user",
            email="dev_user@example.com",
            role="user",
            is_active=True,
            is_authenticated=False,
        )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Provide a valid Bearer token.",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def require_authenticated_user(
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    """Enforces that an explicit Bearer JWT or verified session was supplied."""
    if not current_user.is_authenticated:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account.",
        )
    return current_user


async def get_current_active_user(
    current_user: AuthenticatedUser = Depends(get_current_user)
) -> AuthenticatedUser:
    """Dependency verifying that the authenticated user account is active."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account."
        )
    return current_user


def get_current_user_id(
    current_user: AuthenticatedUser = Depends(get_current_active_user)
) -> str:
    """Convenience dependency returning just the verified user UUID string."""
    return current_user.id


def verify_user_ownership(resource_owner_id: str | UUID, current_user: AuthenticatedUser) -> None:
    """Ensures cross-user access is strictly forbidden when an authenticated identity is present."""
    if current_user.is_authenticated and str(resource_owner_id).strip() != str(current_user.id).strip():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: You do not have permission to access or modify this resource."
        )

