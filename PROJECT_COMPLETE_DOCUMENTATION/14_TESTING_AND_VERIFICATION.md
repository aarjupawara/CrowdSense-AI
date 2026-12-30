# 14 — Testing and Verification Report

This report strictly separates **what ran cleanly on the full codebase (Dec 4, 2026)** from **what passes right now on the partially deleted working tree (Dec 5, 2026)** so no pass claim is ever overstated.

---

## 1. Summary of Observed Test Runs

### Run A: Current Working Tree Verification (December 5, 2026 — Live Disk State)
Because 149 tracked files (`backend/`, `artifacts/footfall/*`, `data/processed/*`, `frontend/package.json`) were missing from the working tree on Dec 5:
- **Command:** `python -m pytest tests/ -v`
  - **Result:** **20 passed, 4 failed** (`24` collected in `39.59s`).
  - **Why those 4 failed:** Strictly `AssertionError` / `FileNotFoundError` because `dublin_footfall_hourly.parquet` and `footfall_model.joblib` were among the 149 deleted disk files:
    - `FAILED tests/test_data_ingestion.py::TestFootfallDataIngestion::test_processed_footfall_dataset`
    - `FAILED tests/test_ml_engines.py::TestFootfallForecastingEngine::test_footfall_predictor_service_multi_horizon`
    - `FAILED tests/test_ml_engines.py::TestFootfallForecastingEngine::test_missing_recent_readings_error`
    - `FAILED tests/test_personalization.py::TestRecommendationsAndFeedback::test_quieter_time_recommendation`
- **Command:** `python -m ruff check src/ tests/`
  - **Result:** **All checks passed!** (0 errors on remaining files).

### Run B: Full Codebase Verification (December 4, 2026 — Prior to Dec 5 Disk Deletion, Same Source as Commit `a6c735b`)
When all 269 tracked files were present on disk:

| Suite / Tool | Command Executed | Result | Notes |
|---|---|---|---|
| **Full Python Suite** | `python -m pytest -q` *(outside restricted sandbox for Windows `TestClient` `anyio` portal IPC)* | **105 passed / 105 collected** (`0` failed) | `24` in `tests/` + `81` across 15 files in `backend/tests/`. Deprecation warnings only (`CallSpec2`, `starlette.testclient`, `HTTP_422_UNPROCESSABLE_ENTITY`, `alembic path_separator`). |
| **Python Linter** | `python -m ruff check src/ backend/ tests/` | **All checks passed!** (`0` errors) | — |
| **Frontend Unit Tests** | `npm --prefix frontend test -- --run` | **11 passed** (4 files, `11.09s`) | `Badge.test.tsx` (2), `ComfortGauge.test.tsx` (3), `Button.test.tsx` (4), `client.test.ts` (2). |
| **Frontend Linter** | `npm --prefix frontend run lint` (`oxlint`) | **0 errors, 5 warnings** (`63` files, `97ms`) | React Compiler `set-state-in-effect` & `only-export-components` warnings. |
| **TypeScript Typecheck** | `npx --prefix frontend tsc -p frontend/tsconfig.app.json --noEmit` | **0 errors** | Strictly validates `frontend/src` (excludes `src/tests`). |
| **Phase A Standalone Audit** | `python backend/tests/verify_phaseA_local_runtime.py` *(Nov 25, 2026)* | **PASSED (100%)** | Tested dev SQLite default, prod SQLite rejection, password masking, Alembic startup, `/health`, `/ready`, full 11-step auth lifecycle, and 2-stage restart persistence against `crowdsense_dev.db`. |

---

## 2. Inventory of Existing Test Files (`22` Python Files + `4` Frontend Files)

- **Core ML & Personalization (`tests/`):** `test_data_ingestion.py` (6), `test_ml_engines.py` (9), `test_personalization.py` (9).
- **Backend API & Integration (`backend/tests/` — in `a6c735b`):**
  - Fixtures: `conftest.py` (uses `sqlite:///:memory:` + `StaticPool` + mock ML predictors injected into `ModelRegistry`).
  - API Suites: `test_auth_api.py` (11), `test_health.py` (4), `test_database_config.py` (7), `test_database_migrations.py`, `test_database_repositories.py`, `test_persistence_restart.py` (4), `test_cross_user_authorization.py`, `test_error_handling.py`, `test_comfort_api.py`, `test_destinations_api.py`, `test_feedback_api.py`, `test_forecast_api.py`, `test_onboarding_api.py`, `test_profile_api.py`, `test_recommendations_api.py`, `test_vision_api.py`.
  - Standalone Scripts: `verify_phaseA_local_runtime.py`, `verify_postgresql_live.py`.
- **Frontend (`frontend/src/tests/`):** `Badge.test.tsx`, `Button.test.tsx`, `ComfortGauge.test.tsx`, `client.test.ts`.

---

## 3. What Has NOT Been Tested or Is Blocked

1. **Live PostgreSQL 16 Persistence (`verify_postgresql_live.py`):** **Blocked locally** (no Docker/Postgres running). Native Postgres UUID, JSONB, pooling, and concurrent writes have never run against an actual Postgres instance.
2. **Real Live Frontend ↔ Backend Browser Integration:** **Not tested end-to-end.** Because backend tests use mocked predictors / API payloads and frontend pages were built against `mockData.ts`, no Playwright/Selenium/live-browser pass verified all 12 React pages against the live Uvicorn server (`VITE_ENABLE_MOCK_MODE=false`) — which is how the 6 API contract mismatches in Doc 13 went unnoticed!
3. **Frontend Page Unit Tests:** Zero tests exist for all 12 React pages or `ForecastChart.tsx` / `AuthContext.tsx`.
4. **Full UCF-QNRF Vision Accuracy & Load/Concurrency Testing:** Untested on real GPU crowd benchmarks or high-concurrency traffic.
5. **Windows Sandbox Caveat:** Inside restricted sandboxes on Windows, `starlette.testclient.TestClient.__enter__` hangs inside `anyio.from_thread.start_blocking_portal`; full API pytest runs require running `pytest` without loopback IPC blocking.
