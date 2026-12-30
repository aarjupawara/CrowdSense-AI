# CrowdSense AI — System Architecture

## 1. Architectural Overview

CrowdSense AI separates **framework-agnostic ML & personalization logic (`src/`)** from **HTTP delivery & persistence (`backend/`)** and the **single-page React UI (`frontend/`)**.

```mermaid
flowchart TD
    Browser["User Browser (React 19 + TypeScript SPA)"] -->|Axios + Bearer JWT| API["FastAPI App (backend/app/main.py)"]
    API --> MW["CORS + RequestIDMiddleware + Error Envelope"]
    MW --> Routers["9 v1 Routers (/api/v1/*) + /health + /ready"]
    Routers --> Services["Service Layer (backend/app/services/)"]
    Services --> Engines["Core AI & Decision Logic (src/)"]
    Engines --> Footfall["XGBoost Forecaster (src/models/footfall/)"]
    Engines --> Vision["CSRNet Prototype CNN (src/models/crowd_vision/)"]
    Engines --> Comfort["Deterministic Comfort Engine (src/personalization/)"]
    Services --> Repos["Repository Layer (postgres/ vs memory.py)"]
    Repos --> DB[("SQLite Dev (crowdsense_dev.db)\nPostgreSQL 16 (Prod Required)")]
```

---

## 2. End-to-End Data Flow

```mermaid
flowchart LR
    RawCSV["Smart Dublin CSVs 2023-2025"] --> Ingest["ingest_dublin.py"]
    Ingest --> Parquet["dublin_footfall_hourly.parquet (1,052,064 rows)"]
    Parquet --> Features["footfall_features.py (17 Causal Features)"]
    Features --> Train["train.py (2023-24 Train / H1-25 Val / H2-25 Test)"]
    Train --> Model["footfall_model.joblib + multi_horizon_metrics.json"]
    Model --> Registry["FastAPI ModelRegistry -> /forecast/predict"]
    Registry --> Comfort["PersonalizedComfortEngine -> /comfort/assess"]
    Comfort --> UI["React Dashboard & ForecastChart"]
```

---

## 3. Application Layers

### A. Core ML & Personalization (`src/`)
- `src/data/`: Ingestion & normalization for Smart Dublin hourly counters (`ingest_dublin.py`) plus UCF-QNRF `.mat` density map generators (`density_map.py`, `ingest_qnrf.py`).
- `src/features/`: Zero-leakage calendar, cyclical, lag, and shifted rolling statistics (`footfall_features.py`).
- `src/models/`: Offline training benchmarks and CPU/GPU runtime predictors (`FootfallPredictor`, `CSRNet`, `CrowdVisionPredictor`).
- `src/personalization/`: 6-dimension `PersonalComfortProfile`, Q1–Q6 `QuestionStrategy`, deterministic keyword extractor (`MockLLMProvider`), `PersonalizedComfortEngine`, and `QuieterTimeRecommender`.

### B. FastAPI Backend (`backend/app/`)
- **Entry & Lifecycle (`main.py`):** Configures CORS, `RequestIDMiddleware` (`X-Request-ID`), standardized exception envelopes (`middleware/error_handling.py`), `/health`, `/ready` (`SELECT 1` probe), and SQLite Alembic auto-upgrade on startup.
- **Routers (`api/v1/endpoints/`):** `auth`, `health`, `forecast`, `vision`, `onboarding`, `profiles`, `comfort`, `feedback`, `destinations` (34 v1 routes + 3 root routes).
- **Security (`core/security.py`):** Argon2id password hashing (`argon2-cffi`), `15m` HS256 access tokens, `7d` SHA-256 hashed refresh tokens with rotation & replay-attack revocation, and `verify_user_ownership()`.
- **Database (`models/`, `repositories/`):** 8 SQLAlchemy 2.0 ORM tables managed by Alembic `001_initial_schema.py`. Auth, saved destinations, and comfort assessment history persist to SQLite/Postgres; `onboarding`, `profiles`, and `feedback` endpoints currently use `InMemory*Repository` singletons (`memory.py`) in live HTTP runs and require DB dependency wiring.

### C. Frontend SPA (`frontend/src/`)
- **12 Routes (`routes/AppRoutes.tsx`):** Public landing, login, and register routes (`PublicOnlyRoute`) plus 9 protected dashboard views (`ProtectedRoute`).
- **API Client (`services/client.ts`):** Injects Bearer JWTs, manages a single-flight `401` refresh queue (`isRefreshing` + `failedQueue[]`), and supports an explicit Mock Mode toggle (`MockModeContext.tsx`).
- **Current Integration Caveat:** Live UI↔Backend testing caught 6 DTO/enum mismatches across `Explore`, `Detail`, `Onboarding`, `Vision`, `Comfort`, `Feedback`, and `Profile` when `VITE_ENABLE_MOCK_MODE=false`.
