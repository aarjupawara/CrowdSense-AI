# CrowdSense AI — Personal Interview Preparation & Technical Study Guide

> **How to use this guide:** Read Sections 1–9 slowly to master every concept in your project from first principles. Practice Sections 10–12 out loud before interviews so you can explain both what works **and** what is still pending with total honesty and confidence. Keep Section 13 as your 10-minute pre-interview cheat sheet.

---

## 1. Project Explanation (In Simple English)

### What is CrowdSense AI?
CrowdSense AI (*"Know before you go. Go where you feel comfortable."*) is a full-stack web application that predicts pedestrian crowd levels and turns them into **personalized comfort recommendations**.

### Why did I build it?
I started with a simple prototype that used fake synthetic CSV data and a single Random Forest model in Flask (`legacy/`). I realized real crowd comfort isn't one-size-fits-all: 1,500 people per hour on Grafton Street feels fun to an extrovert shopping with friends, but stressful to someone who dislikes tight personal space or loud noise. So I rebuilt the system around real urban sensor data, multi-horizon forecasting, a computer vision prototype, and user-specific comfort profiles.

### What problem does it solve & who would use it?
- **Problem:** Existing crowd trackers only show generic numbers ("busy" vs "not busy") without explaining *why* or adapting to different people and activities.
- **Users:** Sensory-sensitive individuals, neurodivergent visitors, solo travelers, tourists, or everyday commuters in Dublin deciding **whether** and **when** to visit a street corridor.

### What makes it different & what are its honest limitations?
- **What makes it different:** It separates **objective crowd estimates** (pedestrian flow / visible image count) from **subjective comfort profiles** (crowd, space, noise, queues, activity overrides) and reports missing factors honestly instead of faking precision.
- **Honest limitations:**
  1. Footfall data comes from a **historical open dataset (2023–2025)** — it is not a live real-time camera feed.
  2. CSRNet computer vision is currently a **calibration prototype** (trained on 4 synthetic calibration images on CPU, not benchmarked on the full 4.55 GB UCF-QNRF dataset).
  3. Three backend routers (`/onboarding`, `/profiles`, `/feedback`) still use in-memory storage, and live PostgreSQL + live frontend-to-backend integration still need to be wired and tested end-to-end.

---

## 2. Complete System Architecture & Data Flow

```text
User Browser (React 19 + TypeScript on :5173)
   ├── Login / Register / Dashboard / Explore / Comfort / Crowd Vision / Profile / History
   ├── Axios Client (adds Authorization: Bearer <JWT>, auto-refreshes expired tokens)
   └── MockMode Toggle (uses mockData.ts offline OR calls live FastAPI)
         │
         ▼  HTTP / JSON (+ multipart image upload for vision)
FastAPI Backend (:8000 /api/v1)
   ├── Middleware: RequestIDMiddleware (X-Request-ID) + Global Error Handlers
   ├── Security: Argon2id password check + PyJWT Bearer verification
   ├── Database Layer (SQLAlchemy 2.0 + Alembic):
   │      ├── SQLite crowdsense_dev.db (auto-migrated dev default)
   │      └── PostgreSQL 16 (strictly required in APP_ENV=production)
   └── ML & Personalization Services:
          ├── Engine 1: XGBoost FootfallPredictor (footfall_model.joblib)
          ├── Engine 2: PyTorch CSRNet CrowdVisionPredictor (csrnet_checkpoint.pth - Prototype)
          └── Engine 3: Deterministic PersonalizedComfortEngine & ConversationManager
```

**How components communicate:**
1. The React app stores the user's JWT tokens in `localStorage` and sends JSON requests via Axios (`frontend/src/services/client.ts`) to `http://localhost:8000/api/v1` (with CORS enabled in `backend/app/core/config.py`).
2. FastAPI validates incoming payloads using Pydantic schemas, authenticates the user via `core/security.py`, runs SQL queries via SQLAlchemy `Session` or invokes lazy-loaded ML models via `ModelRegistry`, and returns structured JSON (or a unified `{ "error": ... }` envelope on failure).

---

## 3. Technology Stack Explained

