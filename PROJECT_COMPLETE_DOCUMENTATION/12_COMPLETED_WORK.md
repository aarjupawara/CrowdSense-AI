# 12 — Completed Work

This document summarizes every verified engineering milestone achieved up to commit `a6c735b` (`December 5, 2026`), referencing the exact source files and outcomes.

---

## 1. Legacy Prototype Retirement & Clean Reorganization
- **What was done:** Replaced synthetic random-data modeling (`legacy/scripts/dataset_synthetic.py`, `train_synthetic.py`, `app_flask.py`) with modular `src/`, `backend/`, `frontend/`, `tests/`, and `reports/` packages. Deleted `saved_models/comfort_model_improved.pkl` from Git tracking.
- **Evidence:** Git commit `a6c735b`, `legacy/` directory.

---

## 2. Engine 1 — Real-World Dublin Footfall Forecasting (`src/` + `artifacts/footfall/`)
- **Data Ingestion (`src/data/footfall/ingest_dublin.py`):** Verified pipeline fetching Smart Dublin CSVs (2023–2025), resolving 41 unique corridors, melting directional/total streams into `dublin_footfall_hourly.parquet` (`1,052,064` records spanning `2023-01-01` to `2025-12-31`).
- **EDA (`footfall_eda.py`):** Generated 4 diagnostic plots and summary JSON in `reports/footfall/`.
- **Causal Feature Engineering (`footfall_features.py`):** Built 17 zero-leakage features (`10` cyclical calendar + `4` lag features + `3` shifted rolling features) and strict chronological splits (`Train: 2023–2024`, `Val: H1 2025`, `Test: H2 2025`).
- **Benchmarking & Uncertainty (`src/models/footfall/train.py`, `baselines.py`, `predict.py`):** Trained XGBoost and HistGradientBoosting across `1h, 3h, 6h, 12h, 24h`; saved champion `footfall_model.joblib` (`712.7 KB`) and `footfall_evaluation_metrics.json`. Outperformed persistence and seasonal naive baselines across all 5 horizons (1h test MAE `138.28` vs Persistence `150.53`, $R^2 = 0.8598$, WAPE `24.33%`) with empirical `q10`/`q90` intervals (`-248.38`, `+232.21`).

---

## 3. Engine 2 — Crowd Vision Architecture & Prototype Inference (`src/models/crowd_vision/`)
- **Density Map Pipeline (`src/data/crowd_vision/density_map.py`, `ingest_qnrf.py`):** Implemented fixed Gaussian & KNN geometry-adaptive density kernels preserving count conservation ($\sum D \approx N$), `.mat` coordinate loader, and PyTorch `UCFQNRFDataset`.
- **CSRNet Network & Service (`csrnet.py`, `train.py`, `predict.py`):** Implemented VGG-16 + dilated backend CSRNet, calibration training run (`12` epochs -> `csrnet_checkpoint.pth` + `crowd_vision_metadata.json`), and Base64 jet-colormap heatmap rendering. Explicitly classified `PROTOTYPE` across backend and UI.

---

## 4. Personalization & Deterministic Decision Engine (`src/personalization/`)
- **Profile Schema (`profile_schema.py`):** Typed Pydantic V2 `PersonalComfortProfile` tracking crowd, space, noise, queue, environment, time windows, activity overrides, provenance (`EXPLICIT_ANSWER`, `INFERRED_BY_LLM`, `USER_MANUAL_EDIT`), and `unknown_fields`.
- **Conversational Flow (`question_strategy.py`, `conversation_manager.py`):** Adaptive 6-question onboarding (`Q1`–`Q6`), local `MockLLMProvider` keyword extractor, honest `"skip"` support, and summary compiler.
- **Decision & Recommendations (`comfort_engine.py`, `recommendations.py`, `feedback_schema.py`):** Deterministic `PersonalizedComfortEngine` producing persona-differentiated scores (`25–95`), explainable reasons, unavailable factor disclosure, and `QuieterTimeRecommender` forward window ranking.

---

## 5. Production-Structured FastAPI Backend (`backend/`)
- **37 Registered Routes (`api.py`, `main.py`):** 9 modular API v1 routers + root endpoints covering Auth, Health/Readiness, Forecast, Vision, Onboarding, Profiles, Comfort/Quieter-Times, Feedback, and Destinations.
- **Security (`core/security.py`, `services/auth_service.py`):** Argon2id password hashing, HS256 access/refresh JWTs, SHA-256 hashed refresh tokens, atomic rotation, and automatic revocation of all user tokens upon replay detection.
- **Middleware (`request_id.py`, `error_handling.py`):** `X-Request-ID` tracing and unified `{ "error": { code, message, request_id, details } }` envelope across domain, validation (`422`), HTTP, and DB (`503`) errors.

---

## 6. SQLAlchemy 2.0 ORM, Alembic & Phase A Zero-Config Local Runtime
- **8 ORM Models + Initial Migration (`backend/app/models/*`, `001_initial_schema.py`):** Modeled all domain entities with cascading deletes, unique indexes, and dialect-portable `JSONBType` / `Uuid`.
- **7 Repository Adapters (`backend/app/repositories/postgres/`):** Built SQLAlchemy repository implementations and verified round-trip persistence via `test_database_repositories.py` and `test_persistence_restart.py`.
- **Phase A Local Runtime Completion (`config.py`, `session.py`, `main.py`, `health.py`):**
  - Defaulted `development`/`test` to SQLite `crowdsense_dev.db` with `check_same_thread=False` and `PRAGMA foreign_keys=ON`.
  - Blocked SQLite / missing URLs strictly when `APP_ENV=production`.
  - Auto-applied Alembic migrations on SQLite startup and added live `SELECT 1` DB probing to `/ready` and `/api/v1/system/status` with credential masking.

---

## 7. React 19 + TypeScript + Tailwind SPA (`frontend/`)
- **UI & Routing (`AppRoutes.tsx`, `components/`, `pages/`):** Built 12 route views (`LandingPage`, `LoginPage`, `RegisterPage`, `PersonalizedDashboardPage`, `ConversationalOnboardingPage`, `DestinationExplorerPage`, `DestinationDetailPage`, `ComfortAssessmentPage`, `CrowdVisionPage`, `ProfileManagementPage`, `HistoryPage`, `SettingsPage`), `ComfortGauge` SVG ring, `ForecastChart` Recharts visualization, and `ProtectedRoute`/`PublicOnlyRoute` guards.
- **Client State (`AuthContext.tsx`, `MockModeContext.tsx`, `client.ts`):** Implemented token storage, automatic `401` refresh queue, TanStack Query caching, and standalone Mock Mode simulation.
