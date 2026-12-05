# CrowdSense — Phase 5 Database Migration Report

**Document Date:** November 5, 2026  
**Migration Engine:** Alembic 1.20.1 & SQLAlchemy 2.1.6  
**Target RDBMS:** PostgreSQL 16 (psycopg 3)  
**Status:** **AUTHORITATIVE SCHEMA CONFIGURED & VERIFIED**

---

## 1. Migration Framework Overview

Alembic has been established as the authoritative schema migration and version control mechanism for the CrowdSense backend. The configuration dynamically reads runtime settings from `backend.app.core.config.get_settings()` while registering all 8 SQLAlchemy 2.0 ORM domain entities via `Base.metadata`.

```
backend/
├── alembic.ini                  # Alembic runner configuration
└── alembic/
    ├── env.py                   # Dynamic database URL resolution and metadata binding
    ├── script.py.mako           # Migration template file
    └── versions/
        └── 001_initial_schema.py # Initial versioned schema migration
```

---

## 2. Versioned Migration Inventory

### Revision: `001_initial_schema`
- **Revision ID:** `001_initial_schema`
- **Revises:** `None` (Initial Baseline)
- **Tables Provisioned:**
  1. `users` (Primary user accounts with UUID PK, unique email, role, timestamps)
  2. `user_profiles` (1:1 personal comfort profiles with JSONB enums & unknown dimensions)
  3. `conversations` (Onboarding sessions with JSONB state tracking)
  4. `conversation_messages` (Turn-by-turn dialogue history with sequence order index)
  5. `visit_feedback` (User perception records with unique indexes)
  6. `saved_destinations` (Unique bookmarked destinations per user)
  7. `comfort_assessments` (Historical transparent assessment evaluations and evidence)
  8. `refresh_tokens` (SHA-256 hashed refresh tokens with JTI and revocation timestamps)

---

## 3. Migration Verification & SQL Generation

Both forward upgrades and rollbacks were validated using offline DDL simulation:

### Forward Migration: `alembic upgrade 001_initial_schema --sql`
```sql
BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade -> 001_initial_schema
CREATE TABLE users (
    id UUID NOT NULL, 
    email VARCHAR(255) NOT NULL, 
    username VARCHAR(100), 
    password_hash VARCHAR(255) NOT NULL, 
    is_active BOOLEAN DEFAULT true NOT NULL, 
    is_verified BOOLEAN DEFAULT false NOT NULL, 
    role VARCHAR(50) DEFAULT 'user' NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    last_login_at TIMESTAMP WITH TIME ZONE, 
    PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_users_email ON users (email);
CREATE UNIQUE INDEX ix_users_username ON users (username);

CREATE TABLE user_profiles (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    profile_version VARCHAR(50) DEFAULT '1.0.0' NOT NULL, 
    overall_crowd_tolerance VARCHAR(50) NOT NULL, 
    personal_space_preference VARCHAR(50) NOT NULL, 
    noise_tolerance VARCHAR(50) NOT NULL, 
    queue_tolerance VARCHAR(50) NOT NULL, 
    preferred_environment VARCHAR(50), 
    preferred_visit_times JSONB NOT NULL, 
    activity_tolerances JSONB NOT NULL, 
    preference_sources JSONB NOT NULL, 
    unknown_fields JSONB NOT NULL, 
    is_complete BOOLEAN DEFAULT false NOT NULL, 
    summary_text TEXT, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
    CONSTRAINT uq_user_profiles_user_id UNIQUE (user_id)
);
CREATE UNIQUE INDEX ix_user_profiles_user_id ON user_profiles (user_id);

CREATE TABLE conversations (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    status VARCHAR(50) DEFAULT 'in_progress' NOT NULL, 
    current_question VARCHAR(100), 
    conversation_state JSONB NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    completed_at TIMESTAMP WITH TIME ZONE, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_conversations_user_id ON conversations (user_id);

CREATE TABLE conversation_messages (
    id UUID NOT NULL, 
    conversation_id UUID NOT NULL, 
    role VARCHAR(50) NOT NULL, 
    message_content TEXT NOT NULL, 
    metadata_json JSONB NOT NULL, 
    sequence_number INTEGER NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id) ON DELETE CASCADE, 
    CONSTRAINT uq_conv_msg_seq UNIQUE (conversation_id, sequence_number)
);
CREATE INDEX ix_conversation_messages_conversation_id ON conversation_messages (conversation_id);
CREATE INDEX ix_conv_msg_order ON conversation_messages (conversation_id, sequence_number);

CREATE TABLE visit_feedback (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    destination_name VARCHAR(255) NOT NULL, 
    reported_experience VARCHAR(50) NOT NULL, 
    perceived_crowd_level VARCHAR(50), 
    comments TEXT, 
    related_assessment_id UUID, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_visit_feedback_destination_name ON visit_feedback (destination_name);
CREATE INDEX ix_visit_feedback_user_id ON visit_feedback (user_id);

CREATE TABLE saved_destinations (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    destination_reference VARCHAR(255) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
    CONSTRAINT uq_user_saved_dest UNIQUE (user_id, destination_reference)
);
CREATE INDEX ix_saved_destinations_destination_reference ON saved_destinations (destination_reference);
CREATE INDEX ix_saved_destinations_user_id ON saved_destinations (user_id);

CREATE TABLE comfort_assessments (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    destination_reference VARCHAR(255) NOT NULL, 
    activity_type VARCHAR(100), 
    planned_time TIMESTAMP WITH TIME ZONE, 
    assessment_status VARCHAR(50) NOT NULL, 
    preference_match_score FLOAT NOT NULL, 
    reasons JSONB NOT NULL, 
    factors_considered JSONB NOT NULL, 
    unavailable_factors JSONB NOT NULL, 
    evidence_metadata JSONB NOT NULL, 
    model_versions JSONB NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_comfort_assessments_destination_reference ON comfort_assessments (destination_reference);
CREATE INDEX ix_comfort_assessments_user_id ON comfort_assessments (user_id);

CREATE TABLE refresh_tokens (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    token_identifier VARCHAR(255) NOT NULL, 
    token_hash VARCHAR(255) NOT NULL, 
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    revoked_at TIMESTAMP WITH TIME ZONE, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    replaced_by_token_id UUID, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE UNIQUE INDEX ix_refresh_tokens_token_identifier ON refresh_tokens (token_identifier);
CREATE INDEX ix_refresh_tokens_user_id ON refresh_tokens (user_id);

INSERT INTO alembic_version (version_num) VALUES ('001_initial_schema') RETURNING alembic_version.version_num;

COMMIT;
```

### Rollback Migration: `alembic downgrade 001_initial_schema:base --sql`
```sql
BEGIN;

-- Running downgrade 001_initial_schema ->
DROP TABLE refresh_tokens;
DROP TABLE comfort_assessments;
DROP TABLE saved_destinations;
DROP TABLE visit_feedback;
DROP TABLE conversation_messages;
DROP TABLE conversations;
DROP TABLE user_profiles;
DROP TABLE users;

DELETE FROM alembic_version WHERE alembic_version.version_num = '001_initial_schema';

COMMIT;
```

---

## 4. Operational Migration Commands

To manage schema migrations in development, staging, and production:

1. **Apply all pending migrations:**
   ```bash
   alembic -c backend/alembic.ini upgrade head
   ```
2. **Roll back previous migration:**
   ```bash
   alembic -c backend/alembic.ini downgrade -1
   ```
3. **Autogenerate new migration from model changes:**
   ```bash
   alembic -c backend/alembic.ini revision --autogenerate -m "describe changes"
   ```
4. **Inspect current database revision:**
   ```bash
   alembic -c backend/alembic.ini current
   ```
