# 17 — Complete Project Knowledge Base (Developer & AI Handover Bible)

This single document gives any incoming engineer or AI agent complete context to resume work immediately without re-scanning the entire project.

---

## 1. Identity, Repository & Immediate Working-Tree Context
- **Product:** **CrowdSense** — *"Know before you go. Go where you feel comfortable."* Personalized crowd-comfort intelligence combining Dublin pedestrian forecasting, prototype CSRNet vision counting, conversational onboarding, and deterministic comfort scoring.
- **Git State (`December 5, 2026`):**
  - Active branch: `main` at local commit `a6c735b` (`269` tracked files).
  - Backup branches at `88f7c58`: `backup-before-crowdsense-ai`, `backup-before-crowdsense-ai-2`, `backup-before-crowdsense-ai-20261125`, `backup-pre-crowdsense`.
  - Remotes: `origin` (`crowd-prediction-system.git` at `88f7c58`) and `crowdsense-ai` (`CrowdSense-AI.git` at `f443deb`).
  - **CRITICAL:** After commit `a6c735b`, `149` tracked files were deleted from the working directory (`.env.example` through `ProfileManagementPage.tsx`), leaving ` D` entries in `git status`. **First action before coding or running servers (with user permission): `git restore .`.**
  - Local untracked/ignored files still on disk: `crowdsense_dev.db` (152 KB SQLite DB), `frontend/.env`, `frontend/dist/`, `frontend/node_modules/`, `data/raw/`, `data/interim/`, `artifacts/crowd_vision/csrnet_checkpoint.pth` (`186.16 MB`, gitignored), `legacy/models/comfort_model_improved.pkl` (`7.65 MB`).

---

## 2. Architecture Invariants & Design Decisions (Do Not Break)
1. **Honest Measurement Separation (`src/personalization/comfort_engine.py`, `backend/app/services/`):**
   - Footfall forecasts measure **street corridor pedestrian flow/hour** (`dublin_counter_locations.csv` — 41 corridors, dataset ends `2025-12-31`).
   - Vision estimates measure **visible people in an uploaded image** (`PROTOTYPE`, calibration weights only).
   - Never label either as live room occupancy or real-time indoor decibels. When inputs are absent, return `INSUFFICIENT_DATA` honestly.
2. **Zero-Leakage Forecasting (`src/features/footfall_features.py`):**
   - All rolling stats use `grouped.shift(1)` before `.rolling(...)`; chronological splits are strictly Train (`2023–2024`), Val (`H1 2025`), Held-Out Test (`H2 2025`).
3. **Dual-Mode Database Safety (`backend/app/core/config.py`, `database/session.py`):**
   - `APP_ENV=development|test` defaults automatically to `sqlite:///<PROJECT_ROOT>/crowdsense_dev.db` and runs `alembic upgrade head` in `main.py` lifespan.
   - `APP_ENV=production` **strictly raises `ValueError`** if `DATABASE_URL` is missing, placeholder, or contains `sqlite`.
   - Always sanitize DB URLs (`sanitize_db_url()`, `settings.masked_database_url`) before logging or returning diagnostics.
4. **Refresh Token Replay Defense (`backend/app/services/auth_service.py`):**
   - Presenting an already-revoked refresh token JTI revokes **all** refresh tokens for that user immediately.
5. **Windows Sandbox `TestClient` Note:**
   - Under restricted Windows sandboxes, `starlette.testclient.TestClient` hangs in `anyio.from_thread.start_blocking_portal`. Use live HTTP probes, `AsyncClient`, or unsandboxed `pytest` execution when running API suites.

---

## 3. Exact Inventory of Known Issues Ready for Next Engineering Sprint

| Priority | Area | Exact File(s) | Summary of Fix Needed |
|---|---|---|---|
| **P0** | Disk state | Workspace root | Run `git restore .` (after user confirmation) to restore the 149 files committed in `a6c735b`. |
| **P0** | Live DB wiring | `endpoints/onboarding.py`, `profiles.py`, `feedback.py`, `services/{conversation,profile,feedback,comfort,recommendation}_service.py` | Inject `session: Session = Depends(get_db_session)` and instantiate `Postgres*Repository(session)` instead of `_default_*_repo` RAM singletons. |
| **P0** | Repo enum bug | `backend/app/repositories/postgres/profile_repository.py` | Replace non-existent `QueueTolerance.MODERATE_WAIT` fallback with `QueueTolerance.UNKNOWN`. |
| **P0** | FE↔BE contracts | `frontend/src/types/{destination,onboarding,vision,comfort,feedback,profile}.ts` + pages `DestinationExplorer`, `DestinationDetail`, `ConversationalOnboarding`, `CrowdVision`, `ComfortAssessment`, `History`, `ComfortGauge` | Align frontend DTO fields, status enums (`likely_comfortable`, `moderately_crowded`, `may_exceed_preference`, `insufficient_data`), feedback enums (`much_quieter`..`extremely_crowded`), `visit_timestamp`, heatmap data URI, and chain `/forecast/predict` before `/comfort/assess`. |
| **P1** | Packaging | `requirements.txt` | Add `argon2-cffi`, `PyJWT`, `psycopg[binary]`, `aiosqlite`, `ruff`. |
| **P1** | Multi-horizon & Charts | `src/models/footfall/train.py`, `predict.py`, `ForecastChart.tsx` | Save/load horizon-specific models (`h3/h6/h12/h24`) + matching quantiles; remove synthetic `0.72/0.85/0.94` chart ratios in `ForecastChart.tsx`. |
| **P2** | Security & Schema | `core/config.py`, `core/security.py`, `core/logging.py`, `models/user_profile.py` | Reject default `JWT_SECRET_KEY` in prod, audit `get_current_active_user` fallback, implement log redaction, add `optional_max_crowd_threshold` column migration, add rate limiting. |
| **P2** | Infra & QA | `backend/`, `frontend/`, `.github/workflows/`, Postgres 16 | Run `verify_postgresql_live.py` on live Postgres, add page/Playwright E2E tests, add Dockerfiles + CI workflow. |

---

## 4. Key Benchmarks & Reference Numbers (Verified From Source / Artifacts)
- **Footfall Dataset:** `1,052,064` hourly rows across `41` Dublin locations (`2023-01-01` to `2025-12-31`). Train `454,703`, Val `99,214`, Test `85,989` (for `h1`).
- **Engine 1 XGBoost Test Metrics (`artifacts/footfall/footfall_evaluation_metrics.json`):**
  - `1h`: MAE `138.28`, RMSE `327.83`, $R^2$ `0.8598`, WAPE `24.33%` (Persistence MAE `150.53`), `q10=-248.38`, `q90=+232.21`
  - `3h`: MAE `167.32`, $R^2$ `0.8223`, WAPE `29.43%`
  - `6h`: MAE `180.72`, $R^2$ `0.7786`, WAPE `31.77%`
  - `12h`: MAE `192.02`, $R^2$ `0.7358`, WAPE `33.77%`
  - `24h`: MAE `172.39`, $R^2$ `0.7468`, WAPE `30.39%`
- **Engine 2 CSRNet Metadata (`crowd_vision_metadata.json`):** `12` CPU calibration epochs (`100.57s`), `sample_count: 2`, `mae: 55.9` (`PROTOTYPE_CALIBRATION_ONLY`).
- **Pre-deletion Full Test Baseline (Dec 4, 2026):** `105/105` pytest, `11/11` vitest, `ruff` 0 errors, `oxlint` 0 errors, `tsc` 0 errors.
