# 10 — API Documentation

The FastAPI backend (`backend/app/main.py` + `backend/app/api/v1/api.py`, inspected in `a6c735b`) registers **37 HTTP routes** (**3 root routes** + **34 versioned routes under `/api/v1`**).

---

## 1. Middleware, Validation & Error Handling

1. **CORS (`main.py`):** Allows origins in `Settings.CORS_ORIGINS` (`http://localhost:3000`, `127.0.0.1:3000`, `http://localhost:5173`, `127.0.0.1:5173`), `allow_credentials=True`, all methods/headers.
2. **Request Correlation (`middleware/request_id.py`):** Reads incoming `X-Request-ID` header or generates a UUIDv4, stores it on `request.state.request_id`, and returns `X-Request-ID` on every response.
3. **Standardized Error Envelope (`middleware/error_handling.py`):**
   Every error (domain exception, `422` validation failure, HTTP error, SQLAlchemy `OperationalError` -> `503 DATABASE_UNAVAILABLE`, unhandled `500`) is formatted uniformly as:
   ```json
   {
     "error": {
       "code": "VALIDATION_ERROR",
       "message": "Human-readable explanation",
       "request_id": "uuid-...",
       "details": {}
     }
   }
   ```
   *(Exception: `HTTPException` raised directly inside `security.py` / `auth_service.py` passes through FastAPI's `StarletteHTTPException` handler which puts `exc.detail` inside `error.message`.)*
4. **Authentication Dependencies (`core/security.py`):**
   - `require_authenticated_user`: Requires valid `Authorization: Bearer <access_token>` (used by `/auth/me`).
   - `get_current_active_user`: Accepts Bearer JWT; in `APP_ENV=development|test`, also accepts `X-User-ID` header or falls back to unauthenticated `id="dev_user"` (enforced `401` in `production`).
   - `verify_user_ownership`: Raises `403 Forbidden` if `current_user.is_authenticated` and target `user_id != current_user.id`.

---

## 2. Root & Health Endpoints (`main.py`, `health.py`)

| Method & Path | Auth | Request / Response Summary |
|---|---|---|
| `GET /` | Public | API name, version, tagline, links (`/docs`, `/openapi.json`, `/health`, `/ready`, `/api/v1`). |
| `GET /health` & `GET /api/v1/health` | Public | `HealthResponse` (`status: "healthy"`, `application`, `version`, `environment`). |
| `GET /ready` & `GET /api/v1/ready` | Public | `ReadinessResponse`: checks `ModelRegistry` artifact existence AND executes `SELECT 1` DB probe (`database: { connected, dialect, database, latency_ms, error }`). |
| `GET /api/v1/system/status` | Public | Diagnostic view with masked DB URL (`user:***`), paths, model statuses, upload limits (`10 MB`), and supported horizons `[1, 3, 6, 12, 24]`. |

---

## 3. Authentication Endpoints (`/api/v1/auth`)

| Method & Path | Auth | Request Model | Response (`Status`) |
|---|---|---|---|
| `POST /register` | Public | `UserRegisterRequest` (`email`, `password` $\ge 8$ chars, optional `username`) | `TokenResponse` (`201`) |
| `POST /login` | Public | `UserLoginRequest` (`email`, `password`) | `TokenResponse` (`200`) |
| `POST /refresh` | Refresh JWT | `RefreshTokenRequest` (`refresh_token`) | `TokenResponse` (`200`, rotates old token; revokes all sessions on reuse) |
| `POST /logout` | Refresh JWT | `RefreshTokenRequest` (`refresh_token`) | Empty (`204 No Content`) |
| `GET /me` | Bearer JWT (`require_authenticated_user`) | — | `UserResponse` (`200`) |
| `PATCH /me` | Bearer JWT (`require_authenticated_user`) | `UserUpdateRequest` (`username`, `email`) | `UserResponse` (`200`) |
| `DELETE /me` | Bearer JWT (`require_authenticated_user`) | — | Empty (`204 No Content`, cascades user data) |

---

## 4. Forecasting & Vision Endpoints (`/api/v1/forecast`, `/api/v1/vision`)

| Method & Path | Auth | Request Payload | Response Summary |
|---|---|---|---|
| `GET /forecast/locations` | Public | — | `list[DestinationResponse]` (41 Dublin corridors) |
| `POST /forecast/predict` | Public | `ForecastRequest` (`location_name`, `target_timestamp` ISO, `horizon_hours` in `[1,3,6,12,24]`, `recent_counts` non-empty, optional `sensor_id`) | `ForecastResponse` (`forecasted_pedestrians`, `confidence_interval_low/high`, `uncertainty_method`, dataset period `2023–2025`, `limitations`) |
| `GET /forecast/model-status` | Public | — | `ForecastModelStatusResponse` (`XGBoost Footfall Regressor`, path, status, horizons, coverage end) |
| `POST /vision/estimate` | Public | `multipart/form-data`: `file` (JPEG/PNG/WebP $\le 10$MB, $\ge 32\times32$), `generate_heatmap: bool` | `VisionEstimateResponse` (`estimated_people_count`, `density_heatmap` Base64 PNG URI, `inference_latency_ms`, `evaluation_status: "prototype"`, `limitations`) |
| `GET /vision/model-status` | Public | — | `VisionModelStatusResponse` (`CSRNet Dilated CNN`, `evaluation_status: "prototype"`, `training_stage: "calibration_suite_only"`, `disclaimer`) |

---

## 5. Destinations, Comfort, Profiles, Onboarding & Feedback

| Prefix & Path | Method | Auth | Request / Response Notes | Persistence |
|---|---|---|---|---|
| `/destinations` | `GET` | Public | Returns all 41 verified corridors (`DestinationResponse`) | Read-only CSV |
| `/destinations/search?q=...` | `GET` | Public | Case-insensitive filter on `name` or `sensor_channel_name` | Read-only CSV |
| `/destinations/{destination_id}` | `GET` | Public | Single corridor metadata or `404` | Read-only CSV |
| `/destinations/saved` | `POST` | Active User | `SavedDestinationCreate` (`destination_reference`) -> `SavedDestinationResponse` (`201`) | **DB (`saved_destinations`)** |
| `/destinations/saved` | `GET` | Active User | Lists user's bookmarked corridors | **DB (`saved_destinations`)** |
| `/destinations/saved/{saved_id}` | `DELETE` | Active User | Removes bookmark owned by user (`204` or `404`) | **DB (`saved_destinations`)** |
| `/comfort/assess` | `POST` | Public* | `ComfortAssessmentRequest` -> `ComfortAssessmentResponse` (`0–100` score, status, reasons, `model_versions`) | **Writes DB (`comfort_assessments`)** if `user_id` is in `users` |
| `/comfort/history` | `GET` | Active User | Paginated `limit`, `offset` -> `list[AssessmentRecordResponse]` | **DB (`comfort_assessments`)** |
| `/comfort/quieter-times` | `POST` | Public | `QuieterTimeRequest` -> `QuieterTimeResponse` (`best_recommended_time`, `all_evaluated_windows`) | Stateless ML |
| `/onboarding/start` | `POST` | Active User | `OnboardingStartRequest` -> `OnboardingStartResponse` | **RAM (`memory.py`)** |
| `/onboarding/chat` | `POST` | Active User | `OnboardingChatRequest` -> `OnboardingChatResponse` | **RAM (`memory.py`)** |
| `/onboarding/{conversation_id}` | `GET` | Active User | Inspect dialogue state (`403` if different user) | **RAM (`memory.py`)** |
| `/onboarding/{conversation_id}/complete` | `POST` | Active User | Finalizes profile -> `OnboardingCompleteResponse` | **RAM (`memory.py`)** |
| `/profiles/{user_id}` | `GET/PUT/PATCH` | Active User | CRUD on `PersonalComfortProfile` (`403` if cross-user) | **RAM (`memory.py`)** |
| `/profiles/{user_id}/summary` | `GET` | Active User | Returns `ProfileSummaryResponse` | **RAM (`memory.py`)** |
| `/feedback/submit` | `POST` | Active User | `FeedbackSubmitRequest` (`visit_timestamp`, `reported_experience`) -> `FeedbackSubmitResponse` | **RAM (`memory.py`)** |
| `/feedback/history/{user_id}` | `GET` | Active User | Lists user feedback dicts (`403` if cross-user) | **RAM (`memory.py`)** |

*\*Note: External runtime APIs — Zero external runtime APIs are called during normal HTTP request serving (only `src/data/footfall/ingest_dublin.py` hits `data.smartdublin.ie` offline during dataset download).*
