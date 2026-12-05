"""
CrowdSense Backend - Global Exception and Error Handling Middleware
Standardizes all API error responses to the unified CrowdSense envelope.
"""

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.app.core.exceptions import CrowdSenseException

logger = logging.getLogger("ErrorHandling")


def build_error_envelope(
    code: str,
    message: str,
    request_id: str,
    details: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Constructs the standard error envelope."""
    envelope = {
        "error": {
            "code": code,
            "message": message,
            "request_id": request_id,
            "details": details or {}
        }
    }
    return envelope


def register_exception_handlers(app: FastAPI) -> None:
    """Registers global exception handlers on the FastAPI application."""

    @app.exception_handler(CrowdSenseException)
    async def handle_crowdsense_exception(request: Request, exc: CrowdSenseException) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning(
            f"[{request_id}] Domain Exception: {exc.code} - {exc.message} (Status {exc.status_code})"
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=build_error_envelope(
                code=exc.code,
                message=exc.message,
                request_id=request_id,
                details=exc.details
            )
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.info(f"[{request_id}] Request Validation Error: {exc.errors()}")
        formatted_errors = []
        for err in exc.errors():
            loc = " -> ".join(str(p) for p in err.get("loc", []))
            formatted_errors.append({
                "field": loc,
                "issue": err.get("msg"),
                "type": err.get("type")
            })

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=build_error_envelope(
                code="VALIDATION_ERROR",
                message="Request payload failed structural validation.",
                request_id=request_id,
                details={"validation_errors": formatted_errors}
            )
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        code_str = "HTTP_ERROR"
        if exc.status_code == 404:
            code_str = "RESOURCE_NOT_FOUND"
        elif exc.status_code == 405:
            code_str = "METHOD_NOT_ALLOWED"
        elif exc.status_code == 401:
            code_str = "UNAUTHORIZED"
        elif exc.status_code == 403:
            code_str = "FORBIDDEN"

        return JSONResponse(
            status_code=exc.status_code,
            content=build_error_envelope(
                code=code_str,
                message=str(exc.detail),
                request_id=request_id,
                details={}
            )
        )

    @app.exception_handler(OperationalError)
    async def handle_operational_error(request: Request, exc: OperationalError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(f"[{request_id}] Database Operational Error: {exc}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=build_error_envelope(
                code="DATABASE_UNAVAILABLE",
                message="The database service is currently unavailable. Please verify connectivity.",
                request_id=request_id,
                details={}
            )
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(f"[{request_id}] Unhandled System Exception: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=build_error_envelope(
                code="INTERNAL_SERVER_ERROR",
                message="An unexpected server error occurred. Please contact CrowdSense support.",
                request_id=request_id,
                details={}
            )
        )