| Technology | What It Is | Why I Used It | Where It Is Used | Alternatives |
|---|---|---|---|---|
| **Python 3.12** | High-level programming language | Best ecosystem for ML (`xgboost`, `torch`, `pandas`) + modern async APIs | `src/`, `backend/`, `tests/` | Node.js/Go (worse ML ecosystem) |
| **FastAPI** | Modern Python REST framework | Built-in Pydantic v2 validation, speed, automatic Swagger `/docs` | `backend/app/main.py`, `api/v1/` | Flask (`legacy/`), Django REST |
| **XGBoost** | Gradient-boosted decision tree library | Strong accuracy on tabular time-series lag features, fast CPU inference | `src/models/footfall/train.py`, `predict.py` | LightGBM, CatBoost, LSTM |
| **PyTorch + TorchVision** | Deep learning framework | Needed to define custom dilated CNN (`CSRNet`) + load VGG-16 conv layers | `src/models/crowd_vision/` | TensorFlow/Keras |
| **SQLAlchemy 2.0** | Python SQL toolkit & ORM | Type-annotated models (`Mapped`), works across both SQLite & PostgreSQL | `backend/app/models/`, `repositories/` | Raw `psycopg`, Tortoise ORM, Prisma |
| **Alembic** | Database migration tool | Version-controls table schemas (`001_initial_schema.py`) with SQLite batch mode | `backend/alembic/` | Flyway, Liquibase, raw SQL scripts |
| **SQLite / PostgreSQL 16** | Relational databases | SQLite allows zero-config local runs; Postgres 16 gives production concurrency & native UUID/JSONB | `crowdsense_dev.db`, `docker-compose.yml` | MySQL, MariaDB |
| **Argon2id + PyJWT** | Password hashing & stateless auth tokens | Argon2id resists GPU cracking; JWT enables stateless Bearer API auth + rotation | `backend/app/core/security.py` | bcrypt, OAuth2 session cookies |
| **React 19 + TypeScript 7** | UI library + statically typed JS | Component reuse + catch data type bugs at compile time | `frontend/src/` | Next.js, Vue, Svelte |
| **Vite 8 & Tailwind CSS 3** | Frontend bundler & utility CSS | Sub-second dev HMR + fast clean styling without writing huge CSS files | `frontend/vite.config.ts`, `tailwind.config.js` | Webpack, CSS Modules |
| **TanStack Query & Recharts** | Data fetching cache & SVG charts | Handles loading/error states cleanly; renders forecast curves + CI bands | `frontend/src/pages/`, `ForecastChart.tsx` | Redux Toolkit/RTK Query, Chart.js |
| **Docker Compose** | Local container orchestrator | Reproducible Postgres 16 container setup (when Docker is installed) | `docker-compose.yml` | Local Postgres installer, Podman |

---

## 4. Machine Learning Concepts (Footfall Forecasting)

- **Supervised Learning & Regression:** We give the model labeled historical examples `(features -> actual pedestrian count)` and train it to predict a continuous number (pedestrians/hour), rather than a class label.
- **Time-Series Forecasting:** Predicting future observations ordered in time (`t + 1h`, `+3h`, `+6h`, `+12h`, `+24h`). Unlike random tabular data, **you cannot shuffle rows randomly** because tomorrow cannot predict yesterday.
- **Features & Labels (`src/features/footfall_features.py`):**
  - *Labels (`targets`):* `pedestrian_count` shifted forward (`shift(-1)` for `target_h1`, up to `shift(-24)`).
  - *Features (17 total):* Calendar numbers (`hour`, `day_of_week`, `month`, `is_weekend`), **cyclical sin/cos encodings** (so hour 23 is mathematically close to hour 0!), **lag features** (`lag_1h`, `lag_2h`, `lag_24h`, `lag_168h` = same hour last week), and **rolling statistics** (`rolling_mean_6h`, `rolling_mean_24h`, `rolling_std_24h`).
- **Train / Validation / Test Split (`create_chronological_splits`):**
  - Train: **Jan 2023 – Dec 2024** (`454,703` samples at 1h)
  - Validation: **Jan – Jun 2025** (`99,214` samples — used to pick XGBoost vs HistGradientBoosting and compute residual quantiles)
  - Held-Out Test: **Jul – Dec 2025** (`85,989` samples — untouched until final scoring)
- **Data Leakage & How We Prevented It:** Data leakage happens if future information sneaks into training features. We prevented it in two ways: (1) splitting strictly by calendar date, and (2) running `grouped.shift(1)` **before** `.rolling(...)` so the target hour `t` itself never leaks into `rolling_mean_24h`.
- **Evaluation Metrics (`src/evaluation/regression_metrics.py`):**
  - **MAE (`138.28` at 1h):** Average absolute error — *"on average, predictions are off by ~138 pedestrians/hour."*
  - **RMSE (`327.83` at 1h):** Square root of mean squared error — penalizes large sudden crowd spikes much more than MAE.
  - **$R^2$ (`0.8598` at 1h):** Proportion of variance in footfall explained by the model (`1.0` is perfect; `0.86` means 86% of hourly variation is captured).
  - **WAPE (`24.33%` at 1h):** Total error divided by total actual footfall (`sum(|y - y_hat|) / sum(y)`). Better than plain MAPE because late-night `0`-count hours blow up division in MAPE!
- **Model Serialization & Inference:** Saved via `joblib.dump()` to `artifacts/footfall/footfall_model.joblib` (`712.7 KB`). `FootfallPredictor` loads it once via `ModelRegistry` and builds a single 17-feature DataFrame row from `recent_counts` to predict. *(Honest note: `train.py` only saved the 1h model artifact, so `predict.py` currently reuses that 1h model for 3h–24h requests.)*

---

## 5. Computer Vision Concepts (CSRNet)

- **Crowd Counting:** Estimating the total number of people in an image.
- **Why Density Maps Instead of Object Detection (YOLO/Bounding Boxes)?** In dense crowds, heads are tiny (only a few pixels wide) and heavily occluded (people standing behind each other). Bounding-box detectors miss heavily overlapping faces, whereas **density maps** turn each annotated head dot `(x, y)` into a small blurry Gaussian bump whose total pixel sum equals the number of people: $\sum D(x,y) \approx N$.
- **How Ground-Truth Density Maps Are Made (`src/data/crowd_vision/density_map.py`):** Given human dot annotations from `.mat` files, we place impulses at `(x, y)` and smooth with a 2D Gaussian filter (either fixed `sigma=15` or KNN geometry-adaptive based on distance to nearest neighbors), normalizing so the sum equals `len(points)`.
- **CSRNet Architecture (`src/models/crowd_vision/csrnet.py`):**
  1. **Frontend (VGG-16 `features[:23]`):** First 10 convolutional layers of VGG-16 extract visual edges, textures, and head shapes, shrinking resolution by $8\times$ (`256x256 -> 32x32`).
  2. **Backend (6 Dilated Convolutions, `dilation=2`):** Normal convolutions look at adjacent $3\times 3$ pixels. **Dilated (atrous) convolutions** insert gaps (`dilation=2`) between filter weights so each layer sees a wider area (larger receptive field) **without** further shrinking the image or adding extra parameters!
  3. **Output Head (`1x1` Conv):** Outputs a single-channel 2D density map; `torch.sum(density_out)` gives the predicted count.
