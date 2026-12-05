"""
CrowdSense Backend - Custom Domain Exceptions
Defines standardized exception hierarchy for API error handling.
"""

from typing import Any


class CrowdSenseException(Exception):
    """Base exception for all CrowdSense domain errors."""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_SERVER_ERROR",
        status_code: int = 500,
        details: dict[str, Any] | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}


class InvalidRequestException(CrowdSenseException):
    """Raised when client input fails domain validation."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            message=message,
            code="INVALID_REQUEST",
            status_code=400,
            details=details,
        )


class LocationNotFoundException(CrowdSenseException):
    """Raised when a requested destination or counter location is not recognized."""

    def __init__(self, location_name: str):
        super().__init__(
            message=f"Location '{location_name}' is not recognized or supported by CrowdSense.",
            code="LOCATION_NOT_FOUND",
            status_code=404,
            details={"location_name": location_name},
        )


class UnsupportedHorizonException(CrowdSenseException):
    """Raised when a forecast horizon outside [1, 3, 6, 12, 24] is requested."""

    def __init__(self, horizon: int, supported: list):
        super().__init__(
            message=f"Requested horizon '{horizon}h' is not supported. Supported horizons: {supported} hours.",
            code="UNSUPPORTED_HORIZON",
            status_code=422,
            details={"requested_horizon": horizon, "supported_horizons": supported},
        )


class ModelUnavailableException(CrowdSenseException):
    """Raised when a requested ML model checkpoint is missing or failed to initialize."""

    def __init__(self, model_name: str, reason: str = "Artifact not found"):
        super().__init__(
            message=f"Model '{model_name}' is currently unavailable: {reason}",
            code="MODEL_UNAVAILABLE",
            status_code=503,
            details={"model_name": model_name, "reason": reason},
        )


class InsufficientDataException(CrowdSenseException):
    """Raised when historical or real-time evidence is insufficient to generate an assessment."""

    def __init__(self, message: str, missing_factors: list | None = None):
        super().__init__(
            message=message,
            code="INSUFFICIENT_DATA",
            status_code=422,
            details={"missing_factors": missing_factors or []},
        )


class InvalidImageException(CrowdSenseException):
    """Raised when an uploaded file cannot be decoded as an image or is unsupported."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(
            message=message,
            code="INVALID_IMAGE_FILE",
            status_code=400,
            details=details,
        )


class FileTooLargeException(CrowdSenseException):
    """Raised when an uploaded file exceeds the configured byte ceiling."""

    def __init__(self, max_bytes: int, actual_bytes: int):
        super().__init__(
            message=f"Uploaded file exceeds maximum limit of {max_bytes // (1024*1024)}MB.",
            code="FILE_TOO_LARGE",
            status_code=413,
            details={"max_bytes": max_bytes, "actual_bytes": actual_bytes},
        )


class ConversationNotFoundException(CrowdSenseException):
    """Raised when onboarding session ID is not found in repository."""

    def __init__(self, conversation_id: str):
        super().__init__(
            message=f"Onboarding conversation '{conversation_id}' was not found or has expired.",
            code="CONVERSATION_NOT_FOUND",
            status_code=404,
            details={"conversation_id": conversation_id},
        )


class ProfileNotFoundException(CrowdSenseException):
    """Raised when user profile is not found in repository."""

    def __init__(self, user_id: str):
        super().__init__(
            message=f"Personal comfort profile for user '{user_id}' was not found.",
            code="PROFILE_NOT_FOUND",
            status_code=404,
            details={"user_id": user_id},
        )
