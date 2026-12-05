# CrowdSense — Phase 5 Database Architecture Report

**Document Date:** November 5, 2026  
**System:** CrowdSense — Your Personal Crowd Comfort Assistant  
**Architecture Layer:** PostgreSQL 16, SQLAlchemy 2.0 Typed ORM, Alembic  
**Auditor:** Technical Architect & Backend Lead  

---

## 1. Executive Summary

Phase 5 replaces transient in-memory dictionaries with a robust, persistent relational persistence architecture. The database layer is implemented using SQLAlchemy 2.0 modern typed declarative mappings (`DeclarativeBase`, `Mapped`, `mapped_column`, `relationship`, `select`), cross-dialect type abstractions (`JSONBType`, `UUID`), connection pooling via `QueuePool`, and transaction management with automated commit and rollback lifecycles.

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    users ||--o| user_profiles : "has"
    users ||--o{ conversations : "owns"
    users ||--o{ visit_feedback : "submits"
    users ||--o{ saved_destinations : "bookmarks"
    users ||--o{ comfort_assessments : "receives"
    users ||--o{ refresh_tokens : "holds"
    conversations ||--o{ conversation_messages : "contains"

    users {
        uuid id PK
        string email UK
        string username UK
        string password_hash
        boolean is_active
        boolean is_verified
        string role
        timestamptz created_at
        timestamptz updated_at
        timestamptz last_login_at
    }

    user_profiles {
        uuid id PK
        uuid user_id FK,UK
        string profile_version
        string overall_crowd_tolerance
        string personal_space_preference
        string noise_tolerance
        string queue_tolerance
        string preferred_environment
        jsonb preferred_visit_times
        jsonb activity_tolerances
        jsonb preference_sources
        jsonb unknown_fields
        boolean is_complete
        text summary_text
        timestamptz created_at
        timestamptz updated_at
    }

    conversations {
        uuid id PK
        uuid user_id FK
        string status
        string current_question
        jsonb conversation_state
        timestamptz created_at
        timestamptz updated_at
        timestamptz completed_at
    }

    conversation_messages {
        uuid id PK
        uuid conversation_id FK
        string role
        text message_content
        jsonb metadata_json
        int sequence_number
        timestamptz created_at
    }

    visit_feedback {
        uuid id PK
        uuid user_id FK
        string destination_name
        string reported_experience
        string perceived_crowd_level
        text comments
        uuid related_assessment_id
        timestamptz created_at
    }

    saved_destinations {
        uuid id PK
        uuid user_id FK
        string destination_reference
        timestamptz created_at
    }

    comfort_assessments {
        uuid id PK
        uuid user_id FK
        string destination_reference
        string activity_type
        timestamptz planned_time
        string assessment_status
        float preference_match_score
        jsonb reasons
        jsonb factors_considered
        jsonb unavailable_factors
        jsonb evidence_metadata
        jsonb model_versions
        timestamptz created_at
    }

    refresh_tokens {
        uuid id PK
        uuid user_id FK
        string token_identifier UK
        string token_hash
        timestamptz expires_at
        timestamptz revoked_at
        timestamptz created_at
        uuid replaced_by_token_id
    }
```

---

## 3. Database Schema Specifications

### A. Table: `users`
- **Purpose:** Primary identity table for authenticated users.
- **Columns:**
  - `id` (`UUID`): Primary key (v4 UUID).
  - `email` (`VARCHAR(255)`): Unique, indexed, normalized lowercase email.
  - `username` (`VARCHAR(100)`): Optional unique display handle.
  - `password_hash` (`VARCHAR(255)`): Argon2id salted hash string.
  - `is_active` (`BOOLEAN`): Account active flag (default `true`).
  - `is_verified` (`BOOLEAN`): Email verification status (default `false`).
  - `role` (`VARCHAR(50)`): Role-based access level (`user`, `admin`).
  - `created_at` (`TIMESTAMPTZ`): UTC timestamp of account creation.
  - `updated_at` (`TIMESTAMPTZ`): UTC timestamp of last account update.
  - `last_login_at` (`TIMESTAMPTZ`, Nullable): UTC timestamp of last authentication.
- **Indexes:** `ix_users_email` (UNIQUE), `ix_users_username` (UNIQUE).

### B. Table: `user_profiles`
- **Purpose:** Persistent storage for `PersonalComfortProfile`, maintaining full round-trip enum fidelity and provenance tracking.
- **Columns:**
  - `id` (`UUID`): Primary key.
  - `user_id` (`UUID`): Foreign key to `users.id` with `ON DELETE CASCADE`. Unique constraint enforces strict 1:1 relationship.
  - `profile_version` (`VARCHAR(50)`): Schema version (`1.0.0`).
  - `overall_crowd_tolerance` (`VARCHAR(50)`): `peaceful_only`, `moderate_tolerance`, or `high_tolerance`.
  - `personal_space_preference` (`VARCHAR(50)`): `needs_large_buffer`, `comfortable_normal`, or `tolerates_close`.
  - `noise_tolerance` (`VARCHAR(50)`): `prefers_quiet`, `moderate_noise`, or `thrives_in_energy`.
  - `queue_tolerance` (`VARCHAR(50)`): `avoids_queues`, `moderate_wait`, or `queue_indifferent`.
  - `preferred_environment` (`VARCHAR(50)`, Nullable): `indoor`, `outdoor`, `covered_open_air`, `no_preference`.
  - `preferred_visit_times` (`JSONB`): Array of strings (`early_morning`, `midday_calm`, `evening_buzz`, etc.).
  - `activity_tolerances` (`JSONB`): Key-value dictionary mapping activity types to specific tolerances.
  - `preference_sources` (`JSONB`): Provenance tracker mapping preference keys to `explicit_answer`, `inferred_from_context`, or `user_manual_edit`.
  - `unknown_fields` (`JSONB`): Array tracking skipped/undiscovered comfort dimensions.
  - `is_complete` (`BOOLEAN`): Completion status flag.
  - `summary_text` (`TEXT`): Natural language compiled comfort summary.
  - `created_at` / `updated_at` (`TIMESTAMPTZ`): UTC timestamps.
- **Constraints:** `uq_user_profiles_user_id` (UNIQUE).

### C. Table: `conversations`
- **Purpose:** Onboarding dialogue session tracker allowing multi-turn continuation.
- **Columns:**
  - `id` (`UUID`): Primary key (session UUID).
  - `user_id` (`UUID`): Foreign key to `users.id` with `ON DELETE CASCADE`.
  - `status` (`VARCHAR(50)`): `in_progress`, `completed`, `abandoned`.
  - `current_question` (`VARCHAR(100)`, Nullable): Active question strategy identifier (`Q1_GENERAL_TOLERANCE`, etc.).
  - `conversation_state` (`JSONB`): Serialized dialogue state including `asked_question_ids`, `is_finished`, and intermediate `profile_state`.
  - `created_at` / `updated_at` / `completed_at` (`TIMESTAMPTZ`): UTC timestamps.

### D. Table: `conversation_messages`
- **Purpose:** Ordered dialogue turn history.
- **Columns:**
  - `id` (`UUID`): Primary key.
  - `conversation_id` (`UUID`): Foreign key to `conversations.id` with `ON DELETE CASCADE`.
  - `role` (`VARCHAR(50)`): `user` or `assistant`.
  - `message_content` (`TEXT`): Message body.
  - `metadata_json` (`JSONB`): Turn metadata (`question_id`, options presented).
  - `sequence_number` (`INTEGER`): Monotonically increasing turn sequence index (1, 2, ...).
  - `created_at` (`TIMESTAMPTZ`): Turn creation timestamp.
- **Constraints & Indexes:** 
  - `uq_conv_msg_seq` (UNIQUE on `conversation_id, sequence_number`).
  - Index `ix_conv_msg_order` on `(conversation_id, sequence_number)` for zero-overhead ordered retrieval.

### E. Table: `visit_feedback`
- **Purpose:** Post-visit subjective perception records.
- **Columns:**
  - `id` (`UUID`): Primary key.
  - `user_id` (`UUID`): Foreign key to `users.id` with `ON DELETE CASCADE`.
  - `destination_name` (`VARCHAR(255)`): Correlated destination or corridor.
  - `reported_experience` (`VARCHAR(50)`): `much_quieter`, `just_right`, `more_crowded`, `extremely_crowded`.
  - `perceived_crowd_level` (`VARCHAR(50)`, Nullable): `low`, `moderate`, `high`, `extreme`.
  - `comments` (`TEXT`, Nullable): Free-text subjective comments.
  - `related_assessment_id` (`UUID`, Nullable): UUID of corresponding comfort assessment.
  - `created_at` (`TIMESTAMPTZ`): Submission timestamp.
- **Indexes:** `ix_visit_feedback_destination_name`, `ix_visit_feedback_user_id`.

### F. Table: `saved_destinations`
- **Purpose:** User destination bookmarks.
- **Columns:**
  - `id` (`UUID`): Primary key.
  - `user_id` (`UUID`): Foreign key to `users.id` with `ON DELETE CASCADE`.
  - `destination_reference` (`VARCHAR(255)`): Bookmarked corridor or destination.
  - `created_at` (`TIMESTAMPTZ`): Bookmark timestamp.
- **Constraints:** `uq_user_saved_dest` (UNIQUE on `user_id, destination_reference`).

### G. Table: `comfort_assessments`
- **Purpose:** Permanent historical comfort evaluation log preserving explainability evidence.
- **Columns:**
  - `id` (`UUID`): Primary key.
  - `user_id` (`UUID`): Foreign key to `users.id` with `ON DELETE CASCADE`.
  - `destination_reference` (`VARCHAR(255)`): Destination evaluated.
  - `activity_type` (`VARCHAR(100)`, Nullable): User activity context (`dining`, `shopping`, etc.).
  - `planned_time` (`TIMESTAMPTZ`, Nullable): Target visiting time.
  - `assessment_status` (`VARCHAR(50)`): `likely_comfortable`, `moderately_crowded`, `may_exceed_preference`, `insufficient_data`.
  - `preference_match_score` (`FLOAT`): Deterministic score (0.0 to 100.0).
  - `reasons` (`JSONB`): Generated explanation strings.
  - `factors_considered` (`JSONB`): Evidence inputs evaluated.
  - `unavailable_factors` (`JSONB`): Missing inputs flagged.
  - `evidence_metadata` (`JSONB`): Footfall predictions and vision estimates used during scoring.
  - `model_versions` (`JSONB`): Model checkpoints evaluated.
  - `created_at` (`TIMESTAMPTZ`): Assessment timestamp.

### H. Table: `refresh_tokens`
- **Purpose:** Secure refresh token rotation and reuse detection.
- **Columns:**
  - `id` (`UUID`): Primary key.
  - `user_id` (`UUID`): Foreign key to `users.id` with `ON DELETE CASCADE`.
  - `token_identifier` (`VARCHAR(255)`): Unique JWT JTI.
  - `token_hash` (`VARCHAR(255)`): SHA-256 hash of raw refresh token.
  - `expires_at` (`TIMESTAMPTZ`): Expiry timestamp (default 7 days).
  - `revoked_at` (`TIMESTAMPTZ`, Nullable): Revocation timestamp.
  - `created_at` (`TIMESTAMPTZ`): Issuance timestamp.
  - `replaced_by_token_id` (`UUID`, Nullable): ID of successor token created during rotation.
- **Indexes:** `ix_refresh_tokens_token_identifier` (UNIQUE), `ix_refresh_tokens_user_id`.

---

## 4. Cross-Dialect Abstraction & Driver Support

To enable fast, isolated automated tests while preserving strict PostgreSQL semantics in production:
1. **JSONB Type Decoration:**
   ```python
   JSONBType = JSON().with_variant(postgresql.JSONB(), "postgresql")
   ```
   Compiles to native `JSONB` on PostgreSQL, and standard `JSON` on SQLite test engines.
2. **UUID Native Type:**
   SQLAlchemy's `Uuid(as_uuid=True)` maps to native binary/UUID in PostgreSQL (`UUID`) and binary/char strings on SQLite.
3. **Database Drivers:**
   - Production PostgreSQL: `psycopg` (v3) via `postgresql+psycopg://`.
   - Test Runner: `sqlite:///:memory:` with SQLite foreign key enforcement (`PRAGMA foreign_keys=ON`).

---

## 5. Connection Pooling & Transaction Management

- **Connection Pool:** `QueuePool` with `pool_size = 5`, `max_overflow = 10`, `pool_timeout = 30s`, `pool_pre_ping = True`.
- **FastAPI Request Lifespan:** Handled by `get_db_session` dependency generator:
  - Yields an active `Session`.
  - Automatically executes `session.commit()` upon successful request completion.
  - Automatically triggers `session.rollback()` if an unhandled exception or HTTP error is raised.
  - Always executes `session.close()` in the `finally` block to release connection back to pool.