- **Preprocessing, Inference & Metrics:** Resize to `512x512`, normalize using ImageNet mean/std (`[0.485, 0.456, 0.406]`), run `torch.no_grad()`, render Matplotlib `jet` colormap Base64 PNG (`predict.py`). Evaluated with `MAE`, `RMSE`, `MAPE` (`crowd_counting_metrics.py`). *(Honest status: CPU calibration weights trained on 4 synthetic images -> `MAE 55.9` on 2 test samples; full UCF-QNRF GPU training not yet performed.)*

---

## 6. Backend & API Concepts

- **REST API & HTTP Methods:** Uses standard resource URLs and verbs (`GET` read, `POST` create/compute, `PUT` full replace, `PATCH` partial update, `DELETE` remove) under `/api/v1`.
- **FastAPI & Pydantic (`backend/app/schemas/`):** FastAPI reads Python type hints and Pydantic v2 models to automatically reject invalid inputs (`422`), serialize responses, and generate interactive Swagger UI at `/docs`.
- **Authentication vs. Authorization (`backend/app/core/security.py`):**
  - *Authentication ("Who are you?"):* Verifying email + Argon2id password on `/login` and checking signed JWT Bearer tokens (`require_authenticated_user`).
  - *Authorization ("What are you allowed to touch?"):* `verify_user_ownership()` checks `resource_owner_id == current_user.id` and raises `403 Forbidden` if User A tries to read or edit User B's profile/history. *(Note: in dev/test mode, `get_current_active_user` currently falls back to `dev_user` if no header is sent.)*
- **JWT & Refresh Token Rotation:** Access tokens expire in **15 minutes** (short window limits theft damage). Refresh tokens expire in **7 days**, are stored hashed (SHA-256) in `refresh_tokens`, and rotate on every `/auth/refresh` call. Reusing a previously revoked refresh token revokes **all** sessions for that user.
- **Password Hashing (`argon2-cffi`):** One-way memory-hard Argon2id hash (never encrypted/reversible!) prevents brute-force cracking even if DB leaks.
- **Dependency Injection (`Depends`):** FastAPI automatically provides `get_db_session`, `get_settings`, `get_model_registry`, and current user to route handlers, making unit test overrides (`conftest.py`) clean.
- **CORS & Error Handling:** `CORSMiddleware` lets `localhost:5173` call `localhost:8000`; `middleware/error_handling.py` catches domain, validation, HTTP, and SQL `OperationalError` (`503`) errors into one uniform JSON structure tagged with `X-Request-ID`.

---

## 7. Database Concepts

- **Relational Databases (SQLite vs PostgreSQL):**
  - **SQLite** stores the whole database in one file (`crowdsense_dev.db`), ideal for zero-setup local development.
  - **PostgreSQL 16** is a multi-user client-server RDBMS offering true concurrent writes (`QueuePool`), native `UUID` types, and indexable `JSONB` columns — strictly enforced in `APP_ENV=production`.
- **SQLAlchemy 2.0 ORM & Relationships:** Maps Python classes (`UserModel`, `UserProfileModel`, etc.) to SQL tables with `ForeignKey(..., ondelete="CASCADE")` so deleting a user cleanly removes their private profile, tokens, conversations, bookmarks, assessments, and feedback.
- **Repository Pattern (`repositories/interfaces.py`, `memory.py`, `postgres/`):** Separates business logic (`services/`) from raw SQLAlchemy queries so storage backends can be swapped cleanly. *(Honest gap: `auth`, `destinations/saved`, and `comfort/history` use DB repositories, while `onboarding`, `profiles`, and `feedback` routers still use `memory.py` in live runs.)*
- **Alembic Migrations:** Tracks DDL schema changes cleanly (`001_initial_schema.py`), using `render_as_batch=True` on SQLite so migrations stay compatible across dialects.
- **Connection Management (`session.py`, `dependencies.py`):** `NullPool` + `check_same_thread=False` + `PRAGMA foreign_keys=ON` for SQLite; `QueuePool` (`pool_size=5, max_overflow=10, pool_pre_ping=True`) for Postgres; per-request commit/rollback generator `get_db_session()`.

---

## 8. Frontend Concepts

