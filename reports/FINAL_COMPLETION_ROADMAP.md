# CrowdSense AI — Final Prioritized Completion Roadmap

**Audit Baseline:** Git commit `a6c735b` + Live Disk State (December 5, 2026)  
**Purpose:** Concrete, prioritized checklist to turn CrowdSense AI from an audited codebase into a genuinely working, GitHub-publishable, resume-ready full-stack AI product without scope bloat.

---

## Minimum Viable Scope to Make CrowdSense Professionally Presentable

To make the repository cleanly runnable after `git clone`, fully working end-to-end in the browser against SQLite, and safe to push to GitHub, **only tasks CRITICAL-1 through CRITICAL-5 and HIGH-1/HIGH-2 are strictly required** (leaving cloud hosting, GPU UCF-QNRF training, and live LLM APIs honestly disclosed as planned future enhancements).

---

## CRITICAL — Must Fix Before Publishing to GitHub

### [CRITICAL-1] Restore the 149 Deleted Tracked Files From Commit `a6c735b`
- **What needs to be done:** Restore `.env.example`, `.gitignore`, `docker-compose.yml`, `artifacts/footfall/*`, `data/processed/*`, all `backend/` files, and all deleted `frontend/` files using `git restore .` (after confirming no unwanted changes).
- **Why it matters:** Without restoring them, `backend/`, `frontend/package.json`, and 4/24 core tests do not exist on disk and nothing runs.
- **Relevant files:** All 149 files marked ` D` in `git status --short`.
- **Expected result:** `git status` shows clean `a6c735b` files on disk (`0` missing tracked files).
- **How to verify:** `python -m pytest` passes `105/105`; `npm --prefix frontend test -- --run` passes `11/11`.
- **Estimated effort:** **Small** (~5 minutes).

### [CRITICAL-2] Add Missing Runtime Packages to `requirements.txt`
- **What needs to be done:** Add `argon2-cffi>=25.1.0`, `PyJWT>=2.10.0`, `psycopg[binary]>=3.2.0`, `aiosqlite>=0.20.0`, and `ruff>=0.8.0` to `requirements.txt`.
- **Why it matters:** Anyone cloning from GitHub and running `pip install -r requirements.txt` will immediately crash importing `jwt` or `argon2` inside `backend/app/core/security.py`.
- **Relevant files:** `requirements.txt`.
- **Expected result:** Fresh virtual environment installs all backend, DB, auth, and lint dependencies in one command.
- **How to verify:** Create a clean venv, run `pip install -r requirements.txt`, and run `python -m uvicorn backend.app.main:app` + `pytest`.
- **Estimated effort:** **Small** (~10 minutes).

### [CRITICAL-3] Fix All 6 Live Frontend ↔ Backend API Contract Mismatches
- **What needs to be done:**
  1. `destinations`: Align `frontend/src/types/destination.ts`, `DestinationExplorerPage.tsx`, `DestinationDetailPage.tsx`, and `ComfortAssessmentPage.tsx` with `backend/app/schemas/destination.py` (`sensor_channel_name`, `data_freshness`, removing unsafe `corridor_type.replace(...)`).
  2. `onboarding`: Align `frontend/src/types/onboarding.ts` and `ConversationalOnboardingPage.tsx` with `backend/app/schemas/onboarding.py` (`assistant_message`, `suggested_options`, `question_id`, `current_progress`, `profile`).
  3. `vision`: Update `frontend/src/types/vision.ts` and `CrowdVisionPage.tsx` to read `estimated_people_count`, `density_heatmap` (without double `data:image/png;base64,`), `inference_latency_ms`, and `VisionModelStatusResponse` fields.
  4. `comfort`: Update `ComfortAssessmentPage.tsx`, `ComfortGauge.tsx`, and `comfort.ts` to chain `/forecast/predict` (so `footfall_forecast` is passed to `/comfort/assess`), read `assessment_timestamp`, and support backend statuses (`likely_comfortable`, `moderately_crowded`, `may_exceed_preference`, `consider_visiting_later`, `insufficient_data`).
  5. `feedback`: Update `HistoryPage.tsx` and `feedback.ts` to send `visit_timestamp` and valid `ReportedCrowdExperience` values (`much_quieter`, `just_right`, `more_crowded`, `extremely_crowded`).
  6. `profiles`: Align `ProfileSummaryResponse` (`summary_text` vs `summary` / `core_traits`) in `types/profile.ts` and `ProfileManagementPage.tsx`.
