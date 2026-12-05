"""
CrowdSense Backend - Development In-Memory Repository Adapters
WARNING: For development, testing, and pilot deployments only.
Data stored here is ephemeral and will reset upon server restart.
Phase 5 introduces persistent PostgreSQL / SQLAlchemy storage adapters.
"""


from backend.app.repositories.interfaces import (
    IConversationRepository,
    IFeedbackRepository,
    IProfileRepository,
)
from src.personalization.conversation_manager import ConversationManager
from src.personalization.feedback_schema import UserVisitFeedback
from src.personalization.profile_schema import PersonalComfortProfile


class InMemoryConversationRepository(IConversationRepository):
    """In-memory transient store for active onboarding conversations."""

    def __init__(self):
        self._conversations: dict[str, ConversationManager] = {}

    def get(self, conversation_id: str) -> ConversationManager | None:
        return self._conversations.get(conversation_id)

    def save(self, manager: ConversationManager) -> None:
        self._conversations[manager.conversation_id] = manager

    def delete(self, conversation_id: str) -> bool:
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            return True
        return False

    def clear(self) -> None:
        """Utility for test suites to reset repository state."""
        self._conversations.clear()


class InMemoryProfileRepository(IProfileRepository):
    """In-memory transient store for user comfort profiles."""

    def __init__(self):
        self._profiles: dict[str, PersonalComfortProfile] = {}

    def get(self, user_id: str) -> PersonalComfortProfile | None:
        return self._profiles.get(user_id)

    def save(self, profile: PersonalComfortProfile) -> None:
        self._profiles[profile.user_id] = profile

    def delete(self, user_id: str) -> bool:
        if user_id in self._profiles:
            del self._profiles[user_id]
            return True
        return False

    def clear(self) -> None:
        """Utility for test suites to reset repository state."""
        self._profiles.clear()


class InMemoryFeedbackRepository(IFeedbackRepository):
    """In-memory transient store for post-visit user feedback."""

    def __init__(self):
        self._feedbacks: list[UserVisitFeedback] = []

    def save(self, feedback: UserVisitFeedback) -> None:
        self._feedbacks.append(feedback)

    def get_by_user(self, user_id: str) -> list[UserVisitFeedback]:
        return [f for f in self._feedbacks if f.user_id == user_id]

    def get_by_destination(self, destination_name: str) -> list[UserVisitFeedback]:
        dest_clean = destination_name.strip().lower()
        return [f for f in self._feedbacks if f.destination_name.strip().lower() == dest_clean]

    def clear(self) -> None:
        """Utility for test suites to reset repository state."""
        self._feedbacks.clear()
