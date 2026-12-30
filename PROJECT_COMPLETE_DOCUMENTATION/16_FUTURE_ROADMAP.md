# 16 — Future Development & Stabilization Roadmap

This roadmap lists concrete actions in the **exact recommended implementation order**, explaining why each step comes before the next.

---

## Step 1: Restore Working Tree & Secure Local Environment (Immediate — Day 1)
1. **Restore deleted disk files from commit `a6c735b`:**
   - Run `git status` then `git restore .` (recovers all 149 deleted `backend/`, `artifacts/footfall/`, `.gitignore`, `.env.example`, and `frontend/` config/component files).
   - Verify all 105 pytest + 11 vitest tests pass again.
2. **Fix [`requirements.txt`](./../requirements.txt):**
   - Add `argon2-cffi>=25.1.0`, `PyJWT>=2.10.0`, `psycopg[binary]>=3.2.0`, `aiosqlite>=0.20.0`, `ruff>=0.8.0`.
   - *Why:* Anyone cloning from GitHub will fail to boot FastAPI without these packages.
3. **Clean up `.gitignore`:**
   - Deduplicate the repeated rules at the bottom of `.gitignore` while keeping `*.db`, `.env*`, `data/raw/`, `data/interim/`, `frontend/dist/`, and `artifacts/crowd_vision/csrnet_checkpoint.pth`. Remove empty placeholder dirs (`configs/`, `docs/`, unused `app/`).

---

## Step 2: Wire Remaining Endpoints to Real Database Persistence (High Priority)
1. **Fix `PostgresProfileRepository` fallback typo:** Change `QueueTolerance.MODERATE_WAIT` to `QueueTolerance.UNKNOWN`.
2. **Wire `get_db_session` into the 3 RAM-only services/endpoints:**
   - `onboarding.py` -> instantiate `ConversationService(PostgresConversationRepository(session), PostgresProfileRepository(session))`.
   - `profiles.py` -> instantiate `ProfileService(PostgresProfileRepository(session))`.
   - `feedback.py` -> instantiate `FeedbackService(PostgresFeedbackRepository(session))`.
   - `comfort.py` / `ComfortAssessmentService` & `RecommendationService` -> accept `session` or `ProfileService(PostgresProfileRepository(session))` so assessments use persisted `user_profiles`.
3. **Add `optional_max_crowd_threshold` column** via a new Alembic migration (`002_add_profile_threshold.py`) so SQLite/Postgres parity matches `PersonalComfortProfile`.
- *Why this matters:* Without Step 2, onboarding, profile edits, and feedback disappear on server restart and comfort scores ignore the user's saved profile.

---

## Step 3: Fix All 6 Live Frontend ↔ Backend Contract Mismatches (High Priority)
1. **Destinations (`DestinationResponse`):** Add `corridor_type` / `sensor_channel_name` / `data_freshness` cleanly in `frontend/src/types/destination.ts` and remove unsafe `.replace()` calls in `DestinationExplorerPage.tsx`, `DestinationDetailPage.tsx`, and `ComfortAssessmentPage.tsx`.
2. **Onboarding (`OnboardingStartResponse` / `OnboardingChatResponse`):** Align frontend types & `ConversationalOnboardingPage.tsx` with backend keys (`assistant_message`, `suggested_options`, `question_id`, `current_progress`, `profile`).
3. **Crowd Vision (`VisionEstimateResponse`):** Update `CrowdVisionPage.tsx` & `vision.ts` to read `estimated_people_count`, `density_heatmap` (without double `data:image/png;base64,` prefix), `inference_latency_ms`, and `evaluation_status`.
4. **Comfort Assessment (`ComfortAssessmentPage.tsx`, `ComfortGauge.tsx`, `comfort.ts`):**
   - Chain `/forecast/predict` (or pass forecast data) into `/comfort/assess` so real comfort scores (`25–95`) are calculated instead of `insufficient_data (0)`.
   - Align status values (`likely_comfortable`, `moderately_crowded`, `may_exceed_preference`, `consider_visiting_later`, `insufficient_data`) and `assessment_timestamp`.
5. **Post-Visit Feedback (`HistoryPage.tsx`, `feedback.ts`):** Send required `visit_timestamp` and valid `ReportedCrowdExperience` enums (`much_quieter`, `just_right`, `more_crowded`, `extremely_crowded`).
6. **Profile Summary & Chart Honesty (`profiles.api.ts`, `ProfileManagementPage.tsx`, `ForecastChart.tsx`, `DestinationDetailPage.tsx`):** Map `summary_text` cleanly, replace hardcoded `recent_counts` / fabricated `T-3h..T-1h` ratios with real historical sample/API data or clearly labeled inputs.

---

## Step 4: Live Full-Stack Testing & Quality Hardening
1. Add backend integration tests verifying `/onboarding` -> `/profiles` -> `/comfort/assess` -> `/feedback` persistence across a simulated restart.
2. Add Vitest page tests + a Playwright E2E smoke test running against live FastAPI (`VITE_ENABLE_MOCK_MODE=false`).
3. Save all 5 trained horizon models (`h1, h3, h6, h12, h24`) in `src/models/footfall/train.py` and load the horizon-matched model + `q10`/`q90` inside `predict.py`.

---

## Step 5: Security & Production Hardening
1. Reject default `JWT_SECRET_KEY` in `config.py` when `APP_ENV == "production"`.
2. Switch non-auth protected endpoints from `get_current_active_user` to `require_authenticated_user` (or restrict `dev_user` strictly to test fixtures).
3. Implement actual regex redaction inside `SecurityRedactingFormatter`.
4. Add `slowapi` rate limiting on `/auth/login`, `/auth/register`, and `/vision/estimate`.

---

## Step 6: PostgreSQL Live Verification, Containerization, Cloud & GitHub Push
1. **PostgreSQL 16 Verification:** Provision managed Postgres (Neon / Supabase / Render / Docker), run `alembic upgrade head`, and execute `python backend/tests/verify_postgresql_live.py`.
2. **DevOps Artifacts:** Add `backend/Dockerfile`, `frontend/Dockerfile` (Nginx SPA `try_files`), and `.github/workflows/ci.yml` (`ruff`, `pytest`, `oxlint`, `tsc`, `vitest`).
3. **Optional Research Upgrades:** Add real Gemini/OpenAI provider in `ConversationManager` behind `LLM_PROVIDER`; run GPU training for CSRNet on full UCF-QNRF (`4.55 GB`).
4. **Safe GitHub Upload Plan:**
   - Choose canonical remote (`crowdsense-ai` vs `origin`), resolve commit history (`f443deb` vs `a6c735b`), verify `git status` shows zero `.db`, `.env`, or `>50 MB` files, commit fixes + `PROJECT_COMPLETE_DOCUMENTATION/`, and `git push`.
