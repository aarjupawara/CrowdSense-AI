# 11 — Commands and Setup Guide

All commands below assume PowerShell from the repository root (`c:\Users\AARJU\OneDrive\Desktop\Projects\Crawd Predication`).

> [!IMPORTANT]
> **First Step Before Running Anything Today (Dec 5, 2026):**  
> Because 149 tracked files (`backend/`, `artifacts/footfall/`, `frontend/package.json`, `.env.example`, `.gitignore`, etc.) were deleted from the working directory after commit `a6c735b`, run Step 1 (`git restore .`) first after inspecting `git status` — **never run blindly if you want to keep uncommitted deletions**.

---

## 1. Restore Working Tree From Local Commit `a6c735b`

```powershell
# Inspect current deleted tracked files first
git status --short

# Restore all 149 deleted tracked files cleanly from HEAD (commit a6c735b)
# (Does not touch untracked/ignored files like crowdsense_dev.db or frontend/.env)
git restore .
```

---

## 2. Environment Configuration

```powershell
# Optional for local dev: root .env is NOT required because Settings defaults to SQLite crowdsense_dev.db
Copy-Item .env.example .env

# Frontend environment (already exists at frontend/.env):
# VITE_API_BASE_URL=http://localhost:8000/api/v1
# VITE_ENABLE_MOCK_MODE=false
Copy-Item frontend/.env.example frontend/.env
```

---

## 3. Dependency Installation

### Python Backend & ML Dependencies
```powershell
# Install core listed dependencies
python -m pip install -r requirements.txt

# Install auth/DB/lint packages currently missing from requirements.txt (verified required by backend)
python -m pip install "argon2-cffi>=25.1.0" "PyJWT>=2.10.0" "psycopg[binary]>=3.2.0" "aiosqlite>=0.20.0" ruff
```

### Frontend Dependencies
```powershell
npm --prefix frontend install
```

---

## 4. Database Setup & Migrations

### Option A: Zero-Config Local SQLite (Default Dev Mode)
No manual command is required. Starting FastAPI with `APP_ENV=development` (default) automatically executes Alembic `upgrade head` against `crowdsense_dev.db`.
To run Alembic manually for SQLite or PostgreSQL:
```powershell
python -m alembic -c backend/alembic.ini upgrade head
```

### Option B: PostgreSQL 16 via Docker (When Docker Is Installed)
```powershell
# Start Postgres 16 container on 127.0.0.1:5432
docker compose up -d

# Point backend to Postgres
$env:DATABASE_URL="postgresql+psycopg://crowdsense_user:change_me@localhost:5432/crowdsense"

# Run migrations and verify live Postgres integration
python -m alembic -c backend/alembic.ini upgrade head
python backend/tests/verify_postgresql_live.py
```

---

## 5. Starting the Application

### Terminal 1 — FastAPI Backend Server (Port 8000)
```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`
- Readiness Check (ML + DB `SELECT 1`): `http://127.0.0.1:8000/ready`

### Terminal 2 — React + Vite Frontend (Port 5173)
```powershell
npm --prefix frontend run dev
```
- Web App: `http://localhost:5173`

---

## 6. Running Tests, Linters & Production Builds

```powershell
# 1. Run full Python test suite (ML + Backend API + DB + Auth)
python -m pytest

# 2. Run Phase A standalone end-to-end runtime & restart persistence script
python backend/tests/verify_phaseA_local_runtime.py

# 3. Run Python linter
python -m ruff check src/ backend/ tests/

# 4. Run Frontend unit tests (Vitest)
npm --prefix frontend test -- --run

# 5. Run Frontend linter (Oxlint)
npm --prefix frontend run lint

# 6. Run strict TypeScript check (without emitting build artifacts)
npx --prefix frontend tsc -p frontend/tsconfig.app.json --noEmit

# 7. Build production static bundle (outputs to frontend/dist/)
npm --prefix frontend run build
```

---

## 7. Offline ML Data & Training Pipeline Commands

```powershell
# Re-download & regenerate Dublin 2023-2025 hourly parquet (requires internet)
python -m src.data.footfall.ingest_dublin

# Regenerate EDA charts and summary JSON in reports/footfall/
python -m src.data.footfall.footfall_eda

# Retrain multi-horizon XGBoost/HistGB models & save 1h champion artifact
python -m src.models.footfall.train

# Train prototype CSRNet on calibration dataset (CPU calibration mode)
python -m src.models.crowd_vision.train
```

---

## 8. Debugging & Deployment Notes

- **Debug Startup / Routes:** `python backend/verify_runtime.py` boots Uvicorn on an ephemeral port and probes `/health`, `/ready`, `/docs`, `/openapi.json`.
- **Production Enforcement:** When deploying to production (`APP_ENV=production`), you **must** supply a non-SQLite `DATABASE_URL` (`postgresql+psycopg://...`) AND change `JWT_SECRET_KEY` to a random 32+ byte secret.
- **Deployment Gap:** No `Dockerfile` or CI/CD files exist yet; deployment requires creating multi-stage Dockerfiles or platform start commands (`uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT` and serving `frontend/dist` with SPA `index.html` fallback).
