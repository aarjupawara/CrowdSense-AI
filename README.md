# CrowdSense AI — Your Personal Crowd Comfort Assistant

> **"Know before you go. Go where you feel comfortable."**

CrowdSense AI is a personalized crowd-comfort intelligence platform that combines **real-world pedestrian footfall forecasting**, **prototype computer vision crowd counting**, and **deterministic sensory-preference matching** inside a FastAPI + React + TypeScript full-stack application.

---

## 1. Project Overview

Most crowd apps only report raw pedestrian numbers (*"busy"* or *"quiet"*). Two people standing in the exact same crowd experience it completely differently: someone who needs physical walking space and quiet surroundings may feel overwhelmed, while someone who enjoys bustling city markets feels energized.

CrowdSense separates **objective crowd estimates** from **subjective user comfort preferences** and answers:

> *"Given expected crowd conditions at this destination and my personal sensory preferences, is visiting right now likely to feel comfortable for me — and if not, when is a calmer time to visit?"*

---

## 2. Problem Statement & Motivation

### Problem Statement
Generic occupancy indicators ignore individual differences in crowd tolerance, physical buffer needs, noise sensitivity, queue patience, and activity context (e.g., wanting a quiet café vs. tolerating a busy street market). Furthermore, legacy prototypes often mix synthetic datasets with unverified predictions without explaining limitations or missing sensory factors.

### Motivation
CrowdSense evolved from an initial synthetic Flask/RandomForest classifier (`legacy/`) into an engineering-focused platform built around:
- **Real open urban telemetry:** Official Dublin City Council pedestrian counters (2023–2025, `1,052,064` hourly records).
- **Strict causal validation:** Zero-leakage lag/rolling features and chronological splits (`Train: 2023–2024`, `Val: H1 2025`, `Test: H2 2025`).
- **Honest AI boundaries:** Explicit separation between historical street-flow forecasts, prototype image-frame counts, and missing real-time factors (e.g., indoor room occupancy or decibel levels).

---

## 3. Key Features

- **Multi-Horizon Footfall Forecasting (`src/models/footfall/`):** Predicts hourly pedestrian corridor flow (`1h, 3h, 6h, 12h, 24h`) with empirical 80% prediction intervals (`q10` / `q90`).
- **Prototype Crowd Vision Estimator (`src/models/crowd_vision/`):** PyTorch CSRNet model estimating visible people in uploaded images and rendering Base64 density heatmaps (`PROTOTYPE` calibration status).
- **Conversational Comfort Onboarding (`src/personalization/`):** Multi-turn dialogue collecting crowd, space, noise, queue, activity, and timing preferences with explicit `skip` tracking.
- **Deterministic Comfort Scoring & Quieter Times:** Explainable `0–100` preference match score with reasons, unavailable factor disclosures, and forward calmer visiting windows.
- **User Accounts & Security (`backend/`):** Registration, login, Argon2id password hashing, HS256 JWT access tokens, refresh token rotation with replay attack revocation, and account deletion.
- **React 19 + TypeScript Dashboard (`frontend/`):** 12 routes, SVG comfort gauge, Recharts forecast chart, corridor explorer, bookmarks, history, and offline Mock Mode toggle.

---

## 4. System Architecture

```mermaid
flowchart TD
    USER["User Browser"] --> FE["React 19 + TypeScript SPA (:5173)\n12 Routes | TanStack Query | Axios JWT"]
    FE -->|"REST JSON + Bearer JWT\n(or Offline Mock Mode)"| API["FastAPI Backend (:8000 /api/v1)\n34 v1 Routes + 3 Root Routes"]
    API --> AUTH["AuthService\nArgon2id + JWT Rotation"]
    API --> REG["ModelRegistry (Lazy Load)"]
    API --> PERS["Personalization Engine\nOnboarding | Comfort | Quieter Times"]
    REG --> XGB["Engine 1: XGBoost Forecaster\n(footfall_model.joblib)"]
    REG --> CSR["Engine 2: CSRNet CNN\n(csrnet_checkpoint.pth - Prototype)"]
    AUTH --> DB[("SQLite crowdsense_dev.db (Dev Auto-Migrate)\nPostgreSQL 16 (Prod Required)")]
    API -->|"Saved Destinations & Comfort History"| DB
    PERS -.->|"Onboarding, Profiles & Feedback\ncurrently wired to memory.py (see Limitations)"| RAM[("In-Memory Repos (RAM)")]
```

