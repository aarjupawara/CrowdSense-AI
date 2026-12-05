"""
CrowdSense Backend Tests - PostgreSQL Repository Implementations
Validates CRUD operations, relationship integrity, and serialization round-trips.
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from backend.app.core.security import hash_password
from backend.app.repositories.postgres.assessment_repository import PostgresAssessmentRepository
from backend.app.repositories.postgres.conversation_repository import PostgresConversationRepository
from backend.app.repositories.postgres.destination_repository import PostgresDestinationRepository
from backend.app.repositories.postgres.profile_repository import PostgresProfileRepository
from backend.app.repositories.postgres.token_repository import PostgresRefreshTokenRepository
from backend.app.repositories.postgres.user_repository import PostgresUserRepository
from src.personalization.conversation_manager import ConversationManager
from src.personalization.profile_schema import (
    CrowdTolerance,
    NoiseTolerance,
    PersonalComfortProfile,
    PersonalSpacePreference,
    PreferenceSource,
    QueueTolerance,
)


def test_user_repository_crud(db_session: Session):
    """Tests user creation, retrieval by email, update, and deletion."""
    repo = PostgresUserRepository(db_session)
    email = f"user_{uuid4().hex[:6]}@example.com"
    pwd_hash = hash_password("ValidPassword123!")

    # 1. Create
    user = repo.create(email=email, password_hash=pwd_hash, username="test_user")
    assert user.id is not None
    assert user.email == email
    assert user.is_active is True

    # 2. Get by email
    found = repo.get_by_email(email)
    assert found is not None
    assert found.id == user.id

    # 3. Update
    user.role = "admin"
    updated = repo.update(user)
    assert updated.role == "admin"

    # 4. Delete
    deleted = repo.delete(user.id)
    assert deleted is True
    assert repo.get_by_id(user.id) is None


def test_profile_repository_roundtrip(db_session: Session):
    """Tests full round-trip serialization and deserialization of PersonalComfortProfile."""
    user_repo = PostgresUserRepository(db_session)
    profile_repo = PostgresProfileRepository(db_session)

    # Create parent user
    email = f"profile_user_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Create PersonalComfortProfile
    profile = PersonalComfortProfile(
        user_id=str(user.id),
        profile_version="1.0.0",
        overall_crowd_tolerance=CrowdTolerance.PEACEFUL_ONLY,
        personal_space_preference=PersonalSpacePreference.NEEDS_LARGE_BUFFER,
        noise_tolerance=NoiseTolerance.PREFERS_QUIET,
        queue_tolerance=QueueTolerance.AVOIDS_QUEUES,
        preference_sources={"overall_crowd_tolerance": PreferenceSource.EXPLICIT_ANSWER},
        unknown_fields=["preferred_visit_times"],
        is_complete=False,
        summary_text="Prefers quiet and large space buffer.",
    )

    # Save
    profile_repo.save(profile)

    # Retrieve
    loaded = profile_repo.get(str(user.id))
    assert loaded is not None
    assert loaded.user_id == str(user.id)
    assert loaded.overall_crowd_tolerance == CrowdTolerance.PEACEFUL_ONLY
    assert loaded.personal_space_preference == PersonalSpacePreference.NEEDS_LARGE_BUFFER
    assert loaded.preference_sources["overall_crowd_tolerance"] == PreferenceSource.EXPLICIT_ANSWER
    assert "preferred_visit_times" in loaded.unknown_fields
    assert loaded.summary_text == "Prefers quiet and large space buffer."

    # Update profile
    loaded.overall_crowd_tolerance = CrowdTolerance.MODERATE_TOLERANCE
    loaded.preference_sources["overall_crowd_tolerance"] = PreferenceSource.USER_MANUAL_EDIT
    profile_repo.save(loaded)

    re_loaded = profile_repo.get(str(user.id))
    assert re_loaded.overall_crowd_tolerance == CrowdTolerance.MODERATE_TOLERANCE
    assert re_loaded.preference_sources["overall_crowd_tolerance"] == PreferenceSource.USER_MANUAL_EDIT


def test_conversation_repository_multi_turn(db_session: Session):
    """Tests conversation state advancement, message ordering, and reconstruction."""
    user_repo = PostgresUserRepository(db_session)
    conv_repo = PostgresConversationRepository(db_session)

    email = f"conv_user_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Initialize manager
    manager = ConversationManager(user_id=str(user.id))
    assert manager.is_finished is False
    assert manager.current_question is not None

    # Step 1: Save initial state
    conv_repo.save(manager)

    # Step 2: Answer question 1
    manager.process_user_response("I prefer quiet and peaceful environments.")
    conv_repo.save(manager)

    # Step 3: Answer question 2
    manager.process_user_response("I need a large buffer of personal space.")
    conv_repo.save(manager)

    # Reconstruct from DB
    restored = conv_repo.get(manager.conversation_id)
    assert restored is not None
    assert restored.conversation_id == manager.conversation_id
    assert len(restored.dialogue_history) == 2
    assert restored.dialogue_history[0]["text"] == "I prefer quiet and peaceful environments."
    assert restored.dialogue_history[1]["text"] == "I need a large buffer of personal space."
    assert len(restored.asked_question_ids) == 2
    assert restored.current_question is not None
    assert restored.is_finished is False


def test_destination_repository_bookmarks(db_session: Session):
    """Tests saving and retrieving bookmarked destinations."""
    user_repo = PostgresUserRepository(db_session)
    dest_repo = PostgresDestinationRepository(db_session)

    email = f"dest_user_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Bookmark destination
    dest_repo.save_destination(user.id, "Grafton Street")
    dest_repo.save_destination(user.id, "Henry Street")

    # Duplicate bookmark should be idempotent
    dest_repo.save_destination(user.id, "Grafton Street")

    saved = dest_repo.get_saved_by_user(user.id)
    assert len(saved) == 2
    refs = [s.destination_reference for s in saved]
    assert "Grafton Street" in refs
    assert "Henry Street" in refs

    # Remove bookmark
    dest_repo.remove_saved(user.id, "Grafton Street")
    updated_saved = dest_repo.get_saved_by_user(user.id)
    assert len(updated_saved) == 1
    assert updated_saved[0].destination_reference == "Henry Street"


def test_assessment_repository_persistence(db_session: Session):
    """Tests storing and retrieving historical comfort assessments."""
    user_repo = PostgresUserRepository(db_session)
    assess_repo = PostgresAssessmentRepository(db_session)

    email = f"assess_user_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    # Record assessment
    record = assess_repo.save_assessment(
        user_id=user.id,
        destination_reference="Grafton Street",
        assessment_status="likely_comfortable",
        preference_match_score=85.0,
        activity_type="shopping",
        reasons=["Pedestrian density is within personal comfort tolerance."],
        factors_considered=["hourly_footfall_volume", "activity_type"],
        evidence_metadata={"forecasted_pedestrians": 420.0},
        model_versions={"footfall": "1.1.0-xgb"},
    )
    assert record.id is not None

    # Retrieve history
    history = assess_repo.get_by_user(user.id)
    assert len(history) == 1
    assert history[0].destination_reference == "Grafton Street"
    assert history[0].preference_match_score == 85.0
    assert history[0].assessment_status == "likely_comfortable"


def test_token_repository_rotation_and_revocation(db_session: Session):
    """Tests refresh token creation, retrieval, and revocation."""
    user_repo = PostgresUserRepository(db_session)
    token_repo = PostgresRefreshTokenRepository(db_session)

    email = f"token_user_{uuid4().hex[:6]}@example.com"
    user = user_repo.create(email=email, password_hash="dummy_hash")

    jti = str(uuid4())
    token_hash = "mock_sha256_hash_value"
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    # Create
    record = token_repo.create_token(
        user_id=user.id,
        token_identifier=jti,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    assert record.token_identifier == jti
    assert record.revoked_at is None

    # Get by JTI
    found = token_repo.get_by_identifier(jti)
    assert found is not None
    assert found.id == record.id

    # Revoke
    revoked = token_repo.revoke_token(jti)
    assert revoked is True
    re_found = token_repo.get_by_identifier(jti)
    assert re_found.revoked_at is not None
