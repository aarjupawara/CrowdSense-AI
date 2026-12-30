# CrowdSense AI — Final Prioritized Remaining Tasks

Every task below was identified from direct inspection of commit `a6c735b`, live disk files, and executed checks on December 5, 2026.

---

## CRITICAL — Issues Preventing Correct Operation or Safe GitHub Publication

### C1. Restore 149 Deleted Tracked Files From Commit `a6c735b`
- **Exact Module / Files:** `.env.example`, `.gitignore`, `docker-compose.yml`, `artifacts/footfall/*`, `data/processed/*`, all `backend/` files, and `frontend/` root configs + `components/`, `context/`, `pages/comfort..profile/`.
- **What is wrong:** Deleted from working directory after commit `a6c735b` (` D` in `git status`), breaking `backend/`, `frontend/`, and 4/24 tests in `tests/`.
- **Why it matters:** Application cannot start or build in its current disk state.
- **What needs to be done:** With user approval, run `git restore .` (preserving untracked/ignored local files).
- **How to verify:** `git diff --name-only --diff-filter=D` returns empty; `python -m pytest` passes `105/105`; `npm --prefix frontend test -- --run` passes `11/11`.

### C2. Fix All 6 Live Frontend ↔ Backend API Contract Mismatches
- **Exact Files:**
  - `frontend/src/types/destination.ts`, `DestinationExplorerPage.tsx:133`, `DestinationDetailPage.tsx:95,98,119`, `ComfortAssessmentPage.tsx:122`
  - `frontend/src/types/onboarding.ts`, `ConversationalOnboardingPage.tsx`
  - `frontend/src/types/vision.ts`, `CrowdVisionPage.tsx:225-256`
  - `frontend/src/types/comfort.ts`, `ComfortAssessmentPage.tsx:53-59,210,213`, `ComfortGauge.tsx:18-45`
  - `frontend/src/types/feedback.ts`, `HistoryPage.tsx:71-77`
  - `frontend/src/types/profile.ts`, `ProfileManagementPage.tsx`
- **What is wrong:** Frontend components were coded against `mockData.ts` rather than real FastAPI Pydantic v2 responses (`corridor_type` undefined crash, `initial_message` vs `assistant_message`, `estimated_head_count` vs `estimated_people_count`, double `data:image/png;base64,` prefix, `comfort/assess` missing `footfall_forecast`, wrong comfort/feedback status enums, missing `visit_timestamp` causing HTTP 422, `summary` vs `summary_text`).
- **Why it matters:** Live browser usage (`VITE_ENABLE_MOCK_MODE=false`) crashes or fails across 6 user screens.
- **What needs to be done:** Align all TypeScript interfaces, API adapters, and React JSX bindings to exact backend schemas, and chain `/forecast/predict` (or backend forecast lookup) inside `ComfortAssessmentPage`.
- **How to verify:** Exercise all 12 React pages against live FastAPI (`VITE_ENABLE_MOCK_MODE=false`) with zero console errors or HTTP 422s.

### C3. Wire `onboarding`, `profiles`, and `feedback` Routers to Database Persistence
- **Exact Files:** `backend/app/api/v1/endpoints/{onboarding,profiles,feedback,comfort}.py`, `backend/app/services/{conversation,profile,feedback,comfort,recommendation}_service.py`, `backend/app/repositories/postgres/profile_repository.py`.
- **What is wrong:** Live routers call singleton services backed by `InMemory*Repository` (`memory.py`) instead of injecting `get_db_session()` + `Postgres*Repository(session)`. Also `profile_repository.py` has a bug referencing non-existent `QueueTolerance.MODERATE_WAIT` in its `except ValueError` fallback.
- **Why it matters:** User onboarding state, comfort profiles, and feedback vanish on server restart, and comfort assessments read empty RAM profiles instead of `user_profiles` in SQLite/PostgreSQL.
- **What needs to be done:** Fix `QueueTolerance.UNKNOWN` fallback in `profile_repository.py`; inject `session: Session = Depends(get_db_session)` into `onboarding.py`, `profiles.py`, `feedback.py`, `comfort.py` and construct DB-backed services per request.
- **How to verify:** Create profile via `/onboarding` and submit `/feedback` via HTTP, restart Uvicorn, confirm `GET /profiles/{id}`, `GET /feedback/history/{id}`, and `POST /comfort/assess` reflect saved DB data.

### C4. Add Missing Runtime Dependencies to `requirements.txt`
- **Exact File:** `requirements.txt`
- **What is wrong:** Missing `argon2-cffi`, `PyJWT`, `psycopg[binary]`, `aiosqlite`, and `ruff`.
- **Why it matters:** Fresh installs following `README.md` crash immediately on backend import.
- **What needs to be done:** Pin minimum versions for all 5 packages in `requirements.txt`.
- **How to verify:** Install into a clean Python virtual environment and run `pytest`.

### C5. Clean GitHub Repository Hygiene Before Pushing
- **Exact Files:** `.gitignore`, `configs/`, `docs/`, `app/__init__.py`, root `LICENSE`, Git remotes (`origin` vs `crowdsense-ai`).
- **What is wrong:** `.gitignore` has duplicate lines (`79–122`); `app/__init__.py` & `configs/` are unused empty leftovers; no `LICENSE` file exists; `origin` (`crowd-prediction-system.git`) and `crowdsense-ai` (`CrowdSense-AI.git`) point to separate histories.
- **Why it matters:** Ensures clean cloning, clear licensing, and avoids pushing to the wrong remote or force-pushing blindly.
- **What needs to be done:** Deduplicate `.gitignore`, add `LICENSE` (if open-sourcing), reconcile remotes, verify zero `.db`/`.env`/`>50 MB` files staged.
- **How to verify:** `git ls-files --stage` & `git status` clean before `git push`.

