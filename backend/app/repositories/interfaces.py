"""
CrowdSense Backend - Repository Abstract Interfaces
Defines storage abstractions for Conversations, Profiles, and Feedback.
In Phase 5, these interfaces will be backed by PostgreSQL / SQLAlchemy models.
"""

from abc import ABC, abstractmethod

from src.personalization.conversation_manager import ConversationManager
from src.personalization.feedback_schema import UserVisitFeedback
from src.personalization.profile_schema import PersonalComfortProfile


class IConversationRepository(ABC):
    """Abstract interface for onboarding conversation state persistence."""

    @abstractmethod
    def get(self, conversation_id: str) -> ConversationManager | None:
        """Retrieves active conversation manager by session ID."""

    @abstractmethod
    def save(self, manager: ConversationManager) -> None:
        """Persists updated conversation manager state."""

    @abstractmethod
    def delete(self, conversation_id: str) -> bool:
        """Removes a conversation session."""


class IProfileRepository(ABC):
    """Abstract interface for user comfort profile persistence."""

    @abstractmethod
    def get(self, user_id: str) -> PersonalComfortProfile | None:
        """Retrieves personal comfort profile by user identifier."""

    @abstractmethod
    def save(self, profile: PersonalComfortProfile) -> None:
        """Stores or replaces a personal comfort profile."""

    @abstractmethod
    def delete(self, user_id: str) -> bool:
        """Removes a user profile."""


class IFeedbackRepository(ABC):
    """Abstract interface for post-visit feedback submission persistence."""

    @abstractmethod
    def save(self, feedback: UserVisitFeedback) -> None:
        """Stores a new post-visit user feedback report."""

    @abstractmethod
    def get_by_user(self, user_id: str) -> list[UserVisitFeedback]:
        """Retrieves historical feedback reports submitted by a specific user."""

    @abstractmethod
    def get_by_destination(self, destination_name: str) -> list[UserVisitFeedback]:
        """Retrieves all historical feedback submitted for a specific destination."""
