"""
CrowdSense Backend Tests - Persistence Across Restart Verification
Verifies that database records survive application restart without data loss.
"""

from uuid import uuid4

from sqlalchemy.orm import Session

from backend.app.repositories.postgres.conversation_repository import PostgresConversationRepository
from backend.app.repositories.postgres.destination_repository import PostgresDestinationRepository
from backend.app.repositories.postgres.feedback_repository import PostgresFeedbackRepository
from backend.app.repositories.postgres.profile_repository import PostgresProfileRepository
from backend.app.repositories.postgres.user_repository import PostgresUserRepository
from src.personalization.conversation_manager import ConversationManager
from src.personalization.feedback_schema import UserVisitFeedback
from src.personalization.profile_schema import CrowdTolerance, PersonalComfortProfile


def test_conversation_persists_across_backend_restart(db_session: Session):
    """
    Simulates complete backend shutdown and reboot:
    1. Starts conversation and records multiple answers.
    2. Drops the in-memory ConversationManager instance.
    3. Reinstantiates a new repository instance pointing to the database.
    4. Confirms all turns, sequence numbers, and state are restored intact.
    5. Answers the next question seamlessly.
    """
    user_repo = PostgresUserRepository(db_session)
    email = f"restart_user_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Instance 1: Before "restart"
    repo_pre_restart = PostgresConversationRepository(db_session)
    manager_1 = ConversationManager(user_id=str(user.id))
    conv_id = manager_1.conversation_id

    # Advance turn 1
    prompt_1 = manager_1.get_current_prompt()
    q1_id = prompt_1["question_id"]
    manager_1.process_user_response("I prefer peaceful, quiet environments.")
    repo_pre_restart.save(manager_1)

    # Advance turn 2
    prompt_2 = manager_1.get_current_prompt()
    q2_id = prompt_2["question_id"]
    manager_1.process_user_response("I need a large buffer of personal space.")
    repo_pre_restart.save(manager_1)

    # --- SIMULATE BACKEND RESTART ---
    del manager_1
    del repo_pre_restart

    # Instance 2: Post "restart"
    repo_post_restart = PostgresConversationRepository(db_session)
    restored_manager = repo_post_restart.get(conv_id)

    assert restored_manager is not None
    assert restored_manager.conversation_id == conv_id
    assert restored_manager.user_id == str(user.id)
    assert len(restored_manager.dialogue_history) == 2
    assert restored_manager.dialogue_history[0]["question_id"] == q1_id
    assert restored_manager.dialogue_history[0]["text"] == "I prefer peaceful, quiet environments."
    assert restored_manager.dialogue_history[1]["question_id"] == q2_id
    assert restored_manager.dialogue_history[1]["text"] == "I need a large buffer of personal space."
    assert q1_id in restored_manager.asked_question_ids
    assert q2_id in restored_manager.asked_question_ids
    assert restored_manager.is_finished is False
    assert restored_manager.current_question is not None

    # Step 5: Continue conversation seamlessly after restart
    restored_manager.process_user_response("I prefer quiet places without loud noise.")
    repo_post_restart.save(restored_manager)
    assert len(restored_manager.dialogue_history) == 3


def test_profile_persists_across_backend_restart(db_session: Session):
    """Verifies that user profile survives complete service re-initialization."""
    user_repo = PostgresUserRepository(db_session)
    email = f"profile_restart_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Pre-restart: Save profile
    repo_pre = PostgresProfileRepository(db_session)
    profile = PersonalComfortProfile(
        user_id=str(user.id),
        overall_crowd_tolerance=CrowdTolerance.PEACEFUL_ONLY,
        summary_text="Quiet seeker test summary",
    )
    repo_pre.save(profile)

    # Simulate restart
    del repo_pre
    del profile

    # Post-restart: Reconnect and read
    repo_post = PostgresProfileRepository(db_session)
    loaded = repo_post.get(str(user.id))
    assert loaded is not None
    assert loaded.overall_crowd_tolerance == CrowdTolerance.PEACEFUL_ONLY
    assert loaded.summary_text == "Quiet seeker test summary"


def test_feedback_persists_across_backend_restart(db_session: Session):
    """Verifies that user feedback records survive service re-initialization."""
    user_repo = PostgresUserRepository(db_session)
    email = f"feedback_restart_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Pre-restart
    repo_pre = PostgresFeedbackRepository(db_session)
    fb = UserVisitFeedback(
        user_id=str(user.id),
        destination_name="Grafton Street",
        visit_timestamp="2026-11-05T12:00:00Z",
        reported_experience="just_right",
        perceived_crowd_level="moderate",
        free_text_comment="Great visit, footfall was manageable.",
    )


    repo_pre.save(fb)

    # Simulate restart
    del repo_pre
    del fb

    # Post-restart
    repo_post = PostgresFeedbackRepository(db_session)
    history = repo_post.get_by_user(str(user.id))
    assert len(history) == 1
    assert history[0].destination_name == "Grafton Street"
    assert history[0].free_text_comment == "Great visit, footfall was manageable."



def test_saved_destinations_persist_across_backend_restart(db_session: Session):
    """Verifies that bookmarked destinations survive service re-initialization."""
    user_repo = PostgresUserRepository(db_session)
    email = f"dest_restart_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Pre-restart
    repo_pre = PostgresDestinationRepository(db_session)
    repo_pre.save_destination(user.id, "Grafton Street")
    repo_pre.save_destination(user.id, "O'Connell Street")

    # Simulate restart
    del repo_pre

    # Post-restart
    repo_post = PostgresDestinationRepository(db_session)
    saved = repo_post.get_saved_by_user(user.id)
    assert len(saved) == 2
    refs = [s.destination_reference for s in saved]
    assert "Grafton Street" in refs
    assert "O'Connell Street" in refs