- **Components, Props & State:** Reusable building blocks (`Button`, `Card`, `Badge`, `ComfortGauge`, `ForecastChart`) accept read-only inputs (`props`) and manage interactive UI values with React state.
- **Hooks:** `useState` (form fields/modals), `useEffect` (initial auth check on mount), `useRef` (file input & chat auto-scroll), `useContext` (`useAuth`, `useMockMode`), plus `useQuery`/`useMutation` from TanStack Query for server caching and loading/error skeletons.
- **Routing & Guards (`AppRoutes.tsx`):** `ProtectedRoute` checks `isAuthenticated` and redirects guests to `/login`; `PublicOnlyRoute` redirects logged-in users to `/dashboard`.
- **API Integration & Auth Flow:** Axios interceptor injects `Bearer` tokens automatically and queues concurrent `401` calls behind a single `/auth/refresh` request (`client.ts`).
- **Responsive UI & Error/Loading States:** Tailwind responsive breakpoints (`sm:`, `md:`, `lg:`), mobile slide-over sidebar (`DashboardLayout.tsx`), `Skeleton` loaders, `EmptyState`, and `ErrorBoundary`. *(Honest bug note: live API schema mismatches currently break 5+ pages when Mock Mode is off.)*

---

## 9. Step-by-Step Project Workflows (Actual Status Labeled)

1. **User Registration & Login (`COMPLETE`):** User submits form -> Zod validates -> `POST /api/v1/auth/register` or `/login` -> Argon2id hash/verify -> `users` & `refresh_tokens` saved in DB -> tokens saved in `localStorage` -> redirected to `/onboarding` or `/dashboard`.
2. **User Onboarding (`PARTIALLY COMPLETE — RAM-backed + DTO mismatch`):** Backend `ConversationManager` steps through `Q1–Q6`, extracts keywords via `MockLLMProvider`, handles `"skip"` in `unknown_fields`. However, live endpoint saves to RAM (`memory.py`), and frontend `onboarding.ts` expects mismatched keys.
3. **Footfall Forecasting (`COMPLETE in Backend/ML | PARTIAL in UI`):** `POST /api/v1/forecast/predict` validates Dublin location + horizon -> `FootfallPredictor` builds 17 features -> returns prediction + `q10`/`q90` interval + `2025-12-31` boundary notice. UI `DestinationDetailPage` currently passes hardcoded `recent_counts`, and `ForecastChart` renders synthetic ratios for `T-3h..T-1h`.
4. **Image Crowd Counting (`PROTOTYPE | UI mismatch`):** `POST /vision/estimate` verifies PIL image -> runs CPU calibration CSRNet -> returns count + Base64 heatmap URI + `PROTOTYPE` disclaimer. UI expects old field names (`estimated_head_count`, `heatmap_base64`).
5. **Comfort Recommendation (`PARTIAL`):** Backend `PersonalizedComfortEngine` scores conditions deterministically and logs `comfort_assessments` to DB. However, `ComfortService` looks up profiles in RAM instead of DB, and frontend `/comfort` page omits `footfall_forecast` and checks wrong status names.

---

## 10. 55 Interview Questions & Answers (Organized by Topic)

### Project Overview (Q1–Q4)
1. **Q: Explain CrowdSense AI in simple terms.**  
   A: It's a personalized crowd-comfort assistant. Instead of only telling everyone "this street is busy," it predicts pedestrian flow and matches it against your individual tolerances for crowds, personal space, noise, and queues.
2. **Q: What motivated you to rebuild the legacy prototype?**  
   A: The original `legacy/` Flask prototype used a 1,000-row synthetic CSV generated with `random` and had feature skew between training and Flask inference. I replaced it with 1.05M real Dublin sensor records, proper time-series validation, FastAPI + SQLAlchemy, and a React frontend.
3. **Q: Who is the target user?**  
   A: Anyone who wants to avoid stressful bottlenecks — especially sensory-sensitive people, planners choosing off-peak hours, or visitors comparing retail vs. dining comfort.
4. **Q: Is CrowdSense providing real-time live crowd counts?**  
   A: No, and the app explicitly discloses that. The Dublin footfall dataset covers Jan 2023 – Dec 31, 2025, and the vision module estimates counts only inside a user-uploaded photo.

### Architecture (Q5–Q8)
5. **Q: Walk me through the high-level architecture.**  
   A: Four layers: (1) React + TypeScript SPA frontend (`:5173`), (2) FastAPI REST API + JWT auth (`:8000/api/v1`), (3) `src/` ML/personalization modules loaded lazily via `ModelRegistry`, and (4) SQLAlchemy 2.0 + Alembic managing SQLite in dev and PostgreSQL 16 in production.
6. **Q: Why keep `src/` separate from `backend/`?**  
   A: Decoupling ML pipelines (`src/`) from web routing (`backend/`) means training scripts, feature builders, and unit tests run without booting FastAPI, and the backend simply wraps those Python services.
7. **Q: Why lazy-load ML models in `ModelRegistry`?**  
   A: Importing PyTorch and loading model files adds startup delay and memory overhead. Lazy loading lets `/health` respond fast while loading predictors on demand when forecast/vision endpoints are hit.
8. **Q: How does error handling work across the API?**  
   A: `RequestIDMiddleware` attaches a UUID `X-Request-ID` to every request, and `middleware/error_handling.py` catches domain errors, `422` validation errors, HTTP errors, and database `OperationalError` (`503`) into one uniform `{ "error": { code, message, request_id, details } }` JSON schema.

### Machine Learning & XGBoost (Q9–Q15)
9. **Q: Why did you choose XGBoost over a deep learning model like LSTM?**  
   A: For tabular hourly counts with 17 engineered calendar, lag, and rolling features, gradient-boosted trees (`XGBRegressor` / `HistGradientBoostingRegressor`) train quickly on CPU, handle non-linear thresholds cleanly, achieve $R^2 = 0.8598$ at 1h, and don't need GPU tuning like LSTMs.
