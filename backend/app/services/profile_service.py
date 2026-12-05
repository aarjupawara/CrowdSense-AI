"""
CrowdSense Backend - Profile Management Service
Manages personal comfort profile persistence, updates, provenance tracking, and summaries.
"""

from typing import Any

from backend.app.core.exceptions import ProfileNotFoundException
from backend.app.repositories.interfaces import IProfileRepository
from backend.app.services.conversation_service import _default_profile_repo
from src.personalization.profile_schema import (
    PersonalComfortProfile,
    PreferenceSource,
)


class ProfileService:
    """Business service orchestrating user comfort profiles."""

    def __init__(self, profile_repo: IProfileRepository | None = None):
        self.profile_repo = profile_repo or _default_profile_repo

    def get_profile(self, user_id: str) -> PersonalComfortProfile:
        """Retrieves user profile or raises ProfileNotFoundException."""
        profile = self.profile_repo.get(user_id)
        if profile is None:
            raise ProfileNotFoundException(user_id)
        return profile

    def save_profile(self, profile: PersonalComfortProfile) -> PersonalComfortProfile:
        """Saves or replaces a comfort profile."""
        profile.mark_updated()
        self.profile_repo.save(profile)
        return profile

    def patch_profile(self, user_id: str, updates: dict[str, Any]) -> PersonalComfortProfile:
        """Applies partial updates to a profile and marks provenance as USER_MANUAL_EDIT."""
        profile = self.get_profile(user_id)

        for key, value in updates.items():
            if hasattr(profile, key) and value is not None:
                setattr(profile, key, value)
                profile.preference_sources[key] = PreferenceSource.USER_MANUAL_EDIT
                if key in profile.unknown_fields:
                    profile.unknown_fields.remove(key)

        profile.mark_updated()
        self.profile_repo.save(profile)
        return profile

    def get_summary(self, user_id: str) -> dict[str, Any]:
        """Returns executive natural language comfort summary."""
        profile = self.get_profile(user_id)
        return {
            "user_id": user_id,
            "summary_text": profile.summary_text or "No summary compiled yet.",
            "overall_crowd_tolerance": profile.overall_crowd_tolerance,
            "personal_space_preference": profile.personal_space_preference,
            "is_complete": profile.is_complete,
            "updated_at": profile.updated_at
        }


_profile_service_instance: ProfileService | None = None


def get_profile_service() -> ProfileService:
    """Singleton getter for ProfileService."""
    global _profile_service_instance
    if _profile_service_instance is None:
        _profile_service_instance = ProfileService(profile_repo=_default_profile_repo)
    return _profile_service_instance
