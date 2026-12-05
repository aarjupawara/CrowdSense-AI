"""
CrowdSense API v1 - Personal Comfort Profile Endpoints
"""

from fastapi import APIRouter, Depends

from backend.app.core.security import (
    AuthenticatedUser,
    get_current_active_user,
    verify_user_ownership,
)
from backend.app.schemas.profile import ProfilePatchRequest, ProfileSummaryResponse
from backend.app.services.profile_service import ProfileService, get_profile_service
from src.personalization.profile_schema import PersonalComfortProfile

router = APIRouter()


@router.get("/{user_id}", response_model=PersonalComfortProfile, summary="Retrieve user comfort profile")
def get_user_profile(
    user_id: str,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ProfileService = Depends(get_profile_service),
) -> PersonalComfortProfile:
    """Retrieves validated PersonalComfortProfile for a given user identifier."""
    verify_user_ownership(user_id, current_user)
    return service.get_profile(user_id)


@router.put("/{user_id}", response_model=PersonalComfortProfile, summary="Save or replace user comfort profile")
def update_user_profile(
    user_id: str,
    profile: PersonalComfortProfile,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ProfileService = Depends(get_profile_service),
) -> PersonalComfortProfile:
    """Stores full updated profile."""
    verify_user_ownership(user_id, current_user)
    profile.user_id = user_id
    return service.save_profile(profile)


@router.patch("/{user_id}", response_model=PersonalComfortProfile, summary="Partially update user comfort tolerances")
def patch_user_profile(
    user_id: str,
    updates: ProfilePatchRequest,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ProfileService = Depends(get_profile_service),
) -> PersonalComfortProfile:
    """Updates selected preference dimensions and logs provenance as USER_MANUAL_EDIT."""
    verify_user_ownership(user_id, current_user)
    update_dict = updates.model_dump(exclude_unset=True)
    return service.patch_profile(user_id=user_id, updates=update_dict)


@router.get("/{user_id}/summary", response_model=ProfileSummaryResponse, summary="Get natural language comfort summary")
def get_user_profile_summary(
    user_id: str,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ProfileService = Depends(get_profile_service),
) -> ProfileSummaryResponse:
    """Returns executive comfort summary highlighting user's core tolerances."""
    verify_user_ownership(user_id, current_user)
    summary_data = service.get_summary(user_id)
    return ProfileSummaryResponse(**summary_data)