10. **Q: What candidate models did you compare?**  
    A: Three non-parametric baselines (Persistence, Daily Seasonal Naive, Weekly Seasonal Naive), scikit-learn `HistGradientBoostingRegressor`, and `XGBRegressor`. XGBoost won validation MAE across all 5 horizons.
11. **Q: Explain MAE, RMSE, and $R^2$ using your actual numbers.**  
    A: At 1-hour horizon on H2 2025 held-out test data: MAE `138.28` means average error is ~138 pedestrians/hr; RMSE `327.83` is higher because squared errors penalize sudden peak spikes; $R^2 = 0.8598$ means the model explains ~86% of variance.
12. **Q: Why did you also compute WAPE (`24.33%`) instead of relying only on MAPE?**  
    A: Dublin sensors record `0` or near-zero pedestrians at 3 AM. In standard MAPE, dividing by tiny numbers explodes the percentage (`353.79%` even with `+1` smoothing!). WAPE divides total error by total footfall volume, giving a realistic error ratio.
13. **Q: How do you compute confidence intervals without retraining quantile models?**  
    A: Using empirical residual quantiles (`q10 = -248.38`, `q90 = +232.21`) measured from the H1 2025 validation errors (`actual - predicted`), creating an asymmetric 80% empirical coverage interval around point forecasts.
14. **Q: What happens at 24h vs 12h in your test results?**  
    A: Interestingly, 24h test MAE (`172.39`, $R^2=0.7468$) is *better* than 12h MAE (`192.02`, $R^2=0.7358$) because 24 hours returns to the same time of day (daily circadian rhythm), whereas 12 hours flips daytime to nighttime.
15. **Q: What bug or limitation exists in `predict.py` for 3h–24h forecasts?**  
    A: Even though `train.py` evaluated all 5 horizons, it only saved `target_h1` (`footfall_model.joblib`), so `predict.py` currently reuses the 1h model and `q10`/`q90` bounds for 3h–24h forecasts. Saving all 5 artifacts is on my immediate roadmap.

### Time-Series Forecasting (Q16–Q19)
16. **Q: Why can't you use random K-fold cross-validation here?**  
    A: Random splitting leaks future hours (e.g., Dec 2025) into training, artificially inflating accuracy. Instead, we split chronologically: 2023–2024 Train, H1 2025 Validation, H2 2025 Held-out Test.
17. **Q: How did you encode `hour`, `day_of_week`, and `month` cyclically?**  
    A: Using $\sin(2\pi x / P)$ and $\cos(2\pi x / P)$ so hour 23 (`23:00`) and hour 0 (`00:00`) sit smoothly next to each other instead of jumping from 23 to 0.
18. **Q: How did you prevent leakage inside rolling windows?**  
    A: By grouping per location and calling `grouped.shift(1)` *before* `.rolling(6)` and `.rolling(24)`. That guarantees the target hour itself never enters its own input features.
19. **Q: Why did 9,053 rows drop in the 2023–2024 split?**  
    A: Causal warm-up! `lag_168h` requires 7 full days (168 hours) of prior readings per location, plus 24h lag/rolling windows and target shifts, so early Jan rows and post-outage rows with `NaN` lags are cleanly excluded rather than imputed with future data.

### Computer Vision & CSRNet (Q20–Q25)
20. **Q: Why use CSRNet density maps instead of bounding-box detection (like YOLO)?**  
    A: In dense crowds, heads overlap and shrink to tiny pixel regions where bounding boxes fail. Density regression learns a spatial density surface whose integral equals total count.
21. **Q: Explain CSRNet's two halves.**  
    A: First, the first 10 conv layers of VGG-16 (`features[:23]`) extract visual features downsampled to `1/8` resolution. Second, 6 dilated conv layers (`dilation=2`) widen the receptive field without losing spatial map resolution, followed by a `1x1` conv layer.
22. **Q: What is dilated convolution in simple words?**  
    A: Standard $3\times 3$ filters look at 9 touching pixels. Dilated convolution with rate `2` spaces those 9 weights out with 1-pixel gaps, letting the filter cover a $5\times 5$ area at the same parameter cost without pooling away location detail.
23. **Q: How do you ensure ground-truth density maps preserve total head count?**  
    A: After smoothing point impulses with `gaussian_filter`, `density_map.py` normalizes the map (`density_map * (len(points) / sum_density)`) so its sum equals `len(points)`. And when downsampling GT maps by `1/8` during training, `train.py` multiplies by `64` (`8 * 8`) to conserve the integral sum.
24. **Q: How accurate is your CSRNet model today?**  
    A: It is honestly a **prototype**. `csrnet_checkpoint.pth` was trained on CPU for 12 epochs using 4 synthetic calibration images (`MAE 55.9` on 2 test images). Full UCF-QNRF (`1,535` images, `4.55 GB`) GPU training is still pending.
25. **Q: Why is `csrnet_checkpoint.pth` (186 MB) excluded from Git?**  
    A: GitHub strictly rejects individual files over `100 MB` (and warns above `50 MB`). So `.gitignore` excludes `*.pth`, and `train.py` / `CrowdVisionPredictor` document how to regenerate or host it externally.

### Personalization Engine (Q26–Q29)
26. **Q: Is your comfort decision engine an AI model or rule-based?**  
    A: It is **deterministic rule-based logic** (`PersonalizedComfortEngine`), by design! Using explicit density thresholds (`<500`, `<1500`, `<3500`, `>=3500`), user tolerance tiers, a `-20` space-buffer penalty, and `insufficient_data` guards ensures every score (`0–100`) is 100% explainable with zero hallucination.