### Architecture Summary
1. **ML & Personalization Core (`src/`):** Framework-independent Python modules for ETL, causal feature engineering, XGBoost/CSRNet training & inference, and deterministic comfort logic.
2. **Backend (`backend/app/`):** Layered FastAPI architecture (`api/v1/endpoints` -> `services` -> `repositories` -> `models`), global error envelope middleware, and `RequestIDMiddleware`.
3. **Database (`backend/app/database/`, `backend/alembic/`):** SQLAlchemy 2.0 ORM with 8 tables and Alembic migration `001_initial_schema.py`. Zero-config SQLite fallback in development; SQLite strictly rejected when `APP_ENV=production`.
4. **Frontend (`frontend/src/`):** Vite 8 SPA with route guards (`ProtectedRoute`, `PublicOnlyRoute`), Axios `401` token-refresh queue, and `MockModeContext`.

---

## 5. Technology Stack

| Layer | Technologies Used |
|---|---|
| **ML & Data** | Python 3.12, `xgboost`, `scikit-learn`, `pandas`, `numpy`, `scipy`, `joblib` |
| **Computer Vision** | `torch`, `torchvision` (VGG-16 + Dilated Conv CSRNet), `Pillow`, `matplotlib` |
| **Backend API** | `FastAPI`, `uvicorn`, `Pydantic v2`, `pydantic-settings`, `python-multipart` |
| **Security & Auth** | `argon2-cffi` (Argon2id hashing), `PyJWT` (HS256 access/refresh JWTs), SHA-256 token hashing |
| **Database** | `SQLAlchemy 2.0`, `Alembic`, SQLite (dev fallback), PostgreSQL 16 + `psycopg` (prod config) |
| **Frontend** | `React 19`, `TypeScript 7`, `Vite 8`, `Tailwind CSS 3`, `React Router 7`, `TanStack Query v5`, `Axios`, `Recharts`, `React Hook Form` + `Zod`, `Lucide React` |
| **QA & Tooling** | `pytest`, `vitest`, Testing Library, `ruff`, `oxlint`, Docker Compose (Postgres service) |

---

## 6. AI/ML Modules Explained

