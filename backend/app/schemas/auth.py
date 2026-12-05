"""
CrowdSense Backend - Authentication and User Pydantic Schemas
Defines request and response contracts for registration, login, token refresh, and user profiles.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserRegisterRequest(BaseModel):
    """User registration payload."""
    email: str = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, description="User password (min 8 characters with letters and numbers/symbols)")
    username: str | None = Field(default=None, max_length=100, description="Optional display username")


class UserLoginRequest(BaseModel):
    """User login credential payload."""
    email: str = Field(..., description="Registered email address")
    password: str = Field(..., description="Account password")


class UserResponse(BaseModel):
    """Public user identity representation."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    username: str | None = None
    role: str = "user"
    is_active: bool = True
    created_at: datetime


class TokenResponse(BaseModel):
    """Authentication token bundle returned upon successful login or registration."""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = Field(..., description="Access token expiration in seconds")
    user: UserResponse


class RefreshTokenRequest(BaseModel):
    """Token refresh payload."""
    refresh_token: str = Field(..., description="Cryptographically signed refresh token")


class UserUpdateRequest(BaseModel):
    """Partial user profile update payload."""
    username: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None)
