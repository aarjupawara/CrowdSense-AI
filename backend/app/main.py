"""
CrowdSense Backend - Main FastAPI Application
Tagline: "Know before you go. Go where you feel comfortable."
Initializes routers, CORS, request tracing, and standardized error handling.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.v1.api import api_router
from backend.app.api.v1.endpoints.health import get_health, get_readiness
from backend.app.core.config import get_settings
from backend.app.core.logging import setup_logging
from backend.app.database.session import close_db_engine
from backend.app.middleware.error_handling import register_exception_handlers
from backend.app.middleware.request_id import RequestIDMiddleware
from backend.app.schemas.common import HealthResponse, ReadinessResponse

settings = get_settings()
setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger("CrowdSenseApp")


def init_database_schema() -> None:
    """
    Initializes or upgrades database schema on startup.
    When running with SQLite in development/test, applies Alembic migrations
    (or Base.metadata fallback) so tables are created automatically without manual setup.
    """
    if "sqlite" in settings.DATABASE_URL.lower():
        from alembic import command
        from alembic.config import Config

        alembic_ini = settings.PROJECT_ROOT_PATH / "backend" / "alembic.ini"
        alembic_dir = settings.PROJECT_ROOT_PATH / "backend" / "alembic"
        if alembic_ini.exists():
            try:
                cfg = Config(str(alembic_ini))
                cfg.set_main_option("script_location", str(alembic_dir))
                cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
                command.upgrade(cfg, "head")
                logger.info(f"SQLite schema auto-migrated to head ({settings.masked_database_url})")
                return
            except Exception as e:  # noqa: BLE001
                logger.warning(
                    f"Alembic auto-upgrade encountered issue: {e}. Falling back to Base.metadata.create_all."
                )

        from backend.app.database.base import Base
        from backend.app.database.session import get_engine

        Base.metadata.create_all(bind=get_engine())
        logger.info("Database schema initialized via Base.metadata.create_all.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle event handler for application startup and shutdown."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION} ({settings.APP_ENV})...")
    logger.info(f"Root project directory: {settings.PROJECT_ROOT_PATH}")
    logger.info(f"Active database: {settings.masked_database_url}")
    logger.info(f"Allowed CORS origins: {settings.CORS_ORIGINS}")

    try:
        init_database_schema()
    except Exception as exc:  # noqa: BLE001
        logger.error(f"Database schema initialization warning: {exc}")

    yield
    logger.info(f"Shutting down {settings.APP_NAME}...")
    close_db_engine()



def create_application() -> FastAPI:
    """Factory creating and configuring the FastAPI instance."""
    app = FastAPI(
        title="CrowdSense API",
        description=(
            "AI-Powered Personalized Crowd Intelligence & Comfort Recommendation Platform.\n\n"
            "Tagline: *Know before you go. Go where you feel comfortable.*"
        ),
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )

    # 1. Register Global Exception Handlers
    register_exception_handlers(app)

    # 2. Add Request ID Middleware
    app.add_middleware(RequestIDMiddleware)

    # 3. Add CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 4. Root Health Endpoints (Direct Access)
    app.add_api_route(
        "/health",
        endpoint=get_health,
        methods=["GET"],
        response_model=HealthResponse,
        tags=["Health"]
    )
    app.add_api_route(
        "/ready",
        endpoint=get_readiness,
        methods=["GET"],
        response_model=ReadinessResponse,
        tags=["Health"]
    )

    # 5. Mount API v1 Routers
    app.include_router(api_router, prefix=settings.API_V1_STR)

    @app.get("/", tags=["Root"])
    def root_summary():
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "tagline": "Know before you go. Go where you feel comfortable.",
            "docs": "/docs",
            "openapi": "/openapi.json",
            "health": "/health",
            "ready": "/ready",
            "api_v1": settings.API_V1_STR
        }

    return app


app = create_application()