- **Why it matters:** Currently, 5+ protected React pages crash, return HTTP 422, or show `insufficient_data (0)` when connected to the real FastAPI backend (`VITE_ENABLE_MOCK_MODE=false`).
- **Expected result:** Every React screen works identically in live mode and Mock Mode.
- **How to verify:** Start backend + frontend (`VITE_ENABLE_MOCK_MODE=false`) and test Register -> Onboarding -> Explore -> Detail -> Comfort -> Vision -> Profile -> History -> Feedback end-to-end in a real browser with 0 console/422 errors.
- **Estimated effort:** **Medium** (~4–6 hours).

### [CRITICAL-4] Wire `onboarding`, `profiles`, and `feedback` Routers to Database Persistence
- **What needs to be done:**
  1. Fix `QueueTolerance.MODERATE_WAIT` typo -> `QueueTolerance.UNKNOWN` in `backend/app/repositories/postgres/profile_repository.py`.
  2. Inject `session: Session = Depends(get_db_session)` into `onboarding.py`, `profiles.py`, `feedback.py`, and `comfort.py` / `recommendations` so `ConversationService`, `ProfileService`, `FeedbackService`, `ComfortAssessmentService`, and `RecommendationService` instantiate `PostgresConversationRepository(session)`, `PostgresProfileRepository(session)`, and `PostgresFeedbackRepository(session)`.
- **Why it matters:** Right now onboarding, comfort profiles, and feedback live only in RAM (`memory.py`) and disappear on server restart, and comfort assessments ignore saved DB profiles.
- **Expected result:** Full round-trip SQLite/PostgreSQL persistence for all user entities across restarts.
- **How to verify:** Run onboarding + profile edit + feedback via HTTP API, restart Uvicorn, and verify records persist via `GET /profiles/{id}`, `GET /feedback/history/{id}`, and `POST /comfort/assess`.
- **Estimated effort:** **Medium** (~3–4 hours).

### [CRITICAL-5] GitHub Repository Hygiene, Artifact Policy & Remote Alignment
- **What needs to be done:**
  1. Deduplicate `.gitignore` lines (`a6c735b:.gitignore` lines 79–122); verify `*.db`, `.env*`, `frontend/dist/`, `node_modules/`, `data/raw/`, `data/interim/`, `artifacts/crowd_vision/csrnet_checkpoint.pth` (`186.16 MB`) are excluded cleanly.
  2. Remove empty leftover directories (`configs/`, `docs/` only if empty, `app/` leftover skeleton) or clean `app/__init__.py`.
  3. Add a `LICENSE` file (e.g., MIT) if open-sourcing, and align Git remotes (`origin` vs `crowdsense-ai`).
- **Why it matters:** Prevents accidentally pushing local DBs or broken `.gitignore` clutter, resolves dual-remote confusion, and clarifies open-source terms.
- **How to verify:** `git status` & `git ls-files --stage` show zero `.env`, `.db`, `>50 MB` files, and clean history.
- **Estimated effort:** **Small** (~30 minutes).

---

## HIGH — Important for Interview Readiness & Production Safety

### [HIGH-1] Remove Synthetic Data Tricks From `ForecastChart.tsx` & `DestinationDetailPage.tsx`
- **What needs to be done:** Remove hardcoded `recent_counts: [350, 420, 510, 580, 620]` in `DestinationDetailPage.tsx` (serve latest real historical window from `dublin_footfall_sample.csv` / endpoint or let user choose historical date within `2023–2025`) and remove synthetic `0.72/0.85/0.94` multipliers in `ForecastChart.tsx` (plot actual passed `recent_counts`).
- **Why it matters:** Prevents displaying fabricated trend points in live demos or technical interviews.
- **Estimated effort:** **Medium** (~3 hours).

