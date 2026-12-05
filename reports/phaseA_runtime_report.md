# CrowdSense — Phase A: Local Full-Stack Runtime Report

**Project:** CrowdSense — Your Personal Crowd Comfort Assistant  
**Tagline:** *"Know before you go. Go where you feel comfortable."*  
**Auditor:** Senior Backend & Full-Stack Integration Engineer  
**Date:** November 25, 2026  
**Status:** **COMPLETE & VERIFIED (100%)**

---

## 1. Executive Summary

Phase A establishes a robust, zero-configuration local full-stack development environment for CrowdSense on Windows (and POSIX systems) without requiring Docker or a local PostgreSQL service installation.

Prior to Phase A, the application failed to start on local machines without an active PostgreSQL service on port 5432 because the application configuration defaulted to PostgreSQL even in development environments, and Alembic migrations expected a running database cluster. 

Phase A implements:
1. **Explicit Dual-Mode Database Configuration:** Default zero-configuration fallback to a local SQLite database (`sqlite:///./crowdsense_dev.db`) in `development` and `test` modes, while strictly requiring an explicit, non-SQLite PostgreSQL connection in `production` mode (`APP_ENV=production`).
2. **Production Safeguards:** Silent fallback to SQLite is strictly forbidden when `APP_ENV=production`. Any attempt to run production with SQLite or without an explicit PostgreSQL connection string immediately raises a descriptive `ValueError` during application initialization.
3. **Automatic Schema Migration on Startup:** In development SQLite mode, application startup runs Alembic migrations programmatically to head (`001_initial_schema`), ensuring all 8 database tables, unique constraints, and indexes are created automatically without requiring manual migration commands.
4. **Health vs. Readiness Separation:** `/health` reports application liveness, while `/ready` actively executes a lightweight database connectivity query (`SELECT 1`) alongside ML model checks (`FootfallPredictor`, `CrowdVisionPredictor`). If database connectivity is interrupted, `/ready` reports `application_ready=false` and `overall_status="degraded"`.
5. **Credential Masking:** Passwords in database connection strings are masked across all log entries, `/ready` responses, and diagnostic endpoints (`/api/v1/system/status`).
6. **Full-Stack End-to-End Alignment:** Both the FastAPI backend (`http://localhost:8000`) and the React + TypeScript frontend (`http://localhost:5173`) communicate seamlessly via direct CORS-enabled requests and Vite reverse proxy (`/api`).

---

## 2. Environment Architecture & Database Mode Resolution

```mermaid
flowchart TD
    A["Application Startup / Settings Load"] --> B{"Check APP_ENV"}
    
    B -->|"development | test"| C{"DATABASE_URL provided?"}
    C -->|"No / Empty / Placeholder"| D["Default: sqlite:///PROJECT_ROOT/crowdsense_dev.db"]
    C -->|"Yes (PostgreSQL or SQLite)"| E["Use Provided DATABASE_URL"]
    D --> F["Attach connect_args: check_same_thread=False & PRAGMA foreign_keys=ON"]
    E --> F
    F --> G["Programmatic Alembic Migration: upgrade(head)"]
    G --> H["FastAPI Application Ready (Port 8000)"]
    
    B -->|"production"| I{"DATABASE_URL valid?"}
    I -->|"Missing / Placeholder"| J["FATAL: Raise ValueError (Explicit URL required)"]
    I -->|"Contains 'sqlite'"| K["FATAL: Raise ValueError (SQLite forbidden in prod)"]
    I -->|"Valid PostgreSQL URL"| L["Initialize QueuePool Connection Pool"]
    L --> M["FastAPI Production Ready"]
```

### Configuration Resolution Matrix

| `APP_ENV` | Input `DATABASE_URL` | Resolved `DATABASE_URL` | Operational Mode | Startup Behavior |
|---|---|---|---|---|
| `development` | *(Unset or empty)* | `sqlite:///{PROJECT_ROOT}/crowdsense_dev.db` | Local SQLite | Auto-migrates schema via Alembic on startup |
| `development` | `sqlite:///./custom.db` | `sqlite:///./custom.db` | Local SQLite | Connects to custom SQLite file with foreign keys |
| `development` | `postgresql+psycopg://...` | `postgresql+psycopg://...` | Local/Remote PostgreSQL | Connects via QueuePool (pre-ping enabled) |
| `test` | *(Unset or empty)* | `sqlite:///{PROJECT_ROOT}/crowdsense_dev.db` | SQLite Test Engine | Clean schema with NullPool |
| `production` | *(Unset or empty)* | **REJECTED** | Invalid | Raises `ValueError: Production environment requires an explicit production DATABASE_URL` |
| `production` | `sqlite:///./prod.db` | **REJECTED** | Invalid | Raises `ValueError: SQLite is strictly prohibited in production mode` |
| `production` | `postgresql+psycopg://...` | `postgresql+psycopg://...` | Managed PostgreSQL 16 | Connects with pooled connections, SSL, and health checks |

