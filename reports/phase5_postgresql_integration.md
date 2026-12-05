# CrowdSense — Phase 5 PostgreSQL 16 Integration & Data Architecture

**Author**: Senior Backend Engineer & Technical Architect  
**Date**: November 2026  
**Component**: Relational Database, SQLAlchemy 2.0 ORM & Connection Management  
**Status**: Architecture Complete & Dialect-Portable | Live Container Blocked on Host  

---

## 1. Overview & Architectural Goals

In Phase 5, CrowdSense transitions from ephemeral in-memory storage to a durable, ACID-compliant relational data architecture built around **PostgreSQL 16**.

### Architectural Goals
1. **Durability**: Persistent storage of user accounts, comfort profiles, onboarding conversations, crowd feedback, saved destinations, and comfort assessment logs.
2. **Dialect Portability**: Clean separation between PostgreSQL (production/staging) and SQLite (in-memory fast unit tests) without code duplication or conditional logic inside repositories.
3. **Enterprise Pooling**: Resilient connection lifecycle handling stale connections via pre-ping checks and controlled pooling.
4. **Relational Integrity**: Strict foreign key constraints with cascading deletes to eliminate orphan records.

```mermaid
graph TD
    Client[Client / FastAPI Router] --> Dep[Session Dependency: get_db_session]
    Dep --> Pool[SQLAlchemy QueuePool / Engine]
    Pool --> Dialect{Dialect Detector}
    Dialect -->|production| PG[(PostgreSQL 16 Engine)]
    Dialect -->|tests| SQ[(In-Memory SQLite Engine)]
    PG --> Models[SQLAlchemy 2.0 Declarative Models]
    SQ --> Models
```

---

## 2. Docker Compose Configuration

A production-aligned local container configuration is provided at the repository root in `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: crowdsense-postgres
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-crowdsense_user}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-change_me}
      POSTGRES_DB: ${POSTGRES_DB:-crowdsense}
    ports:
      - "127.0.0.1:5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - crowdsense-network

volumes:
  postgres_data:
    driver: local

networks:
  crowdsense-network:
    driver: bridge
```

### Security & Operational Highlights
- **Loopback Binding**: Bound explicitly to `127.0.0.1:5432` to prevent unauthorized network exposure on public interfaces.
- **Pinned Distribution**: Uses `postgres:16-alpine` for lightweight footprint (<100MB) and reproducible glibc/musl behaviors.
- **Automated Healthchecks**: Validates connectivity with `pg_isready` before downstream services attempt migrations.

---

## 3. Cross-Dialect Portability Strategy

To allow sub-second automated test runs without requiring an active PostgreSQL daemon, the database layer leverages SQLAlchemy 2.0 type variance:

### Native JSONB / JSON Column Type
In `backend/app/database/base.py`:
```python
from sqlalchemy import JSON
from sqlalchemy.dialects import postgresql
from sqlalchemy.types import TypeDecorator

class JSONBType(TypeDecorator):
    """Platform-independent JSON type.
    Uses PostgreSQL's native JSONB when running on PostgreSQL,
    and falls back to standard JSON on SQLite.
    """
    impl = JSON
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(postgresql.JSONB())
        return dialect.type_descriptor(JSON())
```

### Native UUID Support
All entity primary keys and foreign keys use SQLAlchemy's native `Uuid(as_uuid=True)`. On PostgreSQL, this translates to native 128-bit `UUID` columns; on SQLite, it seamlessly handles string conversion (`CHAR(32)`).

### SQLite Foreign Key Enforcement
By default, SQLite ignores `FOREIGN KEY` constraints. In `backend/app/database/session.py` and `conftest.py`, a connection listener enables foreign keys automatically:
```python
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if engine.dialect.name == "sqlite":
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
```

---

## 4. Database Schema & Entity Relationships

The schema comprises 8 tables designed around relational normalization:

```mermaid
erDiagram
    USERS ||--o| USER_PROFILES : has
    USERS ||--o{ CONVERSATIONS : owns
    USERS ||--o{ VISIT_FEEDBACK : submits
    USERS ||--o{ SAVED_DESTINATIONS : bookmarks
    USERS ||--o{ COMFORT_ASSESSMENTS : requests
    USERS ||--o{ REFRESH_TOKENS : holds
    CONVERSATIONS ||--o{ CONVERSATION_MESSAGES : contains

    USERS {
        uuid id PK
        string email UK
        string username UK
        string password_hash
        boolean is_active
        string role
        timestamp created_at
        timestamp updated_at
    }

    USER_PROFILES {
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
        timestamp created_at
        timestamp updated_at
    }

    CONVERSATIONS {
        uuid id PK
        uuid user_id FK
        string current_question_id
        jsonb asked_question_ids
        boolean is_finished
        timestamp created_at
        timestamp updated_at
    }

    CONVERSATION_MESSAGES {
        uuid id PK
        uuid conversation_id FK
        string role
        text content
        integer sequence_order
        timestamp created_at
    }

    VISIT_FEEDBACK {
        uuid id PK
        uuid user_id FK
        string destination_name
        string reported_experience
        string perceived_crowd_level
        text comments
        uuid related_assessment_id
        timestamp created_at
    }

    SAVED_DESTINATIONS {
        uuid id PK
        uuid user_id FK
        string destination_reference
        text notes
        timestamp created_at
    }

    COMFORT_ASSESSMENTS {
        uuid id PK
        uuid user_id FK
        string destination_reference
        string assessment_status
        float preference_match_score
        string activity_type
        jsonb reasons
        jsonb factors_considered
        jsonb evidence_metadata
        jsonb model_versions
        timestamp created_at
    }

    REFRESH_TOKENS {
        uuid id PK
        uuid user_id FK
        string token_identifier UK
        string token_hash
        timestamp expires_at
        timestamp revoked_at
        timestamp created_at
    }
```

### Table Specifications & Constraints
1. **`users`**: Root tenant identity table. Enforces unique constraints on `email` and `username`.
2. **`user_profiles`**: 1-to-1 relationship with `users` (`user_id` unique). Stores normalized comfort preferences and JSONB arrays.
3. **`conversations`**: Onboarding dialog state tracking. Foreign key `user_id` cascades on delete.
4. **`conversation_messages`**: Ordered chat logs. Foreign key `conversation_id` cascades on delete.
5. **`visit_feedback`**: Post-visit feedback records linked to users.
6. **`saved_destinations`**: User bookmarks with composite uniqueness constraint `uq_user_destination (user_id, destination_reference)`.
7. **`comfort_assessments`**: Historical audit log of comfort decisions with JSONB factor breakdowns.
8. **`refresh_tokens`**: Hashed session tokens with unique `token_identifier` (JTI) for rotation.

---

## 5. Connection Pooling & Session Lifecycle

In `backend/app/database/session.py`:

```python
_engine = create_engine(
    db_url,
    poolclass=QueuePool,
    pool_size=settings.DATABASE_POOL_SIZE,        # Default: 5
    max_overflow=settings.DATABASE_MAX_OVERFLOW,  # Default: 10
    pool_timeout=settings.DATABASE_POOL_TIMEOUT,  # Default: 30s
    pool_recycle=settings.DATABASE_POOL_RECYCLE,  # Default: 1800s (30m)
    pool_pre_ping=True,                           # Detects broken TCP connections
)
```

### FastAPI Dependency Injection
In `backend/app/database/dependencies.py`:
```python
def get_db_session() -> Generator[Session, None, None]:
    """Provides a managed SQLAlchemy database session per request."""
    session_factory = get_session_maker()
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
```
Every HTTP request gets an isolated session that automatically commits on success and rolls back on exception, preventing unhandled transaction leaks.

---

## 6. Live Verification Protocol

Once Docker Desktop or a remote PostgreSQL instance is available:

```bash
# Verify live connectivity, schema, UUID/JSONB, constraints, repositories, and cascades:
python backend/tests/verify_postgresql_live.py --url postgresql+psycopg://crowdsense_user:change_me@localhost:5432/crowdsense
```

The script reports explicit `[PASS]` / `[FAIL]` status for each check without manual database inspection.
