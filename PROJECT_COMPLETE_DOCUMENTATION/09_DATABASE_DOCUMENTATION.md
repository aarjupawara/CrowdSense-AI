# 09 — Database Documentation

## 1. Database Technology & Dual-Mode Architecture

CrowdSense uses **SQLAlchemy 2.0** + **Alembic** designed for seamless portability between:
1. **Local Development / Testing (SQLite):** Zero-configuration file database `sqlite:///<PROJECT_ROOT>/crowdsense_dev.db`, configured with `NullPool`, `connect_args={"check_same_thread": False}`, and `PRAGMA foreign_keys=ON` (`backend/app/database/session.py`).
2. **Production Target (PostgreSQL 16):** Requires an explicit `DATABASE_URL` (`postgresql+psycopg://...`) in `APP_ENV=production` (`config.py` strictly forbids SQLite or unset URLs in production), configured with `QueuePool` (`pool_size=5`, `max_overflow=10`, `pool_timeout=30`, `pool_pre_ping=True`).

Cross-dialect compatibility is handled in `backend/app/database/base.py`:
- `JSONBType = JSON().with_variant(postgresql.JSONB(), "postgresql")` — uses PostgreSQL native `JSONB` on Postgres and standard `JSON` on SQLite.
- `sa.Uuid(as_uuid=True)` — native `UUID` on Postgres, compatible storage on SQLite.

---

## 2. Database Schema & Tables (All 8 Domain Tables + `alembic_version`)

Defined identically in `backend/app/models/*.py` and `backend/alembic/versions/001_initial_schema.py`:

### 1. `users` (`UserModel` — `backend/app/models/user.py`)
| Column | Type | Constraints / Indexes | Notes |
|---|---|---|---|
| `id` | `UUID` | PK | Auto-generated `uuid4` |
| `email` | `String(255)` | Unique, Indexed, Not Null | Normalized lowercase |
| `username` | `String(100)` | Unique, Indexed, Nullable | Optional display name |
| `password_hash` | `String(255)` | Not Null | Argon2id hash |
| `is_active` | `Boolean` | Default `true`, Not Null | Account status |
| `is_verified` | `Boolean` | Default `false`, Not Null | Verification flag |
| `role` | `String(50)` | Default `'user'`, Not Null | Role string |
| `created_at` / `updated_at` | `DateTime(tz=True)` | Not Null | UTC timestamps |
| `last_login_at` | `DateTime(tz=True)` | Nullable | Updated on login |

### 2. `user_profiles` (`UserProfileModel` — `user_profile.py`)
- **Columns:** `id (UUID PK)`, `user_id (UUID FK -> users.id ON DELETE CASCADE, Unique, Indexed)`, `profile_version (String 50)`, `overall_crowd_tolerance`, `personal_space_preference`, `noise_tolerance`, `queue_tolerance`, `preferred_environment (Nullable)`, `preferred_visit_times (JSONBType)`, `activity_tolerances (JSONBType)`, `preference_sources (JSONBType)`, `unknown_fields (JSONBType)`, `is_complete (Boolean)`, `summary_text (Text Nullable)`, `created_at`, `updated_at`.
- **Note:** Currently lacks a column for `optional_max_crowd_threshold` even though `PersonalComfortProfile` in `profile_schema.py` includes it!

### 3. `conversations` (`ConversationModel` — `conversation.py`)
- **Columns:** `id (UUID PK)`, `user_id (UUID FK -> users.id CASCADE, Indexed)`, `status (String 50, default 'in_progress')`, `current_question (String 100 Nullable)`, `conversation_state (JSONBType)`, `created_at`, `updated_at`, `completed_at (Nullable)`.

### 4. `conversation_messages` (`ConversationMessageModel` — `conversation_message.py`)
- **Columns:** `id (UUID PK)`, `conversation_id (UUID FK -> conversations.id CASCADE, Indexed)`, `role (String 50)`, `message_content (Text)`, `metadata_json (JSONBType)`, `sequence_number (Integer)`, `created_at`.
- **Constraints:** `UniqueConstraint("conversation_id", "sequence_number", name="uq_conv_msg_seq")`, `Index("ix_conv_msg_order", "conversation_id", "sequence_number")`.

