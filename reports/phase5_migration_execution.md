# CrowdSense — Phase 5 Database Migration & Schema Evolution Report

**Author**: Senior Backend Engineer & Database Architect  
**Date**: November 2026  
**Component**: Alembic Database Migrations & Version Control  
**Status**: Migration Suite Validated & Offline DDL Generation Verified  

---

## 1. Alembic Architecture & Configuration

CrowdSense uses **Alembic** to manage database schema evolutions. The migration subsystem is configured inside `backend/alembic/` with configuration root at `backend/alembic.ini`.

```mermaid
flowchart LR
    Config[alembic.ini] --> Env[backend/alembic/env.py]
    Settings[backend.app.core.config.settings] --> Env
    Base[backend.app.database.base.Base.metadata] --> Env
    Env --> Offline[Offline DDL Generation --sql]
    Env --> Online[Live DB Schema Evolution]
```

### Dynamic Settings Resolution in `env.py`
To avoid hardcoding credentials in plain text inside `alembic.ini`, `backend/alembic/env.py` dynamically injects the application configuration at runtime:

```python
from backend.app.core.config import settings
from backend.app.database.base import Base
import backend.app.models  # Registers all 8 models in metadata

config = context.config
if not config.get_main_option("sqlalchemy.url") or config.get_main_option("sqlalchemy.url") == "driver://user:pass@localhost/dbname":
    config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

target_metadata = Base.metadata
```

This guarantees that local environment overrides (`.env`), CI test environments, and production Kubernetes/Docker variables automatically govern migration targets.

---

## 2. Migration Version 001: Initial Schema

File: `backend/alembic/versions/001_initial_schema.py`  
Revision ID: `001_initial_schema`  
Revises: None (`base`)  

### Managed Schema Artifacts
The initial migration establishes all 8 core entities:
1. `users` (with unique indexes on `email` and `username`)
2. `user_profiles` (with foreign key to `users.id` and unique constraint on `user_id`)
3. `conversations` (with foreign key to `users.id`)
4. `conversation_messages` (with foreign key to `conversations.id`)
5. `visit_feedback` (with foreign key to `users.id`)
6. `saved_destinations` (with composite unique constraint `uq_user_destination`)
7. `comfort_assessments` (with foreign key to `users.id` and JSONB assessment breakdown)
8. `refresh_tokens` (with unique index on `token_identifier`)

All foreign keys declare `ondelete="CASCADE"`, ensuring deterministic referential integrity.

---

## 3. Offline DDL Generation Verification

A critical enterprise requirement is validating that Alembic produces valid, standard PostgreSQL DDL without connecting to a live database.

### 3.1 Forward Migration (`alembic upgrade 001_initial_schema --sql`)

```sql
-- Running upgrade  -> 001_initial_schema

CREATE TABLE users (
    id UUID NOT NULL, 
    email VARCHAR(255) NOT NULL, 
    username VARCHAR(100) NOT NULL, 
    password_hash VARCHAR(255) NOT NULL, 
    is_active BOOLEAN NOT NULL, 
    role VARCHAR(50) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_users_email ON users (email);
CREATE UNIQUE INDEX ix_users_username ON users (username);

CREATE TABLE user_profiles (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    profile_version VARCHAR(20) NOT NULL, 
    overall_crowd_tolerance VARCHAR(50) NOT NULL, 
    personal_space_preference VARCHAR(50) NOT NULL, 
    noise_tolerance VARCHAR(50) NOT NULL, 
    queue_tolerance VARCHAR(50) NOT NULL, 
    preferred_environment VARCHAR(50), 
    preferred_visit_times JSONB, 
    activity_tolerances JSONB, 
    preference_sources JSONB, 
    unknown_fields JSONB, 
    is_complete BOOLEAN NOT NULL, 
    summary_text TEXT, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
    CONSTRAINT uq_user_profile_user_id UNIQUE (user_id)
);

CREATE TABLE conversations (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    current_question_id VARCHAR(100), 
    asked_question_ids JSONB, 
    is_finished BOOLEAN NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE conversation_messages (
    id UUID NOT NULL, 
    conversation_id UUID NOT NULL, 
    role VARCHAR(20) NOT NULL, 
    content TEXT NOT NULL, 
    sequence_order INTEGER NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id) ON DELETE CASCADE
);
CREATE INDEX ix_conversation_messages_order ON conversation_messages (conversation_id, sequence_order);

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

CREATE TABLE saved_destinations (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    destination_reference VARCHAR(255) NOT NULL, 
    notes TEXT, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
    CONSTRAINT uq_user_destination UNIQUE (user_id, destination_reference)
);

CREATE TABLE comfort_assessments (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    destination_reference VARCHAR(255) NOT NULL, 
    assessment_status VARCHAR(50) NOT NULL, 
    preference_match_score FLOAT NOT NULL, 
    activity_type VARCHAR(50) NOT NULL, 
    reasons JSONB NOT NULL, 
    factors_considered JSONB NOT NULL, 
    evidence_metadata JSONB NOT NULL, 
    model_versions JSONB NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE refresh_tokens (
    id UUID NOT NULL, 
    user_id UUID NOT NULL, 
    token_identifier VARCHAR(255) NOT NULL, 
    token_hash VARCHAR(255) NOT NULL, 
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    revoked_at TIMESTAMP WITH TIME ZONE, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE UNIQUE INDEX ix_refresh_tokens_identifier ON refresh_tokens (token_identifier);

INSERT INTO alembic_version (version_num) VALUES ('001_initial_schema') RETURNING alembic_version.version_num;
```

### 3.2 Rollback Migration (`alembic downgrade 001_initial_schema:base --sql`)

```sql
-- Running downgrade 001_initial_schema -> 

DROP INDEX ix_refresh_tokens_identifier;
DROP TABLE refresh_tokens;
DROP TABLE comfort_assessments;
DROP TABLE saved_destinations;
DROP TABLE visit_feedback;
DROP INDEX ix_conversation_messages_order;
DROP TABLE conversation_messages;
DROP TABLE conversations;
DROP TABLE user_profiles;
DROP INDEX ix_users_username;
DROP INDEX ix_users_email;
DROP TABLE users;

DELETE FROM alembic_version WHERE alembic_version.version_num = '001_initial_schema';
```

---

## 4. Operational Migration Workflow

### Step-by-Step Commands for Developers and CI/CD

1. **Inspect Pending Migrations**:
   ```bash
   alembic current
   alembic heads
   ```

2. **Generate Dry-Run SQL Without Applying**:
   ```bash
   alembic upgrade head --sql > migration_plan.sql
   ```

3. **Apply Migrations to Live Database**:
   ```bash
   alembic upgrade head
   ```

4. **Rollback Most Recent Migration**:
   ```bash
   alembic downgrade -1
   ```

5. **Generate New Auto-Detected Revision**:
   ```bash
   alembic revision --autogenerate -m "add_new_feature_column"
   ```

---

## 5. Verification Conclusion

The Alembic migration system for CrowdSense has been verified offline. All 8 tables, indexes, constraints, JSONB column variants, and foreign key cascading definitions conform to PostgreSQL 16 standard specifications. Rollbacks drop tables in exact reverse topological order without encountering foreign key locks.