27. **Q: How do you handle skipped questions in onboarding?**  
    A: When a user skips a question, `ConversationManager` logs the field in `profile.unknown_fields` rather than guessing a fake default, and marks provenance as `EXPLICIT_ANSWER` vs `USER_MANUAL_EDIT` when answered or edited.
28. **Q: How does `MockLLMProvider` work vs. a real LLM?**  
    A: Right now `ConversationManager` uses `MockLLMProvider` (local keyword matching) so onboarding runs deterministically with zero API cost. `LLM_PROVIDER` and `LLM_API_KEY` config slots are reserved, but a live Gemini/OpenAI integration has not been written yet.
29. **Q: How does `QuieterTimeRecommender` suggest better hours?**  
    A: It loops over candidate future horizons (`[1, 3, 6, 12, 24]`), runs `FootfallPredictor` + `PersonalizedComfortEngine` for each hour, and sorts by highest `match_score` and lowest predicted pedestrian count.

### FastAPI, REST & Authentication (Q30–Q37)
30. **Q: Why FastAPI over Flask?**  
    A: FastAPI uses Pydantic v2 for automatic request/response validation, native async/OpenAPI `/docs` generation, and clean `Depends()` dependency injection — solving the fragile manual form parsing seen in the `legacy/` Flask app.
31. **Q: Authentication vs. Authorization in your project?**  
    A: Authentication verifies identity via `POST /auth/login` (Argon2id check -> JWT Bearer token checked in `require_authenticated_user`). Authorization checks ownership via `verify_user_ownership()` so User A gets `403 Forbidden` if requesting User B's `/profiles/{user_id}` or `/history/{user_id}`.
32. **Q: Why Argon2id instead of SHA-256 for passwords?**  
    A: Fast hashes like SHA-256 can be brute-forced at billions of guesses/sec on GPUs. Argon2id is memory-hard (`memory_cost=65536 KiB`, `time_cost=3`), making brute force prohibitively slow. *(By contrast, SHA-256 IS fine for hashing high-entropy random JWT refresh tokens before DB storage.)*
33. **Q: How does your JWT access + refresh rotation work?**  
    A: Access JWTs expire in 15 minutes; refresh JWTs expire in 7 days and are tracked by `jti` in `refresh_tokens`. Calling `/auth/refresh` marks the old token `revoked_at` and issues a new pair.
34. **Q: What happens if someone replays an already-rotated refresh token?**  
    A: `AuthService.refresh()` sees `revoked_at is not None`, assumes token theft, and calls `revoke_all_for_user()` to terminate **every** active session for that account, returning `401`.
35. **Q: Difference between `/health` and `/ready`?**  
    A: `/health` only confirms the FastAPI process is alive. `/ready` checks ML model artifact existence AND runs a live `SELECT 1` database connectivity query, returning `degraded` if the DB drops.
36. **Q: How does password masking protect secrets in logs?**  
    A: `sanitize_db_url()` and `settings.masked_database_url` replace `://user:password@` with `://user:***@` before printing startup logs or `/api/v1/system/status`.
37. **Q: Any security gaps you noticed during your audit?**  
    A: Yes: non-auth protected routes use `get_current_active_user` (which falls back to `"dev_user"` in `development` mode), `config.py` doesn't reject the default dev `JWT_SECRET_KEY` in `production`, `SecurityRedactingFormatter` in `logging.py` is currently a stub, and rate limiting (`slowapi`) isn't wired yet.

### Database & SQLAlchemy (Q38–Q43)
38. **Q: Why use both SQLite and PostgreSQL?**  
    A: SQLite (`crowdsense_dev.db`) gives zero-config local development on any machine without installing Docker/Postgres, while `APP_ENV=production` strictly requires PostgreSQL 16 for multi-worker concurrency, `QueuePool`, native `UUID`, and `JSONB`.
39. **Q: How do you prevent silent fallback to SQLite in production?**  
    A: A Pydantic `@model_validator` in `backend/app/core/config.py` checks `APP_ENV == "production"` and immediately raises `ValueError` if `DATABASE_URL` is missing, at the placeholder, or contains `"sqlite"`.
40. **Q: How does SQLAlchemy handle UUIDs and JSON across SQLite and Postgres?**  
    A: `sa.Uuid(as_uuid=True)` and a custom `JSONBType = JSON().with_variant(postgresql.JSONB(), "postgresql")` in `backend/app/database/base.py`.
41. **Q: Why does SQLite need `check_same_thread=False` and `PRAGMA foreign_keys=ON`?**  
    A: FastAPI runs sync DB dependencies on a threadpool, which triggers SQLite's thread check unless `check_same_thread=False` is set; and SQLite disables foreign-key `ON DELETE CASCADE` by default unless `PRAGMA foreign_keys=ON` runs on connect.
42. **Q: Explain the Repository Pattern in `backend/app/repositories/`.**  
    A: Abstract interfaces (`interfaces.py`) decouple services from storage, with `memory.py` for transient tests and `postgres/*.py` for SQLAlchemy persistence. *(Wait — be honest: `auth`, `destinations/saved`, and `comfort/history` use DB repos, while `onboarding`, `profiles`, and `feedback` routers still need wiring from `memory.py` to Postgres repos!)*
