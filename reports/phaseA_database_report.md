# CrowdSense — Phase A: Database Configuration & Migration Report

**Project:** CrowdSense — Your Personal Crowd Comfort Assistant  
**Auditor:** Senior Database & Backend Systems Engineer  
**Date:** November 25, 2026  
**Status:** **COMPLETE & VERIFIED (100%)**

---

## 1. Architectural Overview

CrowdSense employs a flexible, production-hardened database architecture designed to satisfy two distinct operational environments:
1. **Frictionless Local Development:** Runs immediately on any Windows, macOS, or Linux workstation using a self-initializing, file-backed SQLite database (`crowdsense_dev.db`) located in the project root.
2. **Enterprise Cloud Production:** Connects to a high-availability PostgreSQL 16 cluster with connection pooling, statement pre-pinging, native UUIDs, JSONB document fields, and strict credential management.

The database layer is managed through SQLAlchemy 2.0 Declarative ORM and version-controlled Alembic migrations.

---

## 2. Configuration Resolution Engine

Configuration is governed by `backend/app/core/config.py` using Pydantic Settings (`BaseSettings`) and an `after`-mode model validator:

```python
@model_validator(mode="after")
def validate_and_resolve_database_url(self) -> "Settings":
    env = (self.APP_ENV or "development").strip().lower()
    default_pg_placeholder = "postgresql+psycopg://crowdsense_user:change_me@localhost:5432/crowdsense"

    if env == "production":
        if not self.DATABASE_URL or self.DATABASE_URL == default_pg_placeholder:
            raise ValueError(
                "Production environment (APP_ENV=production) requires an explicit production DATABASE_URL."
            )
        if "sqlite" in self.DATABASE_URL.lower():
            raise ValueError(
                "SQLite is strictly prohibited in production mode (APP_ENV=production). "
                "A valid PostgreSQL connection string is required."
            )
    else:
        # Development / test / staging fallback to local SQLite
        if not self.DATABASE_URL or self.DATABASE_URL.strip() == "" or self.DATABASE_URL == default_pg_placeholder:
            default_sqlite_path = (self.PROJECT_ROOT_PATH / "crowdsense_dev.db").resolve()
            self.DATABASE_URL = f"sqlite:///{default_sqlite_path.as_posix()}"

    return self
```

### Safety Principles Enforced:
1. **Explicit Zero-Config Default:** If `.env` is absent or `DATABASE_URL` is empty, development automatically targets `{PROJECT_ROOT}/crowdsense_dev.db`.
2. **No Silent Production Fallback:** In `APP_ENV=production`, CrowdSense **refuses to boot** unless an explicit, non-SQLite connection string is configured.
3. **Password Masking:** Connection credentials are sanitised via `sanitize_db_url()`:
   ```python
   def sanitize_db_url(url: str) -> str:
       if not url:
           return ""
       return re.sub(r"://([^:]+):([^@]+)@", r"://\1:***@", url)
   ```
   Ensures that connection strings such as `postgresql+psycopg://app_user:secret_password@db.cluster.com:5432/crowdsense` are securely printed as `postgresql+psycopg://app_user:***@db.cluster.com:5432/crowdsense`.

---

## 3. SQLAlchemy 2.0 Engine Configuration

Located in `backend/app/database/session.py`, `get_engine()` adapts to the resolved dialect:

```python
def get_engine(database_url: str | None = None) -> Engine:
    ...
    if "sqlite" in url:
        engine_kwargs["poolclass"] = NullPool
        engine_kwargs["connect_args"] = {"check_same_thread": False}
        from sqlalchemy import event

        engine = create_engine(url, **engine_kwargs)

        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    else:
        engine_kwargs["poolclass"] = QueuePool
        engine_kwargs["pool_size"] = settings.DB_POOL_SIZE
        engine_kwargs["max_overflow"] = settings.DB_MAX_OVERFLOW
        engine_kwargs["pool_timeout"] = settings.DB_POOL_TIMEOUT
        engine_kwargs["pool_pre_ping"] = True
        engine = create_engine(url, **engine_kwargs)
```

### SQLite Specific Enhancements:
- **`NullPool`:** Prevents pooling connections across distinct threads with conflicting transaction states.
- **`check_same_thread: False`:** Crucial for FastAPI asynchronous worker threads, allowing database connections to be accessed across FastAPI task threads without `sqlite3.ProgrammingError`.
- **`PRAGMA foreign_keys=ON`:** Injects a connection listener enabling strict referential integrity and `ON DELETE CASCADE` semantics on SQLite, matching PostgreSQL behavior.

### PostgreSQL Specific Enhancements:
- **`QueuePool`:** Maintains 5 warm connections (`DB_POOL_SIZE=5`) with up to 10 surge connections (`DB_MAX_OVERFLOW=10`).
- **`pool_pre_ping=True`:** Issues a pessimistic ping before checking out pooled connections to eliminate stale socket disconnections.

---

## 4. Alembic Migration Engine & Automatic Startup

Alembic is the authoritative schema migration manager for CrowdSense.