---

## HIGH — Important Missing Features or Integration Work

### H1. Replace Synthetic `ForecastChart` History & Hardcoded `recent_counts`
- **Exact Files:** `frontend/src/components/charts/ForecastChart.tsx:27-44`, `frontend/src/pages/explore/DestinationDetailPage.tsx:45-47`.
- **What is wrong:** `DestinationDetailPage` always submits hardcoded `[350, 420, 510, 580, 620]` with `new Date().toISOString()`; `ForecastChart` fabricates `T-3h..T-1h` actual line values as `0.72/0.85/0.94` ratios of the forecast.
- **Why it matters:** Interviewers inspecting code or chart tooltips will immediately spot synthetic ratios disguised as "Actual" history.
- **What needs to be done:** Expose recent historical sample series for `2023–2025` from backend (or let the user pick a historical test timestamp + pass real lag values) and render real historical points in `ForecastChart`.
- **How to verify:** Inspect network payload and chart series values against `dublin_footfall_sample.csv`.

### H2. Save & Serve Per-Horizon Footfall Models (`3h, 6h, 12h, 24h`)
- **Exact Files:** `src/models/footfall/train.py:133`, `src/models/footfall/predict.py:34-52`.
- **What is wrong:** `train.py` trains 5 horizon models but discards `h3–h24`, saving only `footfall_model.joblib` (`h1`), which `predict.py` reuses for all horizons.
- **Why it matters:** `3h–24h` API predictions currently do not match the multi-horizon benchmarks reported in `footfall_evaluation_metrics.json`.
- **What needs to be done:** Save `footfall_model_h{1,3,6,12,24}.joblib` and load the matching horizon model + `q10`/`q90` quantiles in `predict.py`.
- **How to verify:** Assert `predict_next_hours(..., horizon_hours=24)` loads `h24` model and uses `target_h24` quantiles (`-307.21`, `+242.0`).

### H3. Verify Live PostgreSQL 16 Persistence
- **Exact Files:** `docker-compose.yml`, `backend/tests/verify_postgresql_live.py`.
- **What is wrong:** Postgres tests are **BLOCKED** locally; all DB verification so far ran on SQLite.
- **Why it matters:** Confirms native UUID, JSONB, pooling, and Alembic migrations on PostgreSQL 16.
- **What needs to be done:** Run Docker Postgres (or managed Neon/Supabase Postgres), apply `alembic upgrade head`, and execute `verify_postgresql_live.py`.
- **How to verify:** `verify_postgresql_live.py` exits `0` with all checks passed.

### H4. Production Security Hardening (`config.py`, `security.py`, `logging.py`)
- **Exact Files:** `backend/app/core/config.py`, `backend/app/core/security.py:220-275`, `backend/app/core/logging.py`.
- **What is wrong:** `APP_ENV=production` still permits default `JWT_SECRET_KEY`; non-auth protected routes use `get_current_active_user` (`dev_user` fallback) instead of `require_authenticated_user`; `SecurityRedactingFormatter` has a `pass` no-op.
- **Why it matters:** Prevents weak secret deployment and enforces strict Bearer auth consistently.
- **What needs to be done:** Add `JWT_SECRET_KEY` check in `Settings` prod validator; enforce `require_authenticated_user` on user routes; implement regex redaction in `logging.py`.
- **How to verify:** Add unit tests asserting prod boot fails with default `JWT_SECRET_KEY` and private routes return `401` without JWT.

---

## MEDIUM — Improvements Needed for a Professional Portfolio

1. **Frontend Page & Playwright E2E Tests (`frontend/src/tests/`):** Add page-level tests and a Playwright smoke suite verifying live flows; resolve 5 `oxlint` warnings.
2. **Rate Limiting & Security Headers (`backend/app/middleware/`):** Add `slowapi` rate limiting on `/auth/*` and `/vision/estimate` + `X-Content-Type-Options` / `X-Frame-Options` headers.
3. **Dockerfiles & GitHub Actions CI (`backend/Dockerfile`, `frontend/Dockerfile`, `.github/workflows/ci.yml`):** Containerize backend + Nginx SPA frontend and automate `ruff`, `pytest`, `oxlint`, `tsc`, `vitest`.
4. **Schema Parity & Fresh EDA Summary (`user_profile.py`, `footfall_eda.py`):** Add Alembic migration `002` for `optional_max_crowd_threshold`; re-run `footfall_eda.py` so `eda_summary.json` covers `2023–2025` (`1,052,064` rows).

---

## LOW — Optional Future Enhancements

1. **Real LLM Onboarding Adapter (`src/personalization/conversation_manager.py`):** Implement optional Gemini/OpenAI extractor behind `LLM_PROVIDER` while preserving `MockLLMProvider` for deterministic tests.
2. **Full UCF-QNRF GPU Training for CSRNet:** Train CSRNet on the 4.55 GB UCF-QNRF benchmark on cloud GPU and replace calibration weights.
3. **Cloud Hosting & Feedback Loop:** Deploy to Render/Railway/AWS with S3/GCS model storage and use `visit_feedback` data to adapt user comfort thresholds over time.