43. **Q: Has PostgreSQL 16 been tested live?**  
    A: Not yet against a live Postgres server — `verify_postgresql_live.py` is written, but Docker/Postgres wasn't available locally, so DB tests currently ran on SQLite and Alembic SQL generation.

### Frontend & Integration (Q44–Q48)
44. **Q: How does Axios handle expired access tokens seamlessly?**  
    A: When a request gets `401`, `client.ts` sets `isRefreshing = true`, queues concurrent failed requests in `failedQueue`, sends `/auth/refresh` once, updates `localStorage`, and replays all queued requests with the new token.
45. **Q: Why did you build a Mock Mode (`MockModeContext`)?**  
    A: So UI components can be demonstrated or developed offline with a clear warning banner. However, developing against `mockData.ts` caused 6 schema mismatches against the real FastAPI endpoints that I discovered during audit and listed for immediate alignment.
46. **Q: How does TanStack Query improve UX?**  
    A: It caches fetched destinations, profiles, and history (`staleTime: 5 min`), drives loading skeletons, and invalidates queries (`['saved-destinations']`) after mutations so bookmarks update instantly.
47. **Q: Why use Zod + React Hook Form?**  
    A: Client-side validation mirrors backend password complexity rules (`>=8 chars`, letter + digit/symbol) so users get instant inline errors before hitting the server.
48. **Q: What failed when auditing live Frontend ↔ Backend alignment?**  
    A: Several pages expect mock-shaped fields (`corridor_type` on `/destinations`, `estimated_head_count` / `heatmap_base64` on `/vision`, `initial_message` on `/onboarding`, missing `visit_timestamp` + wrong feedback enums on `/history`, missing `footfall_forecast` on `/comfort`). Fixing these DTO mismatches is top priority.

### Testing, Deployment & Limitations (Q49–Q55)
49. **Q: What tests currently exist and pass?**  
    A: Prior to the Dec 5 working-tree deletion (`git restore .` needed), all `105` pytest tests (ML, API, DB, auth) and `11` frontend Vitest tests passed, plus `ruff`, `oxlint`, and `tsc --noEmit` had 0 errors. On the current incomplete disk tree, `20/24` tests in `tests/` pass (4 fail only because `.parquet`/`.joblib` are missing on disk).
50. **Q: Why does `TestClient` hang inside a restricted Windows sandbox?**  
    A: Starlette's `TestClient` uses `anyio.from_thread.start_blocking_portal` with socketpair IPC between threads, which blocks under restricted sandbox socket rules; running unsandboxed passes all tests.
51. **Q: What happens if a database outage occurs while FastAPI is running?**  
    A: `/ready` returns `application_ready: false` (`overall_status: "degraded"`), and SQLAlchemy `OperationalError` is caught globally in `error_handling.py` returning HTTP `503 DATABASE_UNAVAILABLE` with no credentials leaked.
52. **Q: Why isn't the app deployed to the cloud yet?**  
    A: Production `Dockerfile`s, CI/CD workflows, live PostgreSQL verification, and fixing the live UI↔API schema mismatches remain before cloud deployment.
