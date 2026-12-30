# 06 — Complete File-by-File Explanation

This reference documents every significant source, config, artifact, and test file across the entire project based on direct inspection of `src/`, `legacy/`, `tests/`, `reports/` on disk and `backend/`, `frontend/`, `artifacts/` in commit `a6c735b`.

---

## 1. Root & Configuration Files

| File | Responsibility & Implementation | Status |
|---|---|---|
| [`README.md`](./../README.md) | Main project documentation covering architecture, ML metrics, Phase 5/6/A matrices, and quick-start commands. | Complete (`[ON DISK]`) |
| [`pyproject.toml`](./../pyproject.toml) | Defines `crowdsense` metadata, pytest discovery (`testpaths = ["tests", "backend/tests"]`, `pythonpath = ["."]`), and Ruff rules (`line-length = 100`, `ignore = ["B008"]`). | Complete (`[ON DISK]`) |
| [`requirements.txt`](./../requirements.txt) | Lists 22 core ML/FastAPI/SQLAlchemy/test packages; **missing** `argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, `ruff`. | Incomplete (`[ON DISK]`) |
| `.env.example` | Root env template updated in Phase A (`APP_ENV=development`, `DATABASE_URL=sqlite:///./crowdsense_dev.db`). | Complete (`[IN a6c735b]`) |
| `backend/.env.example` | Legacy/backend template still defaulting example URLs to PostgreSQL + `RATE_LIMIT_PER_MINUTE=60` (unused setting). | Complete (`[IN a6c735b]`) |
| `docker-compose.yml` | Defines `postgres:16-alpine` bound to `127.0.0.1:5432` with healthcheck and `postgres_data` volume. | Complete (`[IN a6c735b]`) |
| `.gitignore` | Ignores `.env*`, `*.db`, `*.sqlite*`, `data/raw/`, `data/interim/`, `frontend/dist/`, `*.pth`, `*.pkl`. Contains duplicate block at end; `data/processed/*.parquet` doesn't match `data/processed/footfall/`. | Functional / Needs cleanup (`[IN a6c735b]`) |
| `crowdsense_dev.db` | Auto-generated SQLite dev DB (152 KB) holding 8 migrated tables and Phase A audit records. | Local runtime file (`[IGNORED / ON DISK]`) |

---

## 2. Core ML & Personalization Modules (`src/`) — `[ALL ON DISK]`

### `src/data/footfall/`
- **`ingest_dublin.py`** (`194` lines): Downloads 4 Smart Dublin CSVs (`locations` + `counts_2023/2024/2025`), verifies SHA-256 checksums, parses `DD/MM/YYYY HH:MM` timestamps, filters out directional `IN`/`OUT` sub-columns (`load_locations`, `parse_dublin_counts_file`, `run_dublin_ingestion`), melts wide tables to long format, strips supplier notes via regex, and saves `dublin_footfall_hourly.parquet` + `dublin_footfall_sample.csv`. **Status:** Complete.
- **`footfall_eda.py`** (`124` lines): Reads the processed Parquet file and writes `reports/footfall/eda_summary.json` plus 4 Matplotlib/Seaborn charts (`hourly_footfall_profile.png`, `heat_calendar.png`, `top_locations_volume.png`, `monthly_seasonality.png`). Note: its saved `eda_summary.json` reflects an earlier 2023–2024 run (`692,945` rows). **Status:** Complete.

### `src/features/`
- **`footfall_features.py`** (`115` lines): Defines `FEATURE_COLUMNS` (`17` features: 10 calendar/trigonometric + 4 lags `lag_1h/2h/24h/168h` + 3 prior rolling stats `rolling_mean_6h/24h`, `rolling_std_24h`). `engineer_time_series_features()` groups by `location_name` and applies `.shift(1)` before rolling windows to guarantee zero future leakage. `create_chronological_splits()` splits Train (`2023–2024`), Validation (`H1 2025`), and Held-Out Test (`H2 2025`). **Status:** Complete.

