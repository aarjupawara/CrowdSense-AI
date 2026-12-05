"""
CrowdSense API v1 - Root Router Aggregator
Combines all v1 sub-routers under /api/v1.
"""

from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    auth,
    comfort,
    destinations,
    feedback,
    forecast,
    health,
    onboarding,
    profiles,
    vision,
)

api_router = APIRouter()

# Register sub-routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication & Accounts"])
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(forecast.router, prefix="/forecast", tags=["Footfall Forecasting"])
api_router.include_router(vision.router, prefix="/vision", tags=["Crowd Vision"])
api_router.include_router(onboarding.router, prefix="/onboarding", tags=["Conversational Onboarding"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["Comfort Profiles"])
api_router.include_router(comfort.router, prefix="/comfort", tags=["Personalized Comfort Assessment"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["Post-Visit Feedback"])
api_router.include_router(destinations.router, prefix="/destinations", tags=["Destinations"])
