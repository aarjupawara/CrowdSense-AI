"""
CrowdSense Backend - Common API Schemas
Defines standardized envelopes, error schemas, and baseline health responses.
"""

from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Structured error descriptor."""
    code: str = Field(description="Machine-readable error identifier")
    message: str = Field(description="Human-readable error explanation")
    request_id: str = Field(description="Unique correlation request identifier")
    details: dict[str, Any] = Field(default_factory=dict, description="Supplementary debugging context")


class ErrorEnvelope(BaseModel):
    """Standardized root error envelope."""
    error: ErrorDetail


class HealthResponse(BaseModel):
    """System health check response."""
    status: str = Field(default="healthy", description="API operational status")
    application: str = Field(description="Application title")
    version: str = Field(description="Current build version")
    environment: str = Field(description="Deployment environment (development, staging, production)")


class ReadinessResponse(BaseModel):
    """System readiness check response."""
    application_ready: bool = Field(description="Whether the API is ready to accept production traffic")
    overall_status: str = Field(description="Global operational status (healthy, degraded, unavailable)")
    models: dict[str, Any] = Field(description="Status of individual ML models")
    database: dict[str, Any] = Field(default_factory=dict, description="Database connectivity status and metadata")