### `src/evaluation/`
- **`regression_metrics.py`** (`86` lines): `calculate_regression_metrics()` computes `MAE`, `RMSE`, `R2`, `WAPE` (primary footfall metric immune to night-time zeros), `sMAPE`, and `MAPE`; `calculate_per_location_metrics()` breaks down error per Dublin corridor. **Status:** Complete.
- **`crowd_counting_metrics.py`** (`37` lines): `calculate_crowd_metrics()` calculates `MAE`, `RMSE`, `MAPE`, `max_error`, and `min_error` across image headcount arrays. **Status:** Complete.

### `src/models/footfall/`
- **`baselines.py`** (`59` lines): Implements non-parametric benchmarks (`predict_persistence`, `predict_daily_seasonal_naive`, `predict_weekly_seasonal_naive`) and `evaluate_baselines()`. **Status:** Complete.
- **`train.py`** (`174` lines): Trains `HistGradientBoostingRegressor` and `XGBRegressor` across 5 targets (`target_h1/h3/h6/h12/h24`), picks champion by Val MAE, computes validation `q10`/`q90` residuals, evaluates on H2 2025 test data, and writes `footfall_evaluation_metrics.json`, `multi_horizon_metrics.json`, and `forecast_actual_vs_pred.png`. **Gap:** Only saves `target_h1` to `footfall_model.joblib` (discards trained `h3/h6/h12/h24` models). **Status:** Complete with multi-horizon artifact limitation.
- **`predict.py`** (`128` lines): `FootfallPredictor` loads `footfall_model.joblib` and `h1_meta` `q10`/`q90` (`-248.38`, `+232.21`). `predict_next_hours()` constructs causal lags from `recent_counts`, builds calendar features for `current_timestamp + horizon_hours`, predicts footfall, and returns CI bounds. **Limitation:** Uses the `h1` model and `h1` quantiles for all requested horizons (`1–24h`). **Status:** Complete.

### `src/data/crowd_vision/` & `src/models/crowd_vision/`
- **`density_map.py`** (`130` lines): `generate_fixed_gaussian_density_map()` (normalizes sum to preserve exact head count), `generate_knn_adaptive_density_map()` (`KDTree`), and `parse_mat_annotation()`. **Status:** Complete.
- **`ingest_qnrf.py`** (`195` lines): `UCFQNRFDataset` PyTorch `Dataset`, `create_synthetic_calibration_sample()` (synthetic colored rectangles + `.mat` points), and `inspect_qnrf_dataset()`. **Status:** Complete.
- **`csrnet.py`** (`72` lines): `CSRNet(nn.Module)` combining VGG-16 `features[:23]` (`1/8` resolution) + 6 dilated conv layers (`dilation=2`) + `1x1` conv head. **Status:** Complete architecture.
- **`train.py`** (`156` lines): `train_csrnet_model()` trains CSRNet on calibration images (12 epochs, Adam `lr=1e-5`, `MSELoss(reduction="sum")` vs `1/8`-scaled `*64` GT density map) and saves `csrnet_checkpoint.pth` (`186.16 MB`) + `crowd_vision_metadata.json`. **Limitation:** Never run on full UCF-QNRF GPU benchmark; uses synthetic calibration data. **Status:** Prototype complete.
- **`predict.py`** (`117` lines): `CrowdVisionPredictor` loads checkpoint (falls back to unweighted network if missing), resizes input to `(512, 512)`, runs forward pass, sums density map for `estimated_people_count`, and encodes a `jet` Matplotlib PNG overlay as `data:image/png;base64,...`. **Status:** Prototype complete.

