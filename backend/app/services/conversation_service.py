"""
CrowdSense Backend - Conversational Onboarding Service
Coordinates multi-turn dialogue progression, natural language preference extraction,
and seamless handover to the profile repository upon onboarding completion.
"""

from typing import Any
from uuid import uuid4

from backend.app.core.exceptions import ConversationNotFoundException
from backend.app.repositories.interfaces import IConversationRepository, IProfileRepository
from backend.app.repositories.memory import (
    InMemoryConversationRepository,
    InMemoryProfileRepository,
)
from src.personalization.conversation_manager import ConversationManager

# Development-mode default repositories
_default_conversation_repo = InMemoryConversationRepository()
_default_profile_repo = InMemoryProfileRepository()


class ConversationService:
    """Manages conversational onboarding sessions."""

    def __init__(
        self,
        conversation_repo: IConversationRepository | None = None,
        profile_repo: IProfileRepository | None = None
    ):
        self.conv_repo = conversation_repo or _default_conversation_repo
        self.profile_repo = profile_repo or _default_profile_repo

    def start_conversation(
        self,
        user_id: str | None = None,
        language_preference: str = "en"
    ) -> dict[str, Any]:
        """Initiates a new onboarding session for a user."""
        effective_user_id = user_id or f"user_{uuid4().hex[:8]}"
        conv_id = str(uuid4())

        manager = ConversationManager(user_id=effective_user_id, conversation_id=conv_id)
        self.conv_repo.save(manager)

        prompt = manager.get_current_prompt()
        return {
            "conversation_id": conv_id,
            "user_id": effective_user_id,
            "assistant_message": prompt["message"],
            "suggested_options": prompt.get("suggested_options", []),
            "question_id": prompt.get("question_id"),
            "target_field": prompt.get("target_field"),
            "is_finished": manager.is_finished,
            "current_progress": f"{len(manager.asked_question_ids)} / 5",
            "unknown_fields": manager.profile.unknown_fields,
            "next_action": "respond_to_question" if not manager.is_finished else "review_profile"
        }

    def chat(self, conversation_id: str, user_text: str) -> dict[str, Any]:
        """Receives user input, extracts preferences, and returns next assistant question."""
        manager = self.conv_repo.get(conversation_id)
        if manager is None:
            raise ConversationNotFoundException(conversation_id)

        prompt = manager.process_user_response(user_text)
        self.conv_repo.save(manager)

        # If onboarding finished in this turn, automatically persist profile
        if manager.is_finished:
            self.profile_repo.save(manager.profile)

        return {
            "conversation_id": conversation_id,
            "assistant_message": prompt["message"],
            "suggested_options": prompt.get("suggested_options", []),
            "question_id": prompt.get("question_id"),
            "target_field": prompt.get("target_field"),
            "is_finished": manager.is_finished,
            "current_progress": f"{len(manager.asked_question_ids)} / 5",
            "current_profile_summary": manager.profile.summary_text,
            "unknown_fields": manager.profile.unknown_fields,
            "profile": manager.profile.model_dump() if manager.is_finished else None,
            "next_action": "review_profile" if manager.is_finished else "respond_to_question"
        }

    def get_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Retrieves active conversation state."""
        manager = self.conv_repo.get(conversation_id)
        if manager is None:
            raise ConversationNotFoundException(conversation_id)

        prompt = manager.get_current_prompt()
        return {
            "conversation_id": conversation_id,
            "user_id": manager.user_id,
            "assistant_message": prompt["message"],
            "suggested_options": prompt.get("suggested_options", []),
            "question_id": prompt.get("question_id"),
            "target_field": prompt.get("target_field"),
            "is_finished": manager.is_finished,
            "current_progress": f"{len(manager.asked_question_ids)} / 5",
            "unknown_fields": manager.profile.unknown_fields,
            "profile": manager.profile.model_dump()
        }

    def complete_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Explicitly finalizes conversation and saves compiled profile."""
        manager = self.conv_repo.get(conversation_id)
        if manager is None:
            raise ConversationNotFoundException(conversation_id)

        manager.is_finished = True
        manager.profile.is_complete = True
        manager._compile_summary()

        self.conv_repo.save(manager)
        self.profile_repo.save(manager.profile)

        return {
            "conversation_id": conversation_id,
            "is_finished": True,
            "message": "Onboarding finalized successfully.",
            "profile": manager.profile.model_dump()
        }


_conversation_service_instance: ConversationService | None = None


def get_conversation_service() -> ConversationService:
    """Singleton getter for ConversationService."""
    global _conversation_service_instance
    if _conversation_service_instance is None:
        _conversation_service_instance = ConversationService(
            conversation_repo=_default_conversation_repo,
            profile_repo=_default_profile_repo
        )
    return _conversation_service_instance