### Configuration (`backend/alembic/env.py`)
`env.py` dynamically resolves connection strings and automatically toggles batch rendering mode:
```python
def run_migrations_online() -> None:
    url = get_sync_database_url()
    ...
    is_sqlite = "sqlite" in url

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=is_sqlite,
        )
        with context.begin_transaction():
            context.run_migrations()
```

### Batch Mode Support (`render_as_batch=True`)
SQLite lacks native support for several `ALTER TABLE` operations (such as dropping columns, altering nullability, or adding foreign keys). Alembic's batch mode creates temporary tables, copies data, drops original tables, and renames, ensuring identical migration scripts work seamlessly on both SQLite and PostgreSQL.

### Programmatic Startup Migration
In `backend/app/main.py`, the `lifespan` handler detects SQLite development environments and runs migrations automatically:
```python
def init_database_schema() -> None:
    if "sqlite" in settings.DATABASE_URL.lower():
        from alembic import command
        from alembic.config import Config

        alembic_ini = settings.PROJECT_ROOT_PATH / "backend" / "alembic.ini"
        alembic_dir = settings.PROJECT_ROOT_PATH / "backend" / "alembic"
        if alembic_ini.exists():
            try:
                cfg = Config(str(alembic_ini))
                cfg.set_main_option("script_location", str(alembic_dir))
                cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
                command.upgrade(cfg, "head")
                logger.info(f"SQLite schema auto-migrated to head ({settings.masked_database_url})")
                return
            except Exception as e:
                logger.warning(f"Alembic auto-upgrade issue: {e}. Falling back to Base.metadata.create_all.")

        Base.metadata.create_all(bind=get_engine())
```

---

## 5. Schema Inventory (`001_initial_schema.py`)

All 8 application tables were verified created inside `crowdsense_dev.db`:

| Table Name | Primary Key | Key Constraints & Indexes | Foreign Keys |
|---|---|---|---|
| `users` | `id (UUID)` | `ix_users_email` (Unique), `ix_users_username` (Unique) | None |
| `user_profiles` | `id (UUID)` | `ix_user_profiles_user_id` (Unique), `uq_user_profiles_user_id` | `user_id -> users.id (CASCADE)` |
| `conversations` | `id (UUID)` | `ix_conversations_user_id` | `user_id -> users.id (CASCADE)` |
| `conversation_messages` | `id (UUID)` | `ix_conv_msg_order (conversation_id, sequence_number)` | `conversation_id -> conversations.id (CASCADE)` |
| `visit_feedback` | `id (UUID)` | `ix_visit_feedback_user_id`, `ix_visit_feedback_destination_name` | `user_id -> users.id (CASCADE)` |
| `saved_destinations` | `id (UUID)` | `ix_saved_destinations_user_id`, `ix_saved_destinations_destination_reference` | `user_id -> users.id (CASCADE)` |
| `comfort_assessments` | `id (UUID)` | `ix_comfort_assessments_user_id`, `ix_comfort_assessments_destination_reference` | `user_id -> users.id (CASCADE)` |
| `refresh_tokens` | `id (UUID)` | `ix_refresh_tokens_token_identifier` (Unique), `ix_refresh_tokens_user_id` | `user_id -> users.id (CASCADE)` |

---

## 6. Database Readiness Probe Implementation

To separate simple HTTP liveness (`/health`) from complete application readiness (`/ready`), a database connectivity probe is implemented in `backend/app/database/session.py`:

```python
def check_database_connectivity(engine: Engine | None = None) -> dict[str, Any]:
    eng = engine or get_engine()
    start = time.perf_counter()
    try:
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        dialect_name = eng.dialect.name
        raw_db = eng.url.database or "default"
        if dialect_name == "sqlite" and raw_db:
            raw_db = Path(raw_db).name

        return {
            "connected": True,
            "dialect": dialect_name,
            "database": raw_db,
            "latency_ms": latency_ms,
            "error": None,
        }
    except Exception as exc:
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            "connected": False,
            "dialect": getattr(getattr(eng, "dialect", None), "name", "unknown") if eng else "unknown",
            "database": getattr(getattr(eng, "url", None), "database", "unknown") if eng else "unknown",
            "latency_ms": latency_ms,
            "error": str(exc),
        }
```

### Readiness Output Example (`GET /ready`):
```json
{
  "application_ready": true,
  "overall_status": "healthy",
  "models": {
    "footfall_forecasting": {
      "model_name": "XGBoost Footfall Regressor",
      "status": "ready"
    },
    "crowd_vision": {
      "model_name": "CSRNet Dilated CNN",
      "status": "ready"
    }
  },
  "database": {
    "connected": true,
    "dialect": "sqlite",
    "database": "crowdsense_dev.db",
    "latency_ms": 1.86,
    "error": null
  }
}
```

---

## 7. Audit Conclusion

The database layer achieves complete dialect portability. The identical repository methods (`PostgresUserRepository`, `PostgresProfileRepository`, `PostgresRefreshTokenRepository`, etc.) execute identically on SQLite in local development and on PostgreSQL in production without code branches or dialect-specific SQL hacks.