### `src/personalization/`
- **`profile_schema.py`** (`95` lines): Enums (`CrowdTolerance`, `PersonalSpacePreference`, `NoiseTolerance`, `QueueTolerance`, `EnvironmentType`, `TimePreference`, `PreferenceSource`) and Pydantic `PersonalComfortProfile`. **Status:** Complete.
- **`question_strategy.py`** (`121` lines): Holds 6 `ONBOARDING_QUESTIONS` (`Q1`–`Q6`) and `QuestionStrategy.get_next_question()`. **Status:** Complete.
- **`conversation_manager.py`** (`196` lines): `MockLLMProvider` (keyword rules + `"skip"` handling) and `ConversationManager` (tracks `dialogue_history`, `asked_question_ids`, `preference_sources`, `unknown_fields`, and compiles `summary_text`). **Limitation:** Hardcodes `MockLLMProvider`; no live LLM client. **Status:** Complete in mock mode.
- **`comfort_engine.py`** (`198` lines): `PersonalizedComfortEngine.assess_destination_comfort()` applies discrete footfall (`<500`, `<1500`, `<3500`, `>=3500`) and visual (`<20`, `<60`, `<140`, `>=140`) thresholds against user/activity tolerances + `-20` penalty for `NEEDS_LARGE_BUFFER`, returning `INSUFFICIENT_DATA` honestly when no crowd inputs are provided. **Status:** Complete.
- **`recommendations.py`** (`85` lines): `QuieterTimeRecommender` loops candidate horizons using `FootfallPredictor` + `PersonalizedComfortEngine` and ranks windows by highest match score then lowest count. **Status:** Complete.
- **`feedback_schema.py`** (`35` lines): Defines `ReportedCrowdExperience` (`much_quieter`, `just_right`, `more_crowded`, `extremely_crowded`) and `UserVisitFeedback`. **Status:** Complete.

---

## 3. FastAPI Backend (`backend/`) — `[IN a6c735b / DELETED FROM DISK]`

### Core, Database & Middleware
- **`app/core/config.py`** (`168` lines): Pydantic `Settings` + `validate_and_resolve_database_url()` (defaults to SQLite in dev/test, rejects missing/SQLite URLs in production) + `masked_database_url`.
- **`app/core/security.py`** (`292` lines): Argon2id password hashing, password strength validator, SHA-256 `hash_token`, HS256 JWT encode/decode, `get_current_user` (Bearer JWT, plus `X-User-ID` / `"dev_user"` fallback in dev/test), `require_authenticated_user`, `get_current_active_user`, and `verify_user_ownership`.
- **`app/core/exceptions.py`** (`131` lines) & **`app/core/logging.py`** (`47` lines): Custom exceptions (`CrowdSenseException`, `ModelUnavailableException`, etc.) and `SecurityRedactingFormatter` (note: redacting loop inside `format()` has a `pass` stub!).
- **`app/database/base.py`, `session.py`, `dependencies.py`**: Cross-dialect `JSONBType`, `get_engine()` (`NullPool` + `check_same_thread=False` + `PRAGMA foreign_keys=ON` for SQLite; `QueuePool` + `pool_pre_ping` for Postgres), `sanitize_db_url()`, `check_database_connectivity()`, and per-request commit/rollback `get_db_session()`.
- **`app/main.py`** (`143` lines): `create_application()` mounts CORS, `RequestIDMiddleware`, exception handlers, root `/`, `/health`, `/ready`, and `api_router`; `lifespan` runs `init_database_schema()` (`alembic.command.upgrade("head")` on SQLite dev).
- **`app/middleware/request_id.py`, `error_handling.py`**: Injects `X-Request-ID` and converts domain, 422, HTTP, SQLAlchemy `OperationalError` (503), and unhandled errors into a uniform JSON envelope.

### Models (`backend/app/models/` — 8 files) & Alembic (`backend/alembic/`)
- ORM models: `UserModel`, `UserProfileModel`, `ConversationModel`, `ConversationMessageModel`, `VisitFeedbackModel`, `SavedDestinationModel`, `ComfortAssessmentModel`, `RefreshTokenModel`.
- Migration: `alembic/env.py` (reads `Settings.DATABASE_URL` or CLI override with `render_as_batch=is_sqlite`) and `versions/001_initial_schema.py` (creates all 8 tables, unique constraints, indexes, and `downgrade()`).

### Repositories (`backend/app/repositories/`)
- `interfaces.py` & `memory.py`: Abstract interfaces and transient in-memory stores for conversations, profiles, and feedback.
- `postgres/*.py` (7 adapters): `PostgresUserRepository`, `PostgresRefreshTokenRepository`, `PostgresProfileRepository` *(contains `QueueTolerance.MODERATE_WAIT` fallback bug)*, `PostgresConversationRepository`, `PostgresDestinationRepository`, `PostgresAssessmentRepository`, `PostgresFeedbackRepository`.