### A. Engine 1 — Pedestrian Footfall Forecasting (`src/models/footfall/`)
- **What it predicts:** Hourly total bi-directional pedestrian counts across **41 Dublin City Centre sensor corridors** (e.g., *Grafton st/Monsoon*, *O'Connell St*, *Liffey st/Halfpenny Bridge*).
- **Features (`src/features/footfall_features.py`):** 17 causal features — calendar (`hour`, `day_of_week`, `month`, `is_weekend`), cyclical sin/cos encodings (`6`), strictly past lags (`lag_1h`, `lag_2h`, `lag_24h`, `lag_168h`), and shifted rolling stats (`shift(1).rolling(6/24)`).
- **Chronological Evaluation (`artifacts/footfall/footfall_evaluation_metrics.json`):**
  - Train: Jan 2023 – Dec 2024 (`454,703` samples at 1h)
  - Validation: Jan – Jun 2025 (`99,214` samples)
  - Held-Out Test: Jul – Dec 2025 (`85,989` samples)
  - **1h Test Metrics (XGBoost):** MAE = `138.28`, RMSE = `327.83`, $R^2$ = `0.8598`, WAPE = `24.33%` (beats Persistence MAE `150.53` and Weekly Naive `220.60`), residual quantiles `q10 = -248.38`, `q90 = +232.21`.
  - **3h / 6h / 12h / 24h Test MAE:** `167.32` / `180.72` / `192.02` / `172.39`.
- **Important Limitations:**
  - Dataset ends **December 31, 2025** — predictions are not real-time live telemetry.
  - `src/models/footfall/train.py` trains all 5 horizons but saves only the 1h artifact (`footfall_model.joblib`), so `predict.py` reuses the 1h model and `h1` quantiles when computing 3h–24h requests.

### B. Engine 2 — CSRNet Crowd Vision (`src/models/crowd_vision/`)
- **How CSRNet works:** Uses the first 10 convolutional layers of **VGG-16** (`features[:23]`, downsampling spatial size by $8\times$) followed by **6 dilated convolutional layers** (`dilation=2`) to enlarge the receptive field without losing spatial resolution, and a `1x1` conv layer outputting a continuous 2D crowd density map whose integral equals the estimated visible headcount.
- **Ground-Truth Density Maps (`src/data/crowd_vision/density_map.py`):** Converts `(x, y)` dot annotations using 2D Gaussian kernels (fixed bandwidth or KNN geometry-adaptive) normalized so $\sum D(x,y) \approx N$.
- **Audit Status (`PROTOTYPE`):** `artifacts/crowd_vision/csrnet_checkpoint.pth` (`186.16 MB`, gitignored) was trained on **CPU for 12 epochs using 4 synthetic calibration images** (test `sample_count: 2`, `mae: 55.9`). Full UCF-QNRF (`4.55 GB`, `1,535` images) GPU training has **not** been executed.

### C. Engine 3 — Personalization & Comfort Engine (`src/personalization/`)
- **Deterministic Decision Engine (Not Black-Box ML):** `PersonalizedComfortEngine.assess_destination_comfort()` compares forecasted pedestrian flow (`<500`, `500–1499`, `1500–3499`, `>=3500`) and visual counts (`<20`, `20–59`, `60–139`, `>=140`) against the user's overall or activity-specific tolerance, subtracts `20` points for `NEEDS_LARGE_BUFFER` under busy crowds, returns fixed tiered scores (`25` to `95`), and explicitly lists unmeasured factors (`realtime_acoustic_decibels`, `physical_queue_length`).
- **Onboarding Dialogue:** Uses a deterministic keyword parser (`MockLLMProvider`) across 6 structured questions; live LLM APIs (`LLM_API_KEY`) are not implemented yet.
- **Quieter-Time Suggestions:** `QuieterTimeRecommender` evaluates forward horizons via `FootfallPredictor` + `PersonalizedComfortEngine` and ranks calmer times.

---

## 7. Datasets & Sources

- **Dublin Pedestrian Footfall:** Smart Dublin / Dublin City Council via [data.gov.ie](https://data.gov.ie/dataset/dublin-city-centre-footfall-counters) (**CC-BY 4.0**), ingested via `src/data/footfall/ingest_dublin.py` into `1,052,064` hourly rows across 41 total-flow channels (`2023-01-01` to `2025-12-31`).
- **Crowd Vision Dataset:** `src/data/crowd_vision/ingest_qnrf.py` provides a PyTorch `UCFQNRFDataset` loader and `create_synthetic_calibration_sample()`; sample calibration images reside locally in `data/interim/crowd_images/sample_qnrf/` (gitignored).

---

## 8. Database Design (`backend/app/models/`, `backend/alembic/`)

8 relational tables defined in SQLAlchemy 2.0 and `001_initial_schema.py`:
- `users`, `refresh_tokens`, `user_profiles`, `conversations`, `conversation_messages`, `visit_feedback`, `saved_destinations`, `comfort_assessments`.
- **Dual-Mode Policy:** In `development`/`test`, unset `DATABASE_URL` defaults to `sqlite:///./crowdsense_dev.db` and Alembic auto-migrates on startup (`PRAGMA foreign_keys=ON`). In `APP_ENV=production`, SQLite or missing URLs raise `ValueError`.
- **Verification Note:** SQLite tests and offline Alembic DDL generation pass; **live PostgreSQL 16 integration (`verify_postgresql_live.py`) has NOT been verified yet** because Docker/PostgreSQL is not installed on the current host.

---

## 9. Repository Folder Structure

```text
Crawd Predication/
├── src/                      # ML pipelines, feature engineering, CSRNet, personalization engine
├── backend/                  # FastAPI routers, services, ORM models, repositories, Alembic, tests
├── frontend/                 # React 19 + TypeScript + Vite SPA (12 views, components, services)
├── artifacts/                # XGBoost joblib artifact & CSRNet calibration checkpoint (.pth ignored)
├── data/                     # Dublin raw CSVs (ignored), processed parquet, sample QNRF (ignored)
├── docs/                     # Interview preparation guide (docs/INTERVIEW_PREPARATION.md)
├── reports/                  # Engineering audit reports, completion roadmap, EDA plots/JSONs
├── legacy/                   # Archived July 2026 Flask + synthetic RandomForest prototype
├── tests/                    # Core ML, ingestion, and personalization unit tests (24 tests)
├── docker-compose.yml        # PostgreSQL 16 container config
├── pyproject.toml            # Pytest & Ruff config
└── requirements.txt          # Core Python dependencies
```

---

## 10. Installation & Running Locally

> [!WARNING]
> **If `backend/`, `artifacts/footfall/`, or `frontend/package.json` are missing on disk** (for example after the Dec 5 working-tree deletion), check `git status` and restore committed files first:
> ```powershell
> git restore .
> ```

### 1. Prerequisites
- Python **3.12+**
- Node.js **20+** & npm **10+** *(verified with Node v24.12.0, npm 11.6.2)*
- *(Optional for Postgres mode)* Docker Desktop or PostgreSQL 16

### 2. Install Dependencies
```powershell
# Core ML, Backend, Auth & DB runtime dependencies
python -m pip install -r requirements.txt

# Optional development & linting tools (ruff)
python -m pip install -r requirements-dev.txt

# Frontend npm dependencies
npm --prefix frontend install
```

### 3. Configure Environment Variables
```powershell
# Backend (optional in dev; defaults to SQLite crowdsense_dev.db)
Copy-Item .env.example .env

# Frontend (required for API base URL & live/mock mode toggle)
Copy-Item frontend/.env.example frontend/.env
```
Key variables in `.env.example`: `APP_ENV=development`, `DATABASE_URL=sqlite:///./crowdsense_dev.db`, `JWT_SECRET_KEY`, `CORS_ORIGINS`, `LLM_PROVIDER=mock`.  
Key variables in `frontend/.env.example`: `VITE_API_BASE_URL=http://localhost:8000/api/v1`, `VITE_ENABLE_MOCK_MODE=false`.

### 4. Database Setup
- **Local SQLite (Default):** Starts and auto-runs Alembic `upgrade head` into `crowdsense_dev.db` when FastAPI launches.
- **PostgreSQL 16 via Docker *(Requires Verification on a host with Docker)*:**
  ```powershell
  docker compose up -d db
  $env:DATABASE_URL="postgresql+psycopg://crowdsense_user:change_me@localhost:5432/crowdsense"
  python -m alembic -c backend/alembic.ini upgrade head
  ```

### 5. Run Backend & Frontend
```powershell
# Terminal 1 — FastAPI Backend (http://127.0.0.1:8000)
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — React + Vite Frontend (http://localhost:5173)
npm --prefix frontend run dev
```
- Swagger UI: `http://127.0.0.1:8000/docs` | Health: `/health` | Readiness: `/ready`

---

## 11. Key API Endpoints (`/api/v1`)

| Group | Endpoints | Notes |
|---|---|---|
| **Health** | `GET /health`, `GET /ready`, `GET /api/v1/system/status` | `/ready` runs `SELECT 1` DB check + model check |
| **Auth** | `POST /auth/register`, `/login`, `/refresh`, `/logout`; `GET/PATCH/DELETE /auth/me` | DB-backed (`users`, `refresh_tokens`) |
| **Destinations** | `GET /destinations`, `/destinations/search?q=`, `/destinations/{id}`; `POST/GET/DELETE /destinations/saved` | Bookmarks DB-backed (`saved_destinations`) |
| **Forecast** | `GET /forecast/locations`, `/forecast/model-status`; `POST /forecast/predict` | XGBoost inference (`recent_counts` required) |
| **Vision** | `POST /vision/estimate`, `GET /vision/model-status` | Multipart image upload; `PROTOTYPE` CSRNet |
| **Comfort** | `POST /comfort/assess`, `GET /comfort/history`, `POST /comfort/quieter-times` | Assessment history saved to `comfort_assessments` |
| **Onboarding** | `POST /onboarding/start`, `/chat`, `/{id}/complete`; `GET /onboarding/{id}` | Currently RAM-backed (`memory.py`) |
| **Profiles** | `GET/PUT/PATCH /profiles/{user_id}`, `GET /profiles/{user_id}/summary` | Currently RAM-backed (`memory.py`) |
| **Feedback** | `POST /feedback/submit`, `GET /feedback/history/{user_id}` | Currently RAM-backed (`memory.py`) |

---

## 12. Model Training & Testing Commands

```powershell
# Offline data & training pipelines (requires raw/processed datasets)
python -m src.data.footfall.ingest_dublin
python -m src.data.footfall.footfall_eda
python -m src.models.footfall.train
python -m src.models.crowd_vision.train

# Verification & tests (run after restoring full working tree)
python -m pytest
python -m ruff check src/ backend/ tests/
npm --prefix frontend test -- --run
npm --prefix frontend run lint
npx --prefix frontend tsc -p frontend/tsconfig.app.json --noEmit
npm --prefix frontend run build
```

---

- [x] **Documentation & Deep Architecture Guides:**
  - [Architecture Overview](docs/ARCHITECTURE.md) | [Dataset & Provenance](docs/DATASET.md) | [Model Methodology](docs/MODEL_METHODOLOGY.md)
  - [Evaluation & Benchmarks](docs/EVALUATION.md) | [Reproducibility & Git LFS Restore](docs/REPRODUCIBILITY.md) | [Technical Decisions](docs/TECHNICAL_DECISIONS.md)
  - [Interview Master Study Guide](docs/INTERVIEW_MASTER_STUDY_GUIDE.md) | [Backup Manifest CSV](BACKUP_MANIFEST.csv)

---

## 13. Visualizations & Screenshots

### Forecast & Data Analysis Charts (Generated From Actual Dublin Data)
![Dublin Pedestrian Forecast vs Actual](reports/footfall/forecast_actual_vs_pred.png)

<details>
<summary>View Additional Exploratory Data & Seasonality Charts</summary>

| Average Hourly Profile (2023–2024) | Monthly Seasonality | Top Corridors Volume |
|---|---|---|
| ![Hourly Profile](reports/footfall/hourly_footfall_profile.png) | ![Monthly Seasonality](reports/footfall/monthly_seasonality.png) | ![Top Corridors](reports/footfall/top_locations_volume.png) |

</details>

*Live browser UI screenshots have not been captured/committed yet; visual verification awaits completing the 6 frontend↔backend DTO alignment fixes documented in [FINAL_REMAINING_TASKS.md](reports/FINAL_REMAINING_TASKS.md).*

---

## 13B. Complete Project Restoration From GitHub & Git LFS

Large datasets and trained model artifacts (`*.pth`, `*.pkl`, `*.joblib`, `*.parquet`, `~197.65 MB` total) are stored cleanly via **Git LFS** in [`CrowdSense-AI`](https://github.com/aarjupawara/CrowdSense-AI.git) alongside raw CC-BY 4.0 Dublin CSVs (`data/raw/footfall/`) and synthetic calibration samples (`data/interim/crowd_images/sample_qnrf/`).

```powershell
# 1. Install Git LFS (required once per machine before cloning)
git lfs install

# 2. Clone complete repository including Git LFS binaries
git clone https://github.com/aarjupawara/CrowdSense-AI.git
cd CrowdSense-AI
git lfs pull

# 3. Verify SHA-256 integrity of every backed-up file against BACKUP_MANIFEST.csv
python -c "import csv, hashlib, pathlib; bad=[r['relative_path'] for r in csv.DictReader(open('BACKUP_MANIFEST.csv')) if hashlib.sha256(pathlib.Path(r['relative_path']).read_bytes()).hexdigest()!=r['sha256_checksum']]; print('MISMATCHES:', len(bad), bad)"
```

---

## 14. Known Limitations & Honest Status

1. **Live Frontend ↔ Backend Schema Mismatches:** UI pages (`Explore`, `DestinationDetail`, `Onboarding`, `CrowdVision`, `ComfortAssessment`, `History`, `Profile`) match `frontend/src/services/mockData.ts` rather than live FastAPI JSON shapes (e.g., `corridor_type` missing on `/destinations`, `estimated_head_count` vs `estimated_people_count`, `VisitFeedback` missing `visit_timestamp` + wrong enums). Live UI flows require aligning these DTOs before production use.
2. **Partial Database Wiring:** `auth`, `/destinations/saved`, and `/comfort/history` persist to SQLite/PostgreSQL, whereas `/onboarding`, `/profiles`, and `/feedback` endpoints still read/write in-memory dictionaries (`memory.py`).
3. **PostgreSQL Unverified Live:** All DB tests ran against SQLite; live PostgreSQL 16 verification (`verify_postgresql_live.py`) is pending a Postgres server.
4. **CSRNet Prototype Only:** Trained for 12 epochs on 4 synthetic calibration images (`mae: 55.9`); requires GPU compute on full UCF-QNRF for benchmark accuracy.
5. **Historical Dataset Boundary:** Footfall data ends `2025-12-31`, `ForecastChart.tsx` draws synthetic `T-3h..T-1h` points, and `predict.py` uses the 1h XGBoost artifact across 3h–24h horizons.

---

## 15. Future Improvements & Security Notes

- **Next Priorities:** Wire `PostgresConversationRepository`, `PostgresProfileRepository` (fixing `QueueTolerance.MODERATE_WAIT` fallback), and `PostgresFeedbackRepository` into endpoints; align frontend DTOs with FastAPI responses; run live E2E browser tests; add Dockerfiles + GitHub Actions CI.
- **Security Notes:** Never commit `.env` or `crowdsense_dev.db`; always replace default `JWT_SECRET_KEY` and `POSTGRES_PASSWORD=change_me` in production; add production secret enforcement (`config.py`), `require_authenticated_user` across all private endpoints, log redaction (`logging.py`), and rate limiting (`slowapi`).

---

## 16. License & Data Attribution

- **Source Code License:** No `LICENSE` file is currently selected or committed in the repository root. *(All rights remain reserved by the author until a license such as MIT or Apache-2.0 is explicitly added.)*
- **Data Attribution:** Dublin City Centre pedestrian footfall datasets are published by **Smart Dublin / Dublin City Council** under the **Creative Commons Attribution 4.0 International (CC-BY 4.0)** license.
