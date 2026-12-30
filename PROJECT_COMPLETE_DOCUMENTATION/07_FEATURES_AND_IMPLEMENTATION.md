# 07 — Feature-by-Feature Investigation

Every implemented feature is analyzed below with exact source files, internal mechanics, data flows, and honest status.

---

## Feature 1: User Registration, Login, JWT Rotation & Account Management
- **What it does:** Allows users to register, authenticate, stay logged in via refresh-token rotation, edit email/username, or permanently delete their account (cascading user-private data without touching ML datasets).
- **Why it is needed:** Separates each user's sensory profile, history, and bookmarks cleanly.
- **How it works internally:**
  1. `validate_password_strength()` enforces $\ge 8$ chars, $\ge 1$ letter, $\ge 1$ digit/symbol.
  2. `hash_password()` hashes with Argon2id; `PostgresUserRepository` persists user UUID.
  3. `AuthService._issue_token_bundle()` mints a 15-minute `access` JWT and 7-day `refresh` JWT, saving the refresh token's `jti` and SHA-256 hash into `refresh_tokens`.
  4. On `/auth/refresh`, if a **revoked** `jti` is re-submitted, `revoke_all_for_user()` triggers immediately (replay attack defense).
- **Files & APIs:** `backend/app/api/v1/endpoints/auth.py` (7 routes), `services/auth_service.py`, `core/security.py`, `frontend/src/context/AuthContext.tsx`, `frontend/src/services/client.ts`, `LoginPage.tsx`, `RegisterPage.tsx`, `SettingsPage.tsx`.
- **Current Status:** **COMPLETED & VERIFIED** (tested via `test_auth_api.py`, `verify_phaseA_local_runtime.py`, `test_database_repositories.py`).

---

## Feature 2: Pedestrian Footfall Forecasting (Engine 1)
- **What it does:** Forecasts hourly pedestrian volume for 41 Dublin City Centre street corridors across `1h, 3h, 6h, 12h, 24h` horizons with 80% confidence bounds.
- **Internal Mechanics:**
  1. Offline: `ingest_dublin.py` -> `dublin_footfall_hourly.parquet` (`1,052,064` records); `footfall_features.py` generates cyclical `hour`/`day_of_week`/`month` + lags (`1, 2, 24, 168`) + shifted rolling mean/std; `train.py` benchmarks XGBoost vs baselines on `H2 2025`.
  2. Online: `FootfallService.predict()` validates horizon and corridor name via `DestinationService`, computes `base_dt = target_dt - horizon_hours`, calls `FootfallPredictor.predict_next_hours()`, and returns forecasted count plus `q10`/`q90` interval and historical boundary disclosure (`2025-12-31`).
- **Files & APIs:** `GET /api/v1/forecast/locations`, `POST /api/v1/forecast/predict`, `GET /api/v1/forecast/model-status`; `src/models/footfall/predict.py`, `backend/app/services/footfall_service.py`, `DestinationDetailPage.tsx`, `ForecastChart.tsx`.
- **Nuance / Limitations:**
  - `predict.py` uses only the 1-hour XGBoost model (`footfall_model.joblib`) and `h1` quantiles for all 5 horizons.
  - `DestinationDetailPage.tsx` sends hardcoded `recent_counts: [350, 420, 510, 580, 620]` and current browser clock time instead of historical sensor values.
  - `ForecastChart.tsx` fabricates `T-3h`, `T-2h`, `T-1h` actual points as percentages (`0.72, 0.85, 0.94`) of `forecasted_pedestrians`.
- **Current Status:** **COMPLETED (Backend/ML) / PARTIALLY COMPLETED (Frontend chart & real-lag sourcing)**.

---

## Feature 3: Prototype Crowd Vision Density Estimation (Engine 2)
- **What it does:** Accepts uploaded `JPEG`, `PNG`, or `WebP` images ($\le 10\text{ MB}$, $\ge 32 \times 32\text{ px}$), estimates visible people count via CSRNet, and optionally renders a jet-colored density heatmap PNG in Base64.
- **Internal Mechanics:** `CrowdVisionService.estimate_from_bytes()` verifies image integrity (`PIL.Image.verify()`), delegates to `CrowdVisionPredictor.predict_image()` (`512x512` bilinear resize -> PyTorch CSRNet forward pass -> `sum(density_out)` -> Matplotlib `jet` PNG Base64).
- **Files & APIs:** `POST /api/v1/vision/estimate`, `GET /api/v1/vision/model-status`; `src/models/crowd_vision/csrnet.py`, `predict.py`, `train.py`, `CrowdVisionPage.tsx`.
- **Limitations & Bugs:**
  - Weights (`csrnet_checkpoint.pth`) are CPU calibration weights trained on 4 synthetic images (`mae: 55.9` on 2 test images), **not** UCF-QNRF benchmark trained.
  - **Live Frontend Bug:** `CrowdVisionPage.tsx` reads `estimated_head_count`, `heatmap_base64`, `density_level`, and `inference_time_ms` instead of backend fields `estimated_people_count`, `density_heatmap`, and `inference_latency_ms` (and double-prefixes `data:image/png;base64,`).
- **Current Status:** **PARTIALLY COMPLETED (Prototype ML + Broken live frontend field mapping)**.

---

