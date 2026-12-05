"""
CrowdSense API v1 - Authentication and Account Management Endpoints
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.core.security import AuthenticatedUser, require_authenticated_user
from backend.app.database.dependencies import get_db_session
from backend.app.schemas.auth import (
    RefreshTokenRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
    UserUpdateRequest,
)
from backend.app.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
def register(
    request: UserRegisterRequest,
    session: Session = Depends(get_db_session),
) -> TokenResponse:
    """Registers a new user account with Argon2 password hashing and returns token bundle."""
    service = AuthService(session)
    return service.register(
        email=request.email,
        password=request.password,
        username=request.username,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate user and obtain JWT tokens",
)
def login(
    request: UserLoginRequest,
    session: Session = Depends(get_db_session),
) -> TokenResponse:
    """Authenticates credentials against Argon2 hash and issues access & refresh tokens."""
    service = AuthService(session)
    return service.login(email=request.email, password=request.password)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Rotate refresh token and issue new token bundle",
)
def refresh_token(
    request: RefreshTokenRequest,
    session: Session = Depends(get_db_session),
) -> TokenResponse:
    """Validates refresh token, executes token rotation, and invalidates old token."""
    service = AuthService(session)
    return service.refresh(request.refresh_token)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revoke refresh token on logout",
)
def logout(
    request: RefreshTokenRequest,
    session: Session = Depends(get_db_session),
) -> None:
    """Revokes active refresh token to terminate session."""
    service = AuthService(session)
    service.logout(request.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get authenticated user profile",
)
def get_current_user_profile(
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
    session: Session = Depends(get_db_session),
) -> UserResponse:
    """Retrieves account details for the authenticated user."""
    service = AuthService(session)
    return service.get_current_user_profile(current_user.id)


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Update authenticated user account",
)
def update_current_user_profile(
    request: UserUpdateRequest,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
    session: Session = Depends(get_db_session),
) -> UserResponse:
    """Updates account details (username, email) for the authenticated user."""
    service = AuthService(session)
    return service.update_user_profile(current_user.id, request)


@router.delete(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete authenticated user account",
)
def delete_account(
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
    session: Session = Depends(get_db_session),
) -> None:

    """Permanently deletes user account and personal data (sensor/crowd datasets untouched)."""
    service = AuthService(session)
    service.delete_account(current_user.id)