### [HIGH-2] Production Security Hardening (`config.py`, `security.py`, `logging.py`)
- **What needs to be done:** Enforce non-default `JWT_SECRET_KEY` when `APP_ENV=production`, switch private endpoints (`onboarding`, `profiles`, `comfort`, `destinations/saved`, `feedback`) to `require_authenticated_user` (instead of `dev_user` fallback), and implement real masking inside `SecurityRedactingFormatter`.
- **Why it matters:** Eliminates weak production secret defaults and ensures authorization cannot silently degrade.
- **Estimated effort:** **Small–Medium** (~2 hours).

### [HIGH-3] Live PostgreSQL 16 Verification
- **What needs to be done:** Start PostgreSQL 16 (Docker Desktop or managed free-tier Neon/Supabase), run `alembic -c backend/alembic.ini upgrade head`, and execute `python backend/tests/verify_postgresql_live.py`.
- **Why it matters:** Moves database verification from "SQLite + offline SQL" (`BLOCKED`) to `COMPLETE` on real PostgreSQL 16.
- **Estimated effort:** **Small** (~1–2 hours once Postgres is available).

### [HIGH-4] Save & Load Horizon-Specific XGBoost Models (`3h, 6h, 12h, 24h`)
- **What needs to be done:** Save `footfall_model_h1.joblib`..`h24.joblib` in `src/models/footfall/train.py` and load matching horizon model + matching `target_h{N}` residual quantiles in `predict.py`.
- **Why it matters:** Ensures 3h–24h API predictions actually use the multi-horizon models benchmarked in `footfall_evaluation_metrics.json`.
- **Estimated effort:** **Small** (~1–2 hours).

---

## MEDIUM — Quality & DevOps Improvements

### [MEDIUM-1] Frontend Integration & E2E Test Suite
- **What needs to be done:** Add Vitest page tests + Playwright E2E flow (`Register -> Onboard -> Explore -> Assess -> Feedback`) and resolve the 5 React `oxlint` warnings.
- **Why it matters:** Guarantees UI ↔ API contracts never silently drift again.
- **Estimated effort:** **Medium** (~4 hours).

### [MEDIUM-2] Add Rate Limiting & Security Headers
- **What needs to be done:** Add `slowapi` rate limiting on `/auth/login`, `/auth/register`, and `/vision/estimate`, plus HTTP security headers (`X-Content-Type-Options`, `X-Frame-Options`).
- **Estimated effort:** **Small** (~2 hours).

### [MEDIUM-3] Containerization & GitHub Actions CI
- **What needs to be done:** Add multi-stage `backend/Dockerfile`, `frontend/Dockerfile` (Nginx SPA fallback), `docker-compose.prod.yml`, and `.github/workflows/ci.yml` (`ruff`, `pytest`, `oxlint`, `tsc`, `vitest`).
- **Estimated effort:** **Medium** (~4 hours).

### [MEDIUM-4] Add `optional_max_crowd_threshold` Column & Refresh EDA Summary
- **What needs to be done:** Create Alembic revision `002` adding `optional_max_crowd_threshold` to `user_profiles`, and re-run `python -m src.data.footfall.footfall_eda` so `reports/footfall/eda_summary.json` matches the `2023–2025` `1,052,064`-row dataset.
- **Estimated effort:** **Small** (~1 hour).

---

## LOW — Optional Future Enhancements

1. **Real LLM Onboarding Provider (`src/personalization/conversation_manager.py`):** Add Gemini/OpenAI structured extraction adapter behind `LLM_PROVIDER` while preserving `MockLLMProvider` as offline/test fallback (**Large** — ~6 hours).
2. **Full UCF-QNRF GPU Training for CSRNet:** Download the 4.55 GB UCF-QNRF dataset and train CSRNet on cloud GPU (`g4dn.xlarge` / Colab), logging real MAE/RMSE across 334 test images (**Large** — ~8+ hours + GPU).
3. **Bayesian Feedback Adaptation & Cloud Hosting:** Use `visit_feedback` records to personalize user tolerance thresholds dynamically and deploy to Render/Railway/AWS (**Large**).
