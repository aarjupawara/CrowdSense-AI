# 13 — Project Audit: Bugs, Incomplete Work & Technical Debt

Every finding below was verified directly in the repository source code, test runs, or Git metadata during the December 2026 audit.

---

## 1. Critical / Severity-1 Blockers

### [CRITICAL-1] 149 Tracked Files Missing From Working Directory on Disk (Dec 5, 2026)
- **Evidence:** `git status --short` (`149` entries marked ` D`), `git log -n 1` (`a6c735b` at `10:26:54`), directory timestamps `10:28`.
- **Impact:** `.env.example`, `.gitignore`, `docker-compose.yml`, `artifacts/footfall/*`, `data/processed/*`, **all `backend/` source/test files**, and `frontend/package.json` + `frontend/src/components/` are missing on disk right now. Backend, frontend dev server, and 4/24 core ML tests cannot run until restored (`git restore .`).
- **Safety Note:** All 149 files remain intact inside local Git commit `a6c735b`.

### [CRITICAL-2] Live Frontend Crash & Field Mismatches Across 5 Subsystems (Hidden by Mock Mode)
When `VITE_ENABLE_MOCK_MODE=false` (live backend), frontend TypeScript types/components do not match the FastAPI Pydantic v2 responses:
1. **Destinations Crash (`DestinationExplorerPage.tsx:133`, `DestinationDetailPage.tsx:95,119`, `ComfortAssessmentPage.tsx:122`):** Backend `DestinationResponse` (`backend/app/schemas/destination.py`) omits `corridor_type`, `primary_sensor_id`, `description`, and `sensor_channels`. Calling `dest.corridor_type.replace(...)` throws a runtime `TypeError` against real backend data.
2. **Onboarding Chat Contract Break (`frontend/src/types/onboarding.ts` vs `backend/app/schemas/onboarding.py`):** Frontend reads `initial_message`, `assistant_reply`, `current_question_text`, `options: {value, label}[]`, and `progress_percentage`, whereas backend sends `assistant_message`, `suggested_options: string[]`, `question_id`, `current_progress: string`, and `profile`.
3. **Crowd Vision Contract Break & Double Data-URI (`CrowdVisionPage.tsx:225-256` vs `backend/app/schemas/vision.py`):** Frontend reads `estimated_head_count`, `heatmap_base64` (prepending `data:image/png;base64,` onto an already-prefixed URI), `density_level`, and `inference_time_ms` instead of backend `estimated_people_count`, `density_heatmap`, and `inference_latency_ms`.
4. **Comfort Assessment Always Insufficient & Status Break (`ComfortAssessmentPage.tsx:53-59,210,213`, `ComfortGauge.tsx:18-45` vs `comfort.py`, `comfort_engine.py`):** Frontend sends neither `footfall_forecast` nor `image_estimate` (so backend returns `insufficient_data` with score `0`), parses undefined `planned_time` (`Invalid Date`), and checks `'comfortable' | 'acceptable' | 'crowded' | 'overwhelming'` while backend emits `'likely_comfortable' | 'moderately_crowded' | 'may_exceed_preference' | 'consider_visiting_later' | 'insufficient_data'`.
5. **Feedback Submission Returns HTTP 422 (`HistoryPage.tsx:71-77` vs `feedback.py`, `feedback_schema.py`):** Frontend omits required `visit_timestamp` and sends `'very_pleasant' | 'acceptable' | 'stressful' | 'overwhelming'` instead of `ReportedCrowdExperience` (`much_quieter`, `just_right`, `more_crowded`, `extremely_crowded`).
6. **Profile Summary Field Mismatch (`frontend/src/types/profile.ts` vs `backend/app/schemas/profile.py`):** Frontend expects `summary` and `core_traits`, while backend returns `summary_text`, `overall_crowd_tolerance`, `personal_space_preference`, and `updated_at`.

### [CRITICAL-3] Three Live API Routers Persist Only to RAM (`memory.py`)
- **Evidence:** `backend/app/api/v1/endpoints/onboarding.py`, `profiles.py`, `feedback.py`, `services/conversation_service.py`, `services/profile_service.py`, `services/feedback_service.py`.
- **Impact:** Despite `PostgresConversationRepository`, `PostgresProfileRepository`, and `PostgresFeedbackRepository` existing and passing repository unit tests, the live HTTP routers never inject `get_db_session()`. Onboarding sessions, comfort profiles, and post-visit feedback are wiped every server restart, and `ComfortAssessmentService` falls back to a neutral prior profile instead of reading `user_profiles` from the database.

---

## 2. High Severity Gaps & Bugs