### Services & Routers (`backend/app/services/` & `backend/app/api/v1/endpoints/`)
- **`auth_service.py` + `auth.py`**: Complete registration, login, rotation, reuse revocation, logout, and `/me` CRUD wired to PostgreSQL/SQLite.
- **`destination_service.py` + `destinations.py`**: Loads 41 Dublin destinations from `data/raw/footfall/dublin_counter_locations.csv`; `/saved` endpoints wired to `PostgresDestinationRepository`.
- **`footfall_service.py` + `forecast.py` & `crowd_vision_service.py` + `vision.py` & `model_registry.py`**: Validates inputs, lazily loads `FootfallPredictor` / `CrowdVisionPredictor`, serves predictions and model status.
- **`comfort_service.py`, `recommendation_service.py`, `comfort.py`**: `/assess` saves history via `PostgresAssessmentRepository`, `/history` reads from DB; **bug**: profile lookup goes through `ProfileService` (in-memory).
- **`conversation_service.py` + `onboarding.py`, `profile_service.py` + `profiles.py`, `feedback_service.py` + `feedback.py`**: **All 3 still wired to `InMemory*Repository` singletons instead of `get_db_session` + Postgres adapters.**

---

## 4. Frontend Application (`frontend/`)

- **Configs (`package.json`, `vite.config.ts`, `vitest.config.ts`, `tailwind.config.js`, `tsconfig*.json` — `[IN a6c735b]`):** Vite dev server on `:5173` with `/api` proxy to `:8000`, Tailwind semantic tokens, strict TypeScript.
- **Core App (`App.tsx`, `main.tsx`, `AuthContext.tsx`, `MockModeContext.tsx`, `routes/*`):** Auth state persistence, route protection, global query client, and mock-mode toggle.
- **Services (`services/*.ts` — `[ON DISK]`):** `client.ts` (Axios + refresh queue), `mockData.ts`, and 8 domain API wrappers (`auth`, `comfort`, `destinations`, `feedback`, `forecast`, `onboarding`, `profiles`, `vision`).
- **UI Components (`components/` — `[IN a6c735b]`):** Primitives (`Badge`, `Button`, `Card`, `Input`, `Modal`, `Skeleton`), layout (`PublicLayout`, `DashboardLayout`, `Navbar`, `Sidebar`, `Footer`), feedback (`EmptyState`, `ErrorBoundary`, `MockModeBanner`), and charts (`ComfortGauge` SVG ring, `ForecastChart` Recharts composed chart).
- **12 Pages (`pages/`):** `public/*`, `settings/`, `vision/` (`[ON DISK]`); `comfort/`, `dashboard/`, `explore/`, `history/`, `onboarding/`, `profile/` (`[IN a6c735b]`). *(See Document 13 for the 6 live API contract mismatches across these pages.)*

---

## 5. Legacy, Tests & Reports

- **`legacy/` (`[ON DISK]` except gitignored `.pkl`):** Archived Flask prototype (`app_flask.py`), synthetic CSV generator (`dataset_synthetic.py`), SMOTE+RandomForest trainer (`train_synthetic.py`), evaluator (`test_synthetic.py`), and `context_crowd_comfort.csv` (1,000 rows).
- **`tests/` (`[ON DISK]` — 24 tests):** `test_data_ingestion.py` (6 tests), `test_ml_engines.py` (9 tests), `test_personalization.py` (9 tests).
- **`backend/tests/` (`[IN a6c735b]` — 81 pytest tests + 2 CLI scripts):** `conftest.py` (shared in-memory SQLite test harness + mock ML predictors), 15 `test_*.py` suites, plus `verify_postgresql_live.py` and `verify_phaseA_local_runtime.py`.
- **`frontend/src/tests/` (`[ON DISK]` — 11 tests):** `Badge.test.tsx` (2), `Button.test.tsx` (4), `ComfortGauge.test.tsx` (3), `client.test.ts` (2).
- **`reports/` (`[ON DISK]` — 36 files):** Phase 2–6, Master Audit, and Phase A audit markdown files, metrics JSONs, and 6 EDA/forecast PNG plots.