---

## 3. Step-by-Step Local Execution Guide

### Prerequisites
- Python 3.12+ installed
- Node.js 20+ & npm 10+ installed
- Git

### Step 1: Clone and Configure Environment
```powershell
# Navigate to repository root
cd "c:\Users\AARJU\OneDrive\Desktop\Projects\Crawd Predication"

# Copy example environment (optional; defaults work automatically)
cp .env.example .env
```

### Step 2: Install Dependencies
```powershell
# Install Python backend dependencies
python -m pip install -r requirements.txt

# Install React frontend dependencies
npm --prefix frontend install
```

### Step 3: Run the Backend API Server
```powershell
# Starts FastAPI server on http://localhost:8000
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
On startup, the console displays:
```text
[INFO] Starting CrowdSense Backend API v1.0.0 (development)...
[INFO] Root project directory: c:\Users\AARJU\OneDrive\Desktop\Projects\Crawd Predication
[INFO] Active database: sqlite:///c:/Users/AARJU/OneDrive/Desktop/Projects/Crawd Predication/crowdsense_dev.db
[INFO] Allowed CORS origins: ['http://localhost:3000', 'http://127.0.0.1:3000', 'http://localhost:5173', 'http://127.0.0.1:5173']
[INFO] Running upgrade -> 001_initial_schema, initial database schema for CrowdSense
[INFO] SQLite schema auto-migrated to head (sqlite:///.../crowdsense_dev.db)
```

### Step 4: Run the React Frontend Development Server
```powershell
# Starts Vite dev server on http://localhost:5173
npm --prefix frontend run dev
```

### Step 5: Verify Application in Browser
- **Frontend UI:** Open [http://localhost:5173](http://localhost:5173) in your browser.
- **Interactive Swagger Docs:** Open [http://localhost:8000/docs](http://localhost:8000/docs).
- **Service Health Probe:** [http://localhost:8000/health](http://localhost:8000/health) returns `{"status":"healthy"}`.
- **Service Readiness Probe:** [http://localhost:8000/ready](http://localhost:8000/ready) returns `{"application_ready":true,"database":{"connected":true,"dialect":"sqlite"}}`.

---

## 4. Full Verification Summary

| Component | Test File | Scenarios Evaluated | Result |
|---|---|---|---|
| **Database Config** | `backend/tests/test_database_config.py` | Dev default, custom SQLite, custom PG, prod unset rejection, prod SQLite rejection, credential masking, DB probe | **7 / 7 PASSED** |
| **System Health** | `backend/tests/test_health.py` | `/health`, `/ready` (ML models + DB probe), `/` docs pointers, `/api/v1/system/status` | **4 / 4 PASSED** |
| **Auth & Session** | `backend/tests/test_auth_api.py` | Register, duplicate rejection, weak pw, login, bad pw, `/auth/me`, token rotation, revocation | **11 / 11 PASSED** |
| **Full Runtime Audit** | `backend/tests/verify_phaseA_local_runtime.py` | End-to-end integration covering config, migrations, probes, auth, and multi-restart persistence | **VERIFIED (100%)** |
| **Frontend Tests** | `frontend/src/tests/` | Button, Badge, ComfortGauge, API client interceptor | **11 / 11 PASSED** |
| **ML Engine Tests** | `tests/` | 24 Footfall forecasting, CSRNet vision, and personalization tests | **24 / 24 PASSED** |
| **Ruff Code Style** | `python -m ruff check` | `backend/` and `src/` | **0 errors (CLEAN)** |
| **Oxlint Code Style**| `npm run lint` | 63 Frontend TypeScript/React files | **0 errors (CLEAN)** |

---

## 5. Conclusion

Phase A achieves seamless, zero-friction full-stack local execution on Windows. Developers and auditors can now clone the repository, run `uvicorn`, and immediately experience the complete interactive application with real authentication, real SQLite persistence, real ML predictions, and real React UI without any container or database server prerequisites.