### 5. `visit_feedback` (`VisitFeedbackModel` — `feedback.py`)
- **Columns:** `id (UUID PK)`, `user_id (UUID FK -> users.id CASCADE, Indexed)`, `destination_name (String 255, Indexed)`, `reported_experience (String 50)`, `perceived_crowd_level (String 50 Nullable)`, `comments (Text Nullable)`, `related_assessment_id (UUID Nullable)`, `created_at`.

### 6. `saved_destinations` (`SavedDestinationModel` — `saved_destination.py`)
- **Columns:** `id (UUID PK)`, `user_id (UUID FK -> users.id CASCADE, Indexed)`, `destination_reference (String 255, Indexed)`, `created_at`.
- **Constraints:** `UniqueConstraint("user_id", "destination_reference", name="uq_user_saved_dest")`.

### 7. `comfort_assessments` (`ComfortAssessmentModel` — `comfort_assessment.py`)
- **Columns:** `id (UUID PK)`, `user_id (UUID FK -> users.id CASCADE, Indexed)`, `destination_reference (String 255, Indexed)`, `activity_type (String 100 Nullable)`, `planned_time (DateTime(tz=True) Nullable)`, `assessment_status (String 50)`, `preference_match_score (Float)`, `reasons (JSONBType)`, `factors_considered (JSONBType)`, `unavailable_factors (JSONBType)`, `evidence_metadata (JSONBType)`, `model_versions (JSONBType)`, `created_at`.

### 8. `refresh_tokens` (`RefreshTokenModel` — `refresh_token.py`)
- **Columns:** `id (UUID PK)`, `user_id (UUID FK -> users.id CASCADE, Indexed)`, `token_identifier (String 255, Unique, Indexed — JTI)`, `token_hash (String 255 — SHA-256)`, `expires_at`, `revoked_at (Nullable)`, `created_at`, `replaced_by_token_id (UUID Nullable)`.

---

## 3. Migrations & Startup Strategy

- **`backend/alembic/env.py`:** Imports `backend.app.models` so `Base.metadata` discovers all 8 tables; checks whether `alembic.ini`'s `sqlalchemy.url` was explicitly overridden via CLI (`Config.set_main_option`), otherwise reads `Settings.DATABASE_URL`. Sets `render_as_batch=("sqlite" in url)`.
- **Auto-migration (`backend/app/main.py:init_database_schema`):** On SQLite startup, runs `command.upgrade(cfg, "head")` (falling back to `Base.metadata.create_all`). On PostgreSQL, Alembic CLI (`alembic upgrade head`) is used explicitly.
- **Session lifecycle (`backend/app/database/dependencies.py:get_db_session`):** Yields a request-scoped SQLAlchemy `Session` (`expire_on_commit=False, autoflush=False`), automatically commits on success, rolls back on exception, and closes.

---

## 4. Repository & CRUD Implementation Audit

| Repository Class | Storage Backed By | Used by Live FastAPI Endpoint? |
|---|---|---|
| `PostgresUserRepository` | `users` table | **Yes** (`auth.py`, `comfort.py`) |
| `PostgresRefreshTokenRepository` | `refresh_tokens` table | **Yes** (`auth.py`) |
| `PostgresDestinationRepository` | `saved_destinations` table | **Yes** (`destinations.py` `/saved` routes) |
| `PostgresAssessmentRepository` | `comfort_assessments` table | **Yes** (`comfort.py` `/assess` & `/history`) |
| `PostgresProfileRepository` | `user_profiles` table | **NO** — `profiles.py` & `comfort_service.py` still use `InMemoryProfileRepository`! *(Also has `QueueTolerance.MODERATE_WAIT` enum typo bug in `except ValueError`.)* |
| `PostgresConversationRepository` | `conversations` + `conversation_messages` | **NO** — `onboarding.py` still uses `InMemoryConversationRepository`! |
| `PostgresFeedbackRepository` | `visit_feedback` table | **NO** — `feedback.py` still uses `InMemoryFeedbackRepository`! |
