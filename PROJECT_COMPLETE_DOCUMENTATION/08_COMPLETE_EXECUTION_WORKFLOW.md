# 08 — Complete Execution Workflow

This document traces step-by-step what happens internally from the moment CrowdSense is launched through real user interactions. *(Note: Backend/ML/Frontend startup assumes the 149 files deleted from disk on Dec 5 have been restored with `git restore .`.)*

---

## Phase A: Project Initialization & Dependency Loading

1. **Python Environment & Imports (`backend/app/main.py`):**
   - `uvicorn backend.app.main:app` imports `backend.app.main`.
   - `backend/app/core/config.py` runs `os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())`, then executes `get_settings()`, creating the cached `Settings` singleton from `.env` + environment variables.
   - Pydantic `@model_validator` `validate_and_resolve_database_url()` runs:
     - If `APP_ENV` is `"development"` or `"test"` and `DATABASE_URL` is unset/empty/placeholder, it resolves `sqlite:///<PROJECT_ROOT>/crowdsense_dev.db`.
     - If `APP_ENV == "production"` and `DATABASE_URL` is missing or contains `"sqlite"`, Python raises `ValueError` and aborts startup immediately.
   - `setup_logging()` installs `SecurityRedactingFormatter` on the root logger.
   - `create_application()` attaches `register_exception_handlers(app)`, `RequestIDMiddleware`, `CORSMiddleware` (`localhost:3000`, `localhost:5173`), `/health`, `/ready`, `/`, and mounts `api_router` under `/api/v1`.
2. **FastAPI `lifespan` Startup Hook (`main.py`):**
   - Logs masked DB URL (`settings.masked_database_url`).
   - Calls `init_database_schema()`: when `"sqlite"` is in `DATABASE_URL`, configures Alembic with `backend/alembic.ini`, sets `script_location` + `sqlalchemy.url`, and runs `command.upgrade(cfg, "head")`, automatically creating all 8 tables inside `crowdsense_dev.db` if absent.
   - *Lazy ML loading:* Notice `ModelRegistry` (`footfall_predictor` and `vision_predictor`) is **lazy** — XGBoost and PyTorch weights are loaded on the first `/forecast/predict`, `/vision/estimate`, or `/comfort/quieter-times` call rather than blocking server boot.
3. **Frontend Boot (`frontend/src/main.tsx` -> `App.tsx`):**
   - Vite dev server starts on `http://localhost:5173`, serving `index.html` and hot-reloading React TypeScript modules.
   - `AuthProvider.useEffect()` calls `refreshUser()`. If `crowdsense_access_token` exists in `localStorage`, it calls `GET /api/v1/auth/me` via `apiClient`; on success `isAuthenticated = true`, otherwise clears `localStorage`.

---

## Phase B: Authentication & Token Refresh Flow

1. **User Submits `/register` or `/login` (`RegisterPage.tsx` / `LoginPage.tsx`):**
   - `react-hook-form` + `zod` validates email, optional username, and password complexity client-side.
   - `AuthContext.register()` calls `POST /api/v1/auth/register`.
   - FastAPI injects a SQLAlchemy `Session` via `get_db_session()`.
   - `AuthService.register()` normalizes email, checks complexity, queries `PostgresUserRepository.get_by_email()`, hashes password with Argon2id, inserts `UserModel`, and calls `_issue_token_bundle()` (creating access JWT + refresh JWT + SHA-256 `RefreshTokenModel` row).
   - `get_db_session()` commits the transaction on return.
   - Frontend saves `access_token`, `refresh_token`, and `user` to `localStorage`, updates `AuthContext`, and navigates to `/onboarding` (register) or `/dashboard` (login).
2. **Automatic Token Rotation on `401` (`frontend/src/services/client.ts`):**
   - Every outgoing Axios call attaches `Authorization: Bearer <access_token>`.
   - After 15 minutes, the backend rejects expired access JWTs with `401`.
   - Axios's response interceptor pauses concurrent requests in `failedQueue`, sends `POST /api/v1/auth/refresh` with `refresh_token`, rotates & saves the new token pair returned by `AuthService.refresh()`, and replays all queued requests seamlessly.

---

## Phase C: Core Feature Execution Flows

### 1. Readiness Check (`GET /ready`)
1. `health.py:get_readiness()` checks `ModelRegistry.get_system_readiness()` (verifies `.joblib` and `.pth` files exist on disk).
2. Calls `check_database_connectivity()` (`session.py`), executing `SELECT 1` and timing latency in milliseconds.
3. Returns `application_ready: true` only if **both** critical footfall model artifact exists **and** DB `SELECT 1` succeeds.

### 2. Multi-Horizon Footfall Forecast (`POST /api/v1/forecast/predict`)
1. Request hits `forecast.py:predict_footfall()` -> `FootfallService.predict()`.
2. Validates `horizon_hours in [1, 3, 6, 12, 24]`, validates location name against 41 locations loaded from `dublin_counter_locations.csv` via `DestinationService`, parses `target_timestamp`, ensures `recent_counts` is non-empty.
3. Accesses `self.registry.footfall_predictor` (lazy-loads `footfall_model.joblib` via `joblib.load` + `footfall_evaluation_metrics.json`).
4. Computes `base_dt = target_dt - horizon_hours` and calls `FootfallPredictor.predict_next_hours()`.
5. Extracts causal lags (`lag_1h`, `lag_2h`, `lag_24h`, `lag_168h`) and rolling stats from `recent_counts`, calls `build_calendar_features()`, executes `self.model.predict(X)[0]`, clips to $\ge 0$, adds empirical `q10`/`q90`, and returns forecast + limitations.

### 3. Crowd Vision Upload (`POST /api/v1/vision/estimate`)
1. Browser posts `multipart/form-data` (`file`, `generate_heatmap`) to `vision.py:estimate_crowd_from_image()`.
2. `CrowdVisionService.estimate_from_bytes()` verifies size (`<=10 MB`), extension, MIME type, image structure (`PIL.Image.verify()`), and dimensions (`>=32x32 px`).
3. Lazy-loads `CSRNet` weights via `ModelRegistry.vision_predictor`.
4. Resizes image to `(512, 512)`, normalizes ImageNet channels, runs `torch.no_grad()` forward pass, sums `density_out`, renders Matplotlib `jet` heatmap PNG Base64 data URI, and returns response tagged `evaluation_status: "prototype"`.

### 4. Onboarding -> Comfort Assessment -> Database History
1. **Onboarding (`onboarding.py`):** `ConversationService.start_conversation()` creates a `ConversationManager` and saves it in **`_default_conversation_repo` (RAM)**. Each `/chat` turn extracts preferences with `MockLLMProvider`, marks provenance or `unknown_fields`, and upon completion writes to **`_default_profile_repo` (RAM)**.
2. **Comfort Assessment (`comfort.py`):**
   - `assess_destination_comfort()` calls `ComfortAssessmentService.assess()`, which resolves the profile (currently from in-memory `ProfileService`), runs `PersonalizedComfortEngine.assess_destination_comfort()`, and returns the score + reasons.
   - If `request.user_id` exists in the `users` DB table, `comfort.py` persists the record to **`comfort_assessments` in SQLite/PostgreSQL** via `PostgresAssessmentRepository`.
   - `GET /api/v1/comfort/history` queries `comfort_assessments` ordered by `created_at DESC`.
3. **Bookmarks (`destinations.py`):** `POST /saved` and `DELETE /saved/{id}` persist directly to `saved_destinations` via `PostgresDestinationRepository`.
4. **Feedback (`feedback.py`):** `FeedbackService` currently saves submissions to **`_default_feedback_repo` (RAM)**.