## Feature 4: Conversational Comfort Onboarding
- **What it does:** Guides the user through up to 6 structured sensory questions (`Q1_GENERAL_TOLERANCE` through `Q6_TIME_PREFERENCE`), parses natural language or chip selections, records skipped fields honestly in `unknown_fields`, compiles `summary_text`, and builds `PersonalComfortProfile`.
- **Files & APIs:** `POST /api/v1/onboarding/start`, `POST /api/v1/onboarding/chat`, `GET /api/v1/onboarding/{id}`, `POST /api/v1/onboarding/{id}/complete`; `ConversationManager`, `ConversationService`, `ConversationalOnboardingPage.tsx`.
- **Limitations & Bugs:**
  - `ConversationManager` uses rule-based `MockLLMProvider` only (no real LLM API calls).
  - `onboarding.py` endpoints use `InMemoryConversationRepository` / `InMemoryProfileRepository` (lost on server restart), even though `PostgresConversationRepository` exists.
  - **Live Frontend Bug:** `frontend/src/types/onboarding.ts` expects `initial_message`, `assistant_reply`, `current_question_text`, `options[]`, `progress_percentage` rather than backend `assistant_message`, `suggested_options`, `question_id`, `current_progress`.
- **Current Status:** **PARTIALLY COMPLETED (Core logic works; live persistence & frontend schema mismatch)**.

---

## Feature 5: Comfort Profile Management
- **What it does:** Lets users view, replace (`PUT`), partially update (`PATCH`), and read natural-language summaries (`/summary`) of their sensory preferences, tagging manual changes with provenance `USER_MANUAL_EDIT`.
- **Files & APIs:** `GET/PUT/PATCH /api/v1/profiles/{user_id}`, `GET /api/v1/profiles/{user_id}/summary`; `ProfileService`, `ProfileManagementPage.tsx`.
- **Bugs:** `profiles.py` still reads/writes `_default_profile_repo` (RAM) instead of SQLite/PostgreSQL; `ProfileSummaryResponse` returns `summary_text` whereas frontend expects `summary` and `core_traits`.
- **Current Status:** **PARTIALLY COMPLETED**.

---

## Feature 6: Personalized Comfort Assessment & Quieter-Time Recommendations
- **What it does:** Combines a user's `PersonalComfortProfile` with forecast/image crowd inputs to compute a `0–100` match score, status, human-readable reasons, considered/unavailable factors, and calmer forward hours. Persists assessment records to `comfort_assessments` when a valid DB user exists.
- **Files & APIs:** `POST /api/v1/comfort/assess`, `GET /api/v1/comfort/history`, `POST /api/v1/comfort/quieter-times`; `PersonalizedComfortEngine`, `QuieterTimeRecommender`, `ComfortAssessmentPage.tsx`, `ComfortGauge.tsx`.
- **Bugs:**
  - `ComfortAssessmentPage.tsx` calls `/comfort/assess` **without** fetching or passing `footfall_forecast`, so backend returns `insufficient_data` (`score: 0`).
  - Status names (`comfortable` vs `likely_comfortable`) and timestamp field (`planned_time` vs `assessment_timestamp`) mismatch backend schemas.
  - `ComfortService` resolves profiles from in-memory `ProfileService` rather than `user_profiles` table in DB.
- **Current Status:** **PARTIALLY COMPLETED (Engine & DB history work; frontend flow & profile DB lookup broken)**.

---

## Feature 7: Destination Explorer & Bookmarks
- **What it does:** Lists/searches 41 official Dublin counter locations (latitude, longitude, setup date) loaded from CSV and manages per-user saved bookmarks in `saved_destinations`.
- **Files & APIs:** `GET /api/v1/destinations`, `/search`, `/{id}`, `POST/GET/DELETE /saved`; `DestinationService`, `PostgresDestinationRepository`, `DestinationExplorerPage.tsx`, `DestinationDetailPage.tsx`.
- **Bug:** Live `DestinationResponse` lacks `corridor_type`, `primary_sensor_id`, and `description`, causing `dest.corridor_type.replace(...)` to crash when Mock Mode is off.
- **Current Status:** **PARTIALLY COMPLETED (Backend & DB bookmarks complete; Frontend live schema crash)**.

---

## Feature 8: Post-Visit Feedback Collection
- **What it does:** Captures user experience ratings after visiting a location (`visit_timestamp`, `reported_experience`, optional comment, consent flag) for future model evaluation without polluting historical sensor datasets.
- **Files & APIs:** `POST /api/v1/feedback/submit`, `GET /api/v1/feedback/history/{user_id}`; `FeedbackService`, `HistoryPage.tsx`.
- **Bugs:** `feedback.py` uses `InMemoryFeedbackRepository` instead of `PostgresFeedbackRepository`; `HistoryPage.tsx` omits `visit_timestamp` and sends incompatible enum labels (`very_pleasant` / `acceptable` instead of `much_quieter` / `just_right`).
- **Current Status:** **PARTIALLY COMPLETED (Works in tests/mock mode; HTTP 422 & RAM-only on live stack)**.

---

## Feature 9: System Health, Readiness & Diagnostics
- **What it does:** Separates basic liveness (`/health`) from deep dependency readiness (`/ready` checking XGBoost/CSRNet artifacts + live `SELECT 1` DB query) and system diagnostics (`/api/v1/system/status`) with credential masking.
- **Files & APIs:** `backend/app/api/v1/endpoints/health.py`, `session.py:check_database_connectivity()`.
- **Current Status:** **COMPLETED & VERIFIED**.
