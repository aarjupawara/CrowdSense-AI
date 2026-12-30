# 02 — Project Origin and Chronological History

This document reconstructs how the project evolved from its first commit in July 2026 to its current December 2026 state, **strictly separating Git-verified commit evidence from milestone report documentation**.

---

## 1. Confirmed Git Commit Timeline (`git log` Evidence)

Running `git log --all --stat` reveals **five key commits** across two GitHub remotes (`origin` and `crowdsense-ai`):

| Commit Hash | Date (Verified in `git log`) | Branch / Remote | Authoring Milestone | Evidence |
|---|---|---|---|---|
| `47c53e3` | `Wed Jul 15 22:35:45 2026 +0530` | `master` $\to$ renamed `main` | **Origin Prototype:** Initial commit — Crowd Prediction ML Project | Committed 7 files (`1,444` insertions + 8 MB `.pkl`): `.vscode/settings.json`, `app/app.py`, `context_crowd_comfort.csv`, `data/dataset.py`, `model/train.py`, `model/test.py`, `saved_models/comfort_model_improved.pkl`. |
| `085f8f5` | `Wed Jul 15 22:39:08 2026 +0530` | `origin/main` | Remote README init | Added 2-line `README.md` on `origin/main` (`crowd-prediction-system.git`). |
| `88f7c58` | `Wed Jul 15 22:41:12 2026 +0530` | `main`, `origin/main`, 4 `backup-*` branches | Merged remote README | Merged `origin/main` into local `main`. |
| `f443deb` | `Wed Nov 25 19:02:11 2026 +0530` | `crowdsense-ai/main` | New remote repository init | Standalone initial 2-line `README.md` commit on `CrowdSense-AI.git`. |
| `a6c735b` | `Sat Dec 5 10:26:54 2026 +0530` | `main` (local only, unpushed) | **Full CrowdSense AI Platform + Phase A** | Committed **269 files** (`34,792` insertions): moved legacy prototype to `legacy/`, deleted `saved_models/comfort_model_improved.pkl`, added `src/`, `tests/`, `artifacts/`, `data/`, `backend/`, `frontend/`, `reports/`, `docker-compose.yml`, `.gitignore`, `.env.example`, `README.md`. |

> [!IMPORTANT]
> **Notice about Intermediate Phases (1–6 & Phase A):**  
> Because Phases 1 through 6 and Phase A were developed locally on `main` without intermediate Git commits until `a6c735b` on December 5, 2026, the internal sub-steps between July 15 and December 5 are reconstructed below from **file contents, timestamps, and engineering reports in `reports/`**, rather than per-phase Git commits.

---

## 2. How the Project Started ("From Zero"): The Legacy Prototype (`47c53e3`)

Inspecting the archived files in `legacy/` shows the exact starting point of the repository:

1. **Synthetic Data Generator (`legacy/scripts/dataset_synthetic.py`, originally `data/dataset.py`):**
   - Generated **1,000 synthetic rows** using Python `random` and `numpy` with seed `42`.
   - Simulated fake restaurant/mall context features (`Day`, `Hour`, `Weather`, `Temperature`, `Humidity`, `Event`, `Holiday`, `Festival`, `ParkingDistance_m`, `AirQuality_AQI`, `User_Max_Crowd`, `User_Noise_Tolerance`) and labeled `Comfort` via heuristic rules (`Comfortable`, `Calm`, `Moderate`, `Noisy`, `Overloaded`).
   - Output saved to `legacy/data/context_crowd_comfort.csv` (`context_crowd_comfort.csv`).
2. **Classifier Training (`legacy/scripts/train_synthetic.py`, originally `model/train.py`):**
   - Used `StandardScaler` + `OneHotEncoder` + `SMOTE` oversampling + `RandomForestClassifier(n_estimators=200)` via `imblearn.pipeline.Pipeline`.
   - Saved an 8.0 MB model (`saved_models/comfort_model_improved.pkl`, later moved to `legacy/models/` and deleted from Git index).
   - Had a hardcoded Windows path (`C:\Users\AARJU\OneDrive\Desktop\Projects\Crawd Predication\context_crowd_comfort.csv`) and missing `Cyclical Day_sin/Day_cos` alignment in the web app.
3. **Minimal Flask Web App (`legacy/app/app_flask.py`, originally `app/app.py`):**
   - Loaded `comfort_model_improved.pkl` directly in Flask.
   - Referenced `../templates` and `../static` (which did not even exist in commit `47c53e3`), had a `/compare` stub accepting raw numeric options, and printed feedback to stdout instead of saving to a database.

### Why the Legacy Design Was Replaced
The legacy prototype relied entirely on synthetic random numbers, had train/inference feature skew (`Day_sin`/`Day_cos` trained in `train.py` but omitted in `app.py`), lacked real crowd datasets, lacked computer vision, had no user accounts/persistence, and had no real frontend.

---

## 3. Evolution Into CrowdSense (Documented Phases 1–6 & Phase A)