53. **Q: What happens if someone runs `pip install -r requirements.txt` on a fresh machine right now?**  
    A: `requirements.txt` currently omits `argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, and `ruff`, so installing only `requirements.txt` will raise `ModuleNotFoundError` until those 5 lines are added.
54. **Q: How did you verify persona differentiation in testing?**  
    A: `tests/test_personalization.py` feeds identical `high_crowd_context` (`2,800` pedestrians/hr + `95` visible people) into a `PEACEFUL_ONLY` profile vs a `HIGH_TOLERANCE` profile and asserts sharply divergent scores and statuses.
55. **Q: What would you do if given one more month on this project?**  
    A: Week 1: Wire the 3 RAM endpoints to Postgres, fix all 6 frontend DTO mismatches, and add Playwright E2E tests. Week 2: Save/load per-horizon XGBoost models (`3h–24h`), train CSRNet on full UCF-QNRF with cloud GPU, and replace synthetic chart points with real historical series. Week 3: Add Gemini LLM onboarding adapter behind `LLM_PROVIDER`, rate limiting, and live Postgres verification. Week 4: Containerize with Docker, add GitHub Actions CI, and deploy.

---

## 11. Difficult Interviewer Questions & Honest Model Answers

- **"Wait — is your personalization system really 'AI'?"**  
  *"The forecasting (`XGBoost`) and vision (`CSRNet`) layers are ML/DL models, while the comfort decision engine (`PersonalizedComfortEngine`) is intentionally deterministic rule-based logic. We chose transparent rules over a black-box classifier because users need clear, auditable explanations (`reasons` and `unavailable_factors`) for why a location suits or exceeds their tolerances."*
- **"How do I know your forecast doesn't leak future information?"**  
  *"Two guarantees in `src/features/footfall_features.py`: first, `create_chronological_splits()` separates 2023–2024 train, H1 2025 validation, and H2 2025 held-out test strictly by timestamp; second, all rolling means and standard deviations run on `grouped.shift(1)` so the target hour `t` never touches its own inputs. Unit test `test_lag_features_zero_leakage` asserts exact index shifts."*
- **"Can you show me the live website working with PostgreSQL right now?"**  
  *"Locally I engineered dual-mode DB support with SQLite auto-migration (`crowdsense_dev.db`) and strict production guards rejecting SQLite. However, live PostgreSQL 16 verification (`verify_postgresql_live.py`) hasn't run yet because Docker/Postgres isn't installed on my dev machine, and during my final self-audit I identified 6 frontend↔backend DTO mismatches and 3 RAM-backed endpoints that I'm aligning next."*

---

## 12. Honest Speaking Guide (For Incomplete Areas)

| Feature | What I Implemented | What I Tested | What Is Pending / How to Say It |
|---|---|---|---|
| **CSRNet Vision** | Full VGG-16 + 6 dilated conv layers, Gaussian density maps, Base64 heatmap API | Tensor shapes `(B,1,H/8,W/8)`, count conservation, CPU calibration run (`12` epochs) | *"It's a verified prototype trained on synthetic calibration images; full UCF-QNRF benchmark accuracy requires GPU training."* |
| **PostgreSQL 16** | 8 SQLAlchemy 2.0 models, Alembic `001` migration, 7 Postgres repositories, `docker-compose.yml` | SQLite integration, offline Alembic SQL, restart persistence | *"Schema and repos are Postgres-ready and tested on SQLite; live Postgres execution awaits a running Postgres instance."* |
| **Onboarding / Profiles / Feedback** | Full schemas, Dialogue manager, Postgres repositories | Unit tests for repos & endpoints | *"Auth, bookmarks, and comfort history hit the database; onboarding, profiles, and feedback routers still need `get_db_session` wired instead of `memory.py`."* |
| **Frontend Live Integration** | 12 React + TypeScript pages, JWT refresh queue, Vitest component tests | Vitest (`11/11`), Oxlint, `tsc`, Mock Mode UI | *"The UI shell and auth interceptor are built, and my code audit caught 6 JSON field mismatches against live FastAPI that I'm aligning before live E2E testing."* |

---

## 13. Last-Minute Revision Sheet (10-Minute Cheat Sheet)

- **30-Second Intro:**  
  *"I built CrowdSense AI, a personalized crowd-comfort platform that helps people know if a destination fits their individual sensory tolerances before going. It combines an XGBoost multi-horizon pedestrian forecaster trained on 1.05M real Dublin footfall records, a prototype PyTorch CSRNet crowd-density estimator, and a deterministic comfort-scoring engine served through a FastAPI + SQLAlchemy backend and a React + TypeScript frontend."*
- **2-Minute Explanation Structure:** Problem (same crowd feels different to different people) -> 3 Engines (Dublin XGBoost `138.28` MAE / `0.8598` $R^2$ at 1h; CSRNet `PROTOTYPE`; Deterministic Comfort Score + Quieter Times) -> Backend/Security (34 `/api/v1` endpoints, Argon2id, JWT rotation + replay detection, dual SQLite/Postgres with Alembic) -> Frontend (12 React routes, Axios `401` queue, Recharts) -> Honest state & next fixes.
- **Numbers to Remember:** `1,052,064` Dublin records (`2023–2025`), `41` corridors, `17` causal features, 1h XGBoost Test MAE `138.28` (beats Persistence `150.53`), RMSE `327.83`, $R^2 = 0.8598$, WAPE `24.33%`, `q10=-248.38 / q90=+232.21`, `8` SQLAlchemy tables, `15m` access / `7d` refresh JWT.
- **20 Rapid-Fire Q&As:**
  1. *Dataset?* Smart Dublin footfall (`2023–2025`, CC-BY 4.0).
  2. *ML model?* XGBoost Regressor (`HistGradientBoosting` runner-up).
  3. *Why WAPE?* Avoids division-by-zero blowup on night `0`-count hours.
  4. *Leakage prevention?* Chronological split + `shift(1)` before `.rolling()`.
  5. *CSRNet frontend?* VGG-16 `features[:23]` (`1/8` resolution).
  6. *Why dilated conv?* Larger receptive field without shrinking spatial resolution.
  7. *CSRNet status?* `PROTOTYPE` (4 calibration images on CPU).
  8. *Comfort scorer type?* Deterministic threshold rules (transparent, zero hallucination).
  9. *Password hash?* Argon2id (`argon2-cffi`).
  10. *Refresh token theft defense?* Revoked token reuse revokes all user sessions.
  11. *Cross-user protection?* `verify_user_ownership()` -> `403 Forbidden`.
  12. *Prod SQLite protection?* `Settings` `@model_validator` raises `ValueError`.
  13. *SQLite FK quirk?* Requires `PRAGMA foreign_keys=ON` listener + `check_same_thread=False`.
  14. *ORM portability?* `sa.Uuid` + custom `JSONBType` variant.
  15. *Health vs Ready?* `/health` = process alive; `/ready` = models + live DB `SELECT 1`.
  16. *Frontend 401 handling?* Axios interceptor queues requests behind single `/auth/refresh`.
  17. *3 Strongest Wins?* Zero-leakage 1.05M-row XGBoost pipeline; Argon2id/JWT rotation backend; dual SQLite/Postgres Alembic architecture.
  18. *3 Honest Gaps?* 3 routers still on RAM (`memory.py`); 6 live FE↔BE DTO mismatches; live Postgres & full UCF-QNRF GPU training pending.
  19. *Largest gitignored file?* `csrnet_checkpoint.pth` (`186.16 MB` > GitHub 100 MB limit).
  20. *Immediate first command on disk today?* `git restore .` (recovers the 149 files committed in `a6c735b` deleted from disk on Dec 5).
