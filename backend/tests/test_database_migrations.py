"""
CrowdSense Backend Tests - Database Schema, Constraints & Alembic Migrations
"""

import subprocess
import sys
from pathlib import Path

from sqlalchemy import inspect

from backend.app.models import (
    ComfortAssessmentModel,
    ConversationModel,
    RefreshTokenModel,
    SavedDestinationModel,
    UserProfileModel,
    VisitFeedbackModel,
)


def test_all_eight_tables_exist(test_engine):
    """Verifies that all 8 Phase 5 domain entities are created in the database schema."""
    inspector = inspect(test_engine)
    table_names = inspector.get_table_names()

    expected_tables = {
        "users",
        "user_profiles",
        "conversations",
        "conversation_messages",
        "visit_feedback",
        "saved_destinations",
        "comfort_assessments",
        "refresh_tokens",
    }
    for expected in expected_tables:
        assert expected in table_names, f"Expected table '{expected}' not found in database."


def test_unique_constraints_and_indexes(test_engine):
    """Verifies critical unique indexes and constraints on users, conversations, and bookmarks."""
    inspector = inspect(test_engine)

    # 1. users: unique email
    user_unique_indexes = [ix["column_names"] for ix in inspector.get_indexes("users") if ix.get("unique")]
    user_uniques = [u["column_names"] for u in inspector.get_unique_constraints("users")]
    all_user_uniques = user_unique_indexes + user_uniques
    assert any("email" in cols for cols in all_user_uniques), "Unique constraint on users.email missing."

    # 2. conversation_messages: unique sequence_number per conversation
    conv_msg_uniques = [u["column_names"] for u in inspector.get_unique_constraints("conversation_messages")]
    conv_msg_indexes = [ix["column_names"] for ix in inspector.get_indexes("conversation_messages") if ix.get("unique")]
    all_conv_msg_uniques = conv_msg_uniques + conv_msg_indexes
    assert any(
        "conversation_id" in cols and "sequence_number" in cols for cols in all_conv_msg_uniques
    ), "Unique constraint on (conversation_id, sequence_number) missing."

    # 3. saved_destinations: unique destination per user
    saved_dest_uniques = [u["column_names"] for u in inspector.get_unique_constraints("saved_destinations")]
    saved_dest_indexes = [ix["column_names"] for ix in inspector.get_indexes("saved_destinations") if ix.get("unique")]
    all_saved_uniques = saved_dest_uniques + saved_dest_indexes
    assert any(
        "user_id" in cols and "destination_reference" in cols for cols in all_saved_uniques
    ), "Unique constraint on (user_id, destination_reference) missing."


def test_foreign_key_cascade_definitions():
    """Verifies that user-owned models declare ON DELETE CASCADE."""
    for model in [
        UserProfileModel,
        ConversationModel,
        VisitFeedbackModel,
        SavedDestinationModel,
        ComfortAssessmentModel,
        RefreshTokenModel,
    ]:
        fks = list(model.__table__.foreign_keys)
        assert len(fks) >= 1, f"Model {model.__name__} has no foreign keys."
        user_fk = next(fk for fk in fks if fk.column.table.name == "users")
        assert user_fk.ondelete == "CASCADE", f"Foreign key in {model.__name__} must be ON DELETE CASCADE."


def test_alembic_offline_sql_generation():
    """Verifies that Alembic generates clean, valid PostgreSQL DDL without errors."""
    project_root = Path(__file__).resolve().parent.parent.parent
    alembic_ini = project_root / "backend" / "alembic.ini"

    cmd = [
        sys.executable,
        "-m",
        "alembic",
        "-c",
        str(alembic_ini),
        "upgrade",
        "001_initial_schema",
        "--sql",
    ]
    result = subprocess.run(cmd, check=False, cwd=str(project_root), capture_output=True, text=True)

    assert result.returncode == 0, f"Alembic upgrade SQL failed: {result.stderr}"
    assert "CREATE TABLE users" in result.stdout
    assert "CREATE TABLE user_profiles" in result.stdout
    assert "CREATE TABLE conversation_messages" in result.stdout