### Phase 1: Real-World Data Ingestion & Reorganization
- **What changed:** Moved old prototype files into `legacy/`. Built reproducible ingestion pipelines for **Dublin City Centre Footfall Counters** (`src/data/footfall/ingest_dublin.py`) and **UCF-QNRF crowd images** (`src/data/crowd_vision/ingest_qnrf.py`, `density_map.py`).
- **Evidence:** `data/raw/footfall/dublin_footfall_2023.csv`, `2024.csv`, `2025.csv`, `dublin_counter_locations.csv`, `data/processed/footfall/dublin_footfall_hourly.parquet` (`a6c735b`), and `reports/footfall/eda_summary.json` (initial 2023–2024 EDA of `692,945` records, later expanded to `1,052,064` 2023–2025 records).

### Phase 2: Dual ML Engines & Independent Technical Audit
- **What changed:**
  - Built zero-leakage lag/rolling/cyclical feature pipeline (`src/features/footfall_features.py`) and chronological train/val/test trainer (`src/models/footfall/train.py`) comparing Persistence, Daily Naive, Weekly Naive, `HistGradientBoostingRegressor`, and `XGBRegressor`.
  - Built CSRNet PyTorch model (`src/models/crowd_vision/csrnet.py`), trainer (`train.py`), and Base64 heatmap predictor (`predict.py`).
  - Underwent an independent audit (`reports/phase2_audit_report.md`, dated Nov 4, 2026) which explicitly flagged Engine 1 (`XGBoost`) as **VERIFIED** and Engine 2 (`CSRNet`) as **PROTOTYPE** (trained on 4 synthetic calibration images due to CPU-only hardware).

### Phase 3: Personalized Comfort Intelligence & Audit
- **What changed:** Implemented `src/personalization/`: Pydantic profile schema with provenance (`profile_schema.py`), adaptive 6-question strategy (`question_strategy.py`), `MockLLMProvider` + `ConversationManager` (`conversation_manager.py`), deterministic rule engine (`comfort_engine.py`), `QuieterTimeRecommender` (`recommendations.py`), and `UserVisitFeedback` (`feedback_schema.py`).
- **Audit nuance verified in code:** `reports/phase3_audit_report.md` (Nov 4, 2026) documents a continuous normalized formula, whereas the actual implementation in `comfort_engine.py` uses transparent discrete density tiers and fixed comfort score tiers (`25` to `95`).

### Phase 4: FastAPI Backend & ML Service Integration
- **What changed:** Built `backend/app/` with 9 modular v1 routers, Pydantic v2 schemas, `ModelRegistry` singleton, standardized error envelopes (`RequestIDMiddleware`, global exception handlers), and 44+ API tests using in-memory repositories (`backend/app/repositories/memory.py`).
- **Evidence:** `reports/phase4_*.md` (file timestamps `Nov 5, 2026`).

### Phase 5: SQLAlchemy 2.0, Alembic & JWT Authentication
- **What changed:** Added 8 SQLAlchemy 2.0 ORM models (`backend/app/models/`), `001_initial_schema.py` Alembic migration, 7 PostgreSQL repository adapters (`backend/app/repositories/postgres/`), Argon2id password hashing + JWT access/refresh rotation with replay detection (`backend/app/core/security.py`, `services/auth_service.py`), and `docker-compose.yml` for PostgreSQL 16.
- **Verification note:** Because Docker/PostgreSQL was unavailable on the local Windows machine, Phase 5 acceptance audit (`reports/phase5_final_acceptance_audit.md`) documented offline Alembic SQL verification and SQLite in-memory tests, leaving live PostgreSQL execution (`verify_postgresql_live.py`) blocked.

### Phase 6: React 19 + TypeScript + Tailwind Frontend
- **What changed:** Built `frontend/` with Vite 8, React 19, TypeScript 7, Tailwind CSS 3, React Router 7 (12 routes), TanStack Query v5, Recharts, Zod + React Hook Form, Axios JWT interceptor, offline Mock Mode, and 11 Vitest tests.
- **Evidence:** `reports/phase6_*.md` and `frontend/src/`.

### Master Completion Audit & Phase A: Local Zero-Config Runtime (Nov 25, 2026)
- **Why Phase A was needed:** Defaulting `DATABASE_URL` to PostgreSQL caused the backend to crash locally without Docker.
- **What changed:** Modified `config.py`, `session.py`, `alembic/env.py`, `main.py`, `health.py`, `error_handling.py`, `common.py`, and added `test_database_config.py` and `verify_phaseA_local_runtime.py` so `APP_ENV=development` automatically initializes `crowdsense_dev.db` (SQLite) via Alembic on startup while strictly forbidding SQLite in `APP_ENV=production`.
- **Backup safety:** Four local `backup-*` branches were created at `88f7c58` on/around Nov 25 before consolidating.

### December 5, 2026 Working Tree Event (`10:26` – `10:28`)
- At `10:26:54`, commit `a6c735b` captured all 269 tracked files on `main`.
- At `~10:28`, 149 tracked files (`.env.example` through `frontend/src/pages/profile/ProfileManagementPage.tsx`) were removed from the working directory on disk, leaving `main` at `a6c735b` intact in `.git` while the working directory currently shows ` D` for those 149 files.
