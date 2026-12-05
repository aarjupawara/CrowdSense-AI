"""
CrowdSense Backend - PostgreSQL Conversation Repository Adapter
Implements IConversationRepository with complete multi-turn state reconstruction.
"""

from uuid import NAMESPACE_DNS, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import utc_now
from backend.app.models.conversation import ConversationModel
from backend.app.models.conversation_message import ConversationMessageModel
from backend.app.repositories.interfaces import IConversationRepository
from src.personalization.conversation_manager import ConversationManager
from src.personalization.profile_schema import PersonalComfortProfile
from src.personalization.question_strategy import QuestionStrategy


def _to_uuid(val: str | UUID) -> UUID:
    """Safely converts string or UUID to a valid UUID."""
    if isinstance(val, UUID):
        return val
    try:
        return UUID(str(val))
    except (ValueError, AttributeError):
        return uuid5(NAMESPACE_DNS, str(val))


class PostgresConversationRepository(IConversationRepository):
    """PostgreSQL-backed adapter for conversational onboarding sessions."""

    def __init__(self, session: Session):
        self.session = session

    def get(self, conversation_id: str) -> ConversationManager | None:
        """Retrieves and reconstructs an active ConversationManager from PostgreSQL."""
        cid = _to_uuid(conversation_id)
        stmt = select(ConversationModel).where(ConversationModel.id == cid)
        conv_record = self.session.execute(stmt).scalar_one_or_none()
        if conv_record is None:
            return None

        # Instantiate fresh manager
        manager = ConversationManager(
            user_id=str(conv_record.user_id),
            conversation_id=str(conv_record.id),
        )

        # Restore saved state
        state = conv_record.conversation_state or {}
        manager.asked_question_ids = list(state.get("asked_question_ids", []))
        manager.is_finished = bool(state.get("is_finished", False))

        profile_data = state.get("profile_state")
        if profile_data:
            manager.profile = PersonalComfortProfile(**profile_data)

        # Retrieve and order saved dialogue messages
        msg_stmt = (
            select(ConversationMessageModel)
            .where(ConversationMessageModel.conversation_id == cid)
            .order_by(ConversationMessageModel.sequence_number.asc())
        )
        msg_records = self.session.execute(msg_stmt).scalars().all()
        manager.dialogue_history = [
            {
                "role": m.role,
                "text": m.message_content,
                "question_id": m.metadata_json.get("question_id"),
            }
            for m in msg_records
        ]

        # Re-resolve active question if conversation is ongoing
        if not manager.is_finished:
            next_q = QuestionStrategy.get_next_question(
                asked_ids=manager.asked_question_ids,
                discovered_fields=manager.profile.model_dump(),
            )
            manager.current_question = next_q
            if next_q is None:
                manager.is_finished = True
                manager.profile.is_complete = True
        else:
            manager.current_question = None

        return manager

    def save(self, manager: ConversationManager) -> None:
        """Persists or updates conversation state and dialogue messages."""
        cid = _to_uuid(manager.conversation_id)
        uid = _to_uuid(manager.user_id)

        stmt = select(ConversationModel).where(ConversationModel.id == cid)
        conv_record = self.session.execute(stmt).scalar_one_or_none()

        state_payload = {
            "asked_question_ids": manager.asked_question_ids,
            "is_finished": manager.is_finished,
            "profile_state": manager.profile.model_dump(),
        }

        current_q_id = manager.current_question.question_id if manager.current_question else None
        status_val = "completed" if manager.is_finished else "in_progress"
        completed_at_val = utc_now() if manager.is_finished else None

        if conv_record is None:
            conv_record = ConversationModel(
                id=cid,
                user_id=uid,
                status=status_val,
                current_question=current_q_id,
                conversation_state=state_payload,
                created_at=utc_now(),
                updated_at=utc_now(),
                completed_at=completed_at_val,
            )
            self.session.add(conv_record)
        else:
            conv_record.status = status_val
            conv_record.current_question = current_q_id
            conv_record.conversation_state = state_payload
            conv_record.updated_at = utc_now()
            if completed_at_val and not conv_record.completed_at:
                conv_record.completed_at = completed_at_val
            self.session.add(conv_record)

        self.session.flush()

        # Sync new dialogue messages
        existing_count_stmt = select(ConversationMessageModel).where(
            ConversationMessageModel.conversation_id == cid
        )
        existing_messages = self.session.execute(existing_count_stmt).scalars().all()
        existing_count = len(existing_messages)

        for idx in range(existing_count, len(manager.dialogue_history)):
            msg_item = manager.dialogue_history[idx]
            msg_model = ConversationMessageModel(
                id=uuid4(),
                conversation_id=cid,
                role=msg_item.get("role", "user"),
                message_content=msg_item.get("text", ""),
                metadata_json={"question_id": msg_item.get("question_id")},
                sequence_number=idx + 1,
                created_at=utc_now(),
            )
            self.session.add(msg_model)

        self.session.flush()

    def delete(self, conversation_id: str) -> bool:
        """Deletes a conversation and cascaded messages."""
        cid = _to_uuid(conversation_id)
        stmt = select(ConversationModel).where(ConversationModel.id == cid)
        record = self.session.execute(stmt).scalar_one_or_none()
        if record:
            self.session.delete(record)
            self.session.flush()
            return True
        return False