### [HIGH-1] Missing Runtime Packages in `requirements.txt`
- **Evidence:** [`requirements.txt`](./../requirements.txt) omits `argon2-cffi`, `PyJWT`, `psycopg[binary]`, `aiosqlite`, and `ruff`, even though `backend/app/core/security.py` and `backend/app/core/config.py` require them. Fresh environments installing only `requirements.txt` will fail at import time.

### [HIGH-2] `PostgresProfileRepository` Crashes on Invalid `QueueTolerance` Fallback
- **Evidence:** `backend/app/repositories/postgres/profile_repository.py` uses `queue = QueueTolerance.MODERATE_WAIT` inside its `except ValueError:` handler, but `QueueTolerance` in `src/personalization/profile_schema.py` has no `MODERATE_WAIT` member (valid values: `AVOIDS_QUEUES`, `SHORT_QUEUES_OK`, `PATIENT`, `UNKNOWN`). Will raise `AttributeError` if reached.

### [HIGH-3] Live PostgreSQL 16 Verification Still Blocked / Unrun
- **Evidence:** `backend/tests/verify_postgresql_live.py` fails locally (`Permission denied (10013)` on `127.0.0.1:5432`) because neither Docker nor PostgreSQL is installed locally. Native Postgres UUID, JSONB, and `QueuePool` behavior remain verified via SQLite only.

### [HIGH-4] Single-Horizon Model Reuse & Synthetic Chart History
- **ML (`src/models/footfall/train.py:133`, `predict.py:34`):** `train.py` benchmarks 5 horizons (`1h, 3h, 6h, 12h, 24h`) but saves **only** `target_h1` (`footfall_model.joblib`). `predict.py` reuses the 1-hour model and 1-hour `q10`/`q90` quantiles for 3h–24h requests.
- **UI (`DestinationDetailPage.tsx:45-47`, `ForecastChart.tsx:27-44`):** `DestinationDetailPage` submits hardcoded `recent_counts: [350, 420, 510, 580, 620]` and `new Date().toISOString()`; `ForecastChart` invents `T-3h`, `T-2h`, `T-1h` actual line points as hardcoded ratios (`0.72`, `0.85`, `0.94`) of the predicted output.

---

## 3. Medium & Low Severity Technical Debt & Security Findings

1. **[MEDIUM — Security] Development Auth Bypass Dependency (`security.py:220-239, 266-275`):** Protected endpoints (`onboarding`, `profiles`, `comfort`, `destinations/saved`, `feedback`) depend on `get_current_active_user` instead of `require_authenticated_user`, silently falling back to `"dev_user"` if `Authorization` is omitted in `APP_ENV=development|test`. (`APP_ENV=production` blocks it properly.)
2. **[MEDIUM — Security] Default `JWT_SECRET_KEY` Not Blocked in Production (`config.py:113`):** Unlike `DATABASE_URL`, `Settings` does not validate against booting `APP_ENV=production` with `"crowdsense_dev_super_secret_jwt_key_2026_change_in_production"`.
3. **[MEDIUM — Security] `SecurityRedactingFormatter` Is a No-Op (`logging.py`):** Checks for sensitive keys (`password`, `token`, `api_key`, etc.) then executes `pass` instead of redacting message text.
4. **[MEDIUM — Security] Missing Rate Limiting & Security Headers:** No `slowapi` rate limiting on `/auth/login`, `/auth/register`, or `/vision/estimate` (CPU PyTorch inference could be DoS'd), and refresh tokens live in `localStorage` rather than `HttpOnly` cookies.
5. **[MEDIUM — ML/AI] `MockLLMProvider` Only & Prototype CSRNet:** No live Gemini/OpenAI integration exists despite `LLM_API_KEY` env variables; `csrnet_checkpoint.pth` (`186.16 MB`) was trained only on 4 synthetic calibration images (`mae: 55.9` on 2 images).
6. **[MEDIUM — Schema Parity] `UserProfileModel` vs `PersonalComfortProfile`:** `optional_max_crowd_threshold` exists in `profile_schema.py` and `ProfilePatchRequest` (`profile.py`), but has no column in `user_profiles` (`user_profile.py`).
7. **[LOW — Quality/DevOps] Missing Deployment & Frontend Tests:** No `Dockerfile`, no GitHub Actions CI, zero frontend E2E/page tests, 5 React `oxlint` warnings, stale duplicate lines in `a6c735b:.gitignore`, empty `app/`/`configs/`/`docs/` folders, and stale `eda_summary.json` (`2023–2024` `692,945` records vs `2023–2025` `1,052,064`).
8. **[LOW — Git Sync] Unpushed Local Commit & Dual Remotes:** `main` (`a6c735b`) is ahead of `origin/main` (`crowd-prediction-system.git`) and unrelated to `crowdsense-ai/main` (`f443deb`), plus `crowdsense_dev.db` sits locally on disk.
