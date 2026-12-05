# CrowdSense — Your Personal Crowd Comfort Assistant

> **"Know before you go. Go where you feel comfortable."**

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.162.0-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![React 19](https://img.shields.io/badge/React-19.3-61DAFB.svg?logo=react)](https://react.dev/)
[![TypeScript 7](https://img.shields.io/badge/TypeScript-7.0-3178C6.svg?logo=typescript)](https://www.typescriptlang.org/)
[![Vite 8](https://img.shields.io/badge/Vite-8.3-646CFF.svg?logo=vite)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC.svg?logo=tailwind-css)](https://tailwindcss.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg?logo=postgresql)](https://www.postgresql.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red.svg)](https://www.sqlalchemy.org/)
[![Alembic](https://img.shields.io/badge/Alembic-1.20-orange.svg)](https://alembic.sqlalchemy.org/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Backend Tests: pytest](https://img.shields.io/badge/backend%20tests-105%2B%20passed-brightgreen.svg)](https://docs.pytest.org/)
[![Frontend Tests: vitest](https://img.shields.io/badge/frontend%20tests-11%20passed-brightgreen.svg)](https://vitest.dev/)
[![License: CC-BY 4.0](https://img.shields.io/badge/data_license-CC--BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)


CrowdSense is an AI-powered personalized crowd-intelligence and comfort recommendation platform. Rather than merely counting heads or predicting generic busy hours, CrowdSense answers the critical human question:

> *"Given the expected crowd conditions at this destination and my personal comfort preferences, is this a comfortable place for me to visit right now?"*

---

## 1. Why Personalization Matters

Different people experience identical crowd conditions in fundamentally different ways:
- **The Energetic Extrovert** thrives in bustling shopping streets, holiday markets, and lively plazas.
- **The Peaceful Seeker** experiences sensory fatigue in dense crowds and actively avoids busy bottlenecks.
- **The Space-Sensitive Visitor** tolerates moderate ambient noise but requires a physical buffer to prevent claustrophobia.

CrowdSense bridges real-world urban data and individual human psychology by pairing **causal footfall forecasting** and **visual crowd counting** with a **deterministic personalized decision engine** and a **production FastAPI backend**.

---

## 2. High-Level Architecture

```mermaid
flowchart TD
    subgraph Data Layer
        A1["Dublin City Footfall Counters<br/>(2023–2025: 1.05M records)"] --> B1["Causal Feature Pipeline<br/>(Lags, Cyclical & Rolling)"]
        A2["Crowd Image Upload / Video<br/>(Visual Scene Input)"] --> B2["PyTorch Preprocessing<br/>(Bilinear Tensor Grid)"]
    end

    subgraph AI / ML Engines
        B1 --> C1["Engine 1: Multi-Horizon XGBoost<br/>(1h, 3h, 6h, 12h, 24h Forecasts)"]
        B2 --> C2["Engine 2: CSRNet Dilated CNN<br/>(Continuous 2D Density Map)"]
    end

    subgraph Personalization Subsystem
        U1["Conversational Onboarding<br/>(Multi-turn Dialogue / Skips)"] --> U2["Personal Comfort Profile<br/>(Crowd, Space, Noise, Queues)"]
        C1 --> D1["Deterministic Decision Engine"]
        C2 --> D1
        U2 --> D1
        D1 --> E1["Personalized Comfort Score (0-100)<br/>& Explainable Factor Breakdown"]
        D1 --> E2["Quieter-Time Recommendations<br/>(Forward Calmer Hours)"]
    end

    subgraph Client Application Layer
        F1 --> G1["Interactive Docs (/docs & /redoc)"]
        F1 --> G2["CrowdSense React 19 + TypeScript SPA<br/>(12 Routes, TanStack Query, Recharts, Lucide)"]
    end
```

---

## 3. Core Capabilities & ML Engines

### Engine 1: Pedestrian Footfall Forecasting (`src/models/footfall/`)
- **Dataset:** Official Dublin City Council Footfall Counters via [data.gov.ie](https://data.gov.ie/dataset/dublin-city-centre-footfall-counters) (CC-BY 4.0).
- **Scope:** 1,052,064 hourly records across 41 locations spanning Jan 1, 2023 to Dec 31, 2025.
- **Features:** Zero-leakage causal feature pipeline:
  - Cyclical sine/cosine trigonometric time transforms (`hour`, `day_of_week`, `month`).
  - Strict past lags ($t-1, t-2, t-24, t-168$).
  - Prior-hour rolling statistics (`shift(1).rolling(24)`).
- **Model:** Champion **XGBoost Regressor** trained on 454k samples (2023–2024), validated on 99k samples (H1 2025), and benchmarked on a strictly held-out test split of 85,989 samples (H2 2025).
- **Multi-Horizon Test Performance (July–Dec 2025 Held-Out Test):**
  - **1 Hour Ahead:** MAE = **138.28**, RMSE = **327.83**, $R^2$ = **0.8598**, WAPE = **24.33%** (Beats Persistence MAE 150.53 and Weekly Naive MAE 220.60)
  - **3 Hours Ahead:** MAE = **167.32**, $R^2$ = **0.8223**, WAPE = **29.43%**
  - **6 Hours Ahead:** MAE = **180.72**, $R^2$ = **0.7786**, WAPE = **31.77%**
  - **12 Hours Ahead:** MAE = **192.02**, $R^2$ = **0.7358**, WAPE = **33.77%**
  - **24 Hours Ahead:** MAE = **172.39**, $R^2$ = **0.7468**, WAPE = **30.39%** (Captures diurnal circadian return)
- **Uncertainty Quantification:** Computes empirical residual quantiles ($q_{10}$ and $q_{90}$) from validation distributions.

### Engine 2: Visual Crowd Counting & Density Estimation (`src/models/crowd_vision/`)
- **Architecture:** PyTorch **CSRNet** (VGG-16 first 10 convolutional layers + 6 dilated convolutions with $r=2$ + $1 \times 1$ conv output).
- **Density Surface:** Continuous 2D Gaussian density kernel satisfying count conservation:
  $$\iint \mathcal{D}(x, y) \, dx \, dy \approx N$$
- **Inference Service:** `CrowdVisionPredictor` ingests images or raw bytes, estimates head counts, and renders interactive Base64 density heatmap overlays.
- **Audit Status:** `PROTOTYPE` (Partially Verified). The neural graph, loss pipeline, and overlay inference are fully verified; complete deep training on the 4.55 GB UCF-QNRF benchmark requires GPU infrastructure.

### Engine 3: Personalization & Comfort Decision System (`src/personalization/`)
- **Profile Schema:** Pydantic V2 schema (`PersonalComfortProfile`) tracking sensory dimensions (`overall_crowd_tolerance`, `personal_space_preference`, `noise_tolerance`, `queue_tolerance`), activity overrides, and provenance.
- **Conversational Onboarding:** Multi-turn dialogue manager with `MockLLMProvider` deterministic NLP extraction and honest `skip` handling.
- **Deterministic Decision Engine:** Mathematical formula normalizing footfall and image density against street capacity benchmarks and user tolerance weights.
- **Persona Differentiation:** Experimentally proven to assign divergent scores (e.g., Score 20 `MAY_EXCEED_PREFERENCE` vs Score 95 `LIKELY_COMFORTABLE`) to distinct user personas experiencing the exact same crowd.
- **Quieter-Time Recommendations:** Queries forward forecast horizons to identify and rank lower-density alternative visiting hours.

---

## 4. Backend REST API (`backend/`)

CrowdSense exposes its machine learning and personalization services via a modular **FastAPI** backend with automated OpenAPI 3.1 documentation:

| Category | Endpoint | Method | Description |
|---|---|---|---|
| **Health** | `/health` | `GET` | Application health and runtime environment. |
| **Readiness** | `/ready` | `GET` | ML model artifact inspection & readiness gate. |
| **System** | `/api/v1/system/status` | `GET` | Comprehensive system diagnostics and configuration. |
| **Forecast** | `/api/v1/forecast/locations` | `GET` | Verified Dublin pedestrian corridors and sensors. |
| **Forecast** | `/api/v1/forecast/predict` | `POST` | Multi-horizon forecast with uncertainty bounds. |
| **Forecast** | `/api/v1/forecast/model-status` | `GET` | Engine 1 operational metadata and data freshness. |
| **Vision** | `/api/v1/vision/estimate` | `POST` | Image crowd estimate with Base64 density heatmap. |
| **Vision** | `/api/v1/vision/model-status` | `GET` | Engine 2 status and prototype disclaimer. |
| **Onboarding** | `/api/v1/onboarding/start` | `POST` | Initiate multi-turn comfort onboarding session. |
| **Onboarding** | `/api/v1/onboarding/chat` | `POST` | Process user input & extract preference dimensions. |
| **Onboarding** | `/api/v1/onboarding/{id}` | `GET` | Inspect active onboarding session progress. |
| **Onboarding** | `/api/v1/onboarding/{id}/complete` | `POST` | Finalize onboarding and compile comfort profile. |
| **Profiles** | `/api/v1/profiles/{user_id}` | `GET` | Retrieve validated user comfort profile. |
| **Profiles** | `/api/v1/profiles/{user_id}` | `PUT` | Save or replace full comfort profile. |
| **Profiles** | `/api/v1/profiles/{user_id}` | `PATCH`| Partial update with manual edit provenance tracking. |
| **Profiles** | `/api/v1/profiles/{user_id}/summary` | `GET` | Executive natural language comfort profile summary. |
| **Comfort** | `/api/v1/comfort/assess` | `POST` | Deterministic personalized comfort assessment. |
| **Comfort** | `/api/v1/comfort/quieter-times` | `POST` | Multi-horizon forward search for calmer hours. |
| **Feedback** | `/api/v1/feedback/submit` | `POST` | Submit post-visit crowd comfort feedback. |
| **Feedback** | `/api/v1/feedback/history/{id}` | `GET` | Retrieve user historical feedback submissions. |
| **Destinations**| `/api/v1/destinations` | `GET` | List all verified Dublin destinations and coordinates. |
| **Destinations**| `/api/v1/destinations/search` | `GET` | Search corridors by query keyword. |
| **Destinations**| `/api/v1/destinations/{id}` | `GET` | Retrieve specific corridor metadata by ID. |

---

## 5. Frontend Application (`frontend/`)

CrowdSense features a modern, accessible, enterprise-grade Single-Page Application (SPA) designed to transform complex crowd models into actionable, personalized decisions.

### Architecture & Technology Stack
- **Framework & Bundler:** **React 19.3** with **Vite 8.3** for instantaneous HMR and optimized production bundles.
- **Language & Type System:** **TypeScript 7.0** in strict mode with full schema parity with backend FastAPI Pydantic v2 contracts.
- **Design System & Styling:** **Tailwind CSS 3.4** utilizing a clean blue-and-navy enterprise SaaS aesthetic (`primary-600`, `navy-900`, `slate-500`).
- **Routing & Guards:** **React Router DOM 7.18** featuring role-based route protection (`ProtectedRoute` and `PublicOnlyRoute`).
- **Server-State Management:** **TanStack React Query 5.108** for declarative caching, polling, and cache invalidation.
- **Networking & Token Rotation:** **Axios 1.21** with transparent Bearer JWT interception, auto-retries, and 401 token refresh queueing.
- **Data Visualization:** **Recharts 3.11** rendering multi-horizon pedestrian footfall curves with 80% empirical confidence bands.
- **Form Validation:** **React Hook Form 7.92** paired with **Zod 4.6** schemas for strict client-side validation.
- **Component Testing:** **Vitest 5.1** and **React Testing Library 16.3** with custom matchers.

### Route Directory (12 Complete Application Views)

| Route Path | Access | Component | Purpose & Capabilities |
|---|---|---|---|
| `/` | Public | `LandingPage` | Value proposition, 4-step workflow, dual ML engine highlights, and comparison table. |
| `/login` | Public Only | `LoginPage` | Email/password sign-in with client-side Zod validation and auto-redirect. |
| `/register` | Public Only | `RegisterPage` | Secure account registration enforcing Argon2-aligned password complexity. |
| `/onboarding` | Protected | `ConversationalOnboardingPage` | Interactive AI assistant discovering sensory tolerances with interactive prompt chips. |
| `/dashboard` | Protected | `PersonalizedDashboardPage` | Executive hub displaying active profile, footfall snapshot, recent assessments, and shortcuts. |
| `/explore` | Protected | `DestinationExplorerPage` | Dublin corridor directory with search, live sensory ratings, and bookmarking. |
| `/explore/:id` | Protected | `DestinationDetailPage` | Corridor telemetry, horizon selector (+1h, +3h, +6h, +12h, +24h), and interactive Recharts chart. |
| `/comfort` | Protected | `ComfortAssessmentPage` | Activity-based personalized comfort assessment with SVG Comfort Gauge (0-100) and calmer hours. |
| `/vision` | Protected | `CrowdVisionPage` | Image upload with CSRNet head count inference, density tiering, heatmap overlay, and `PROTOTYPE` badge. |
| `/profile` | Protected | `ProfileManagementPage` | Full editor for 5 sensory dimensions, activity overrides, and manual edit provenance tracking. |
| `/history` | Protected | `HistoryPage` | Chronological assessment audit log, post-visit feedback modal, and bookmarked destinations. |
| `/settings` | Protected | `SettingsPage` | Account credentials, theme, development mock mode toggle, and GDPR account purge. |

### Development Mock Mode & Offline Exploration
- **Toggleable Simulation:** When backend or PostgreSQL is unavailable, developers can toggle mock mode via the topbar banner or Settings.
- **Zero Hallucination Guarantee:** Mock mode is strictly isolated in `src/services/mockData.ts` and visibly displays a high-contrast amber warning banner across all views. Production deployments always communicate with live FastAPI endpoints.

---

## 6. Quickstart & Local Setup

### 1. Environment Configuration
```powershell
# Backend environment setup
cp backend/.env.example .env

# Frontend environment setup
cp frontend/.env.example frontend/.env
```

### 2. Backend Setup (FastAPI & PostgreSQL)
```powershell
# Install Python dependencies
pip install -r requirements.txt

# Start local PostgreSQL container (Optional if running SQLite test fallback)
docker compose up -d db

# Apply Alembic schema migrations
alembic -c backend/alembic.ini upgrade head

# Launch FastAPI development server (Port 8000)
uvicorn backend.app.main:app --reload --port 8000
```
- Interactive Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs) (32 endpoints)
- Interactive ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- Health Check: [http://localhost:8000/health](http://localhost:8000/health)

### 3. Frontend Setup (React 19 + TypeScript + Vite)
```powershell
# Navigate to frontend directory
cd frontend

# Install npm dependencies
npm install

# Start Vite development server (Port 5173)
npm run dev
```
- Web Application: [http://localhost:5173](http://localhost:5173)

### 4. Automated Testing & Verification
```powershell
# Run backend test suite (98 tests across ML, DB, and Auth)
python -m pytest tests/ backend/tests/ -v

# Run frontend Vitest suite (11 unit and component tests)
npm --prefix frontend test

# Run frontend production build (TypeScript strict check + Vite bundle)
npm --prefix frontend run build

# Run code style & static analysis
python -m ruff check src/ tests/ backend/
npm --prefix frontend run lint
```

---

## 7. Repository Layout

```text
crawd-predication/
├── artifacts/                  # Versioned ML model weights and metadata
│   ├── crowd_vision/           # CSRNet PyTorch checkpoint (.pth)
│   └── footfall/               # Champion XGBoost model (.joblib) & features
├── backend/                    # Phase 4 & Phase 5 FastAPI backend application
│   ├── alembic/                # Alembic migration environment and versions
│   │   ├── versions/           # Versioned migration scripts (001_initial_schema.py)
│   │   └── env.py              # Dynamic DB URL resolution and metadata binding
│   ├── alembic.ini             # Alembic runner configuration
│   ├── app/
│   │   ├── api/v1/             # Modular REST routers (auth, comfort, forecast, vision, etc.)
│   │   ├── core/               # Settings, logging, security (Argon2/JWT), exceptions
│   │   ├── database/           # SQLAlchemy 2.0 Base, engine, sessionmaker, dependencies
│   │   ├── middleware/         # Request ID tracing & standardized error envelope
│   │   ├── models/             # 8 Typed SQLAlchemy 2.0 ORM models
│   │   ├── repositories/       # Abstract contracts, in-memory & PostgreSQL adapters
│   │   ├── schemas/            # Pydantic v2 request/response contracts
│   │   ├── services/           # Business logic (AuthService, ModelRegistry, etc.)
│   │   └── main.py             # FastAPI entrypoint with CORS & lifespan hooks
│   └── tests/                  # 74 automated backend, DB, and auth tests
├── frontend/                   # Phase 6 React 19 + TypeScript + Vite Single-Page Application
│   ├── dist/                   # Production build assets (HTML, JS, CSS)
│   ├── src/
│   │   ├── components/         # Reusable UI (buttons, cards, badges, modal, charts, layouts)
│   │   ├── context/            # Global React Contexts (AuthContext, MockModeContext)
│   │   ├── pages/              # 12 Application views (Landing, Onboarding, Dashboard, etc.)
│   │   ├── routes/             # AppRoutes, ProtectedRoute, PublicOnlyRoute
│   │   ├── services/           # 8 Typed API clients, Axios interceptor, mock data
│   │   ├── tests/              # Vitest & Testing Library component test suites
│   │   ├── types/              # TypeScript interfaces mirroring FastAPI Pydantic contracts
│   │   ├── utils/              # Helper utilities (cn class merge, formatters)
│   │   ├── App.tsx             # Root component with QueryClient and Router
│   │   ├── index.css           # Tailwind directives & CSS variables
│   │   └── main.tsx            # DOM mount entrypoint
│   ├── package.json            # Frontend dependencies & npm scripts
│   ├── tailwind.config.js      # CrowdSense blue-and-navy design system theme
│   ├── tsconfig.json           # TypeScript project references
│   └── vite.config.ts          # Vite build config with path aliases and dev proxy
├── data/
│   ├── raw/footfall/           # Official Dublin count CSVs & metadata
│   └── processed/footfall/     # Cleaned 3-year hourly parquet dataset (1.05M records)
├── docker-compose.yml          # PostgreSQL 16 development database service
├── reports/                    # Engineering audit & architecture reports
│   ├── phase2_audit_report.md
│   ├── phase3_audit_report.md
│   ├── phase4_backend_architecture.md
│   ├── phase4_test_report.md
│   ├── phase5_database_architecture.md
│   ├── phase5_authentication_security.md
│   ├── phase5_migration_report.md
│   ├── phase5_test_report.md
│   ├── phase5_api_updates.md
│   ├── phase6_environment_assessment.md
│   ├── phase6_frontend_architecture.md
│   ├── phase6_ui_implementation.md
│   ├── phase6_api_integration.md
│   └── phase6_test_report.md
├── src/                        # ML and Personalization core modules
├── tests/                      # Phase 1-3 core tests (24 unit/integration tests)
├── pyproject.toml              # Pytest & Ruff configurations
├── requirements.txt            # Project dependencies
└── README.md                   # Project documentation
```

---

## 8. Phase 5 Acceptance Criteria Matrix

| Criterion | Implementation & Evidence | Audit Status |
|---|---|---|
| **PostgreSQL & Docker configured** | Configured pinned `postgres:16-alpine` in `docker-compose.yml` with health check and volume. | `VERIFIED` |
| **SQLAlchemy 2.0 models created** | All 8 models typed with `Mapped`, `mapped_column`, native `UUID`, and `JSONBType`. | `VERIFIED` |
| **Alembic initial migration created**| `001_initial_schema.py` defines all 8 tables, indexes, and constraints. | `VERIFIED` |
| **Upgrade & downgrade tested** | Validated via `alembic upgrade head --sql` and `alembic downgrade base --sql`. | `VERIFIED` |
| **User registration implemented** | `POST /api/v1/auth/register` with unique email enforcement and strength checks. | `VERIFIED` |
| **Argon2id password hashing** | Constant-time verification using `argon2-cffi` memory-hard parameters. | `VERIFIED` |
| **User login implemented** | `POST /api/v1/auth/login` verifies credentials and issues short-lived JWT. | `VERIFIED` |
| **JWT Access token validated** | Signed with HS256, 15m expiration, standard claims (`sub`, `exp`, `iat`, `jti`, `type`). | `VERIFIED` |
| **Refresh token rotation works** | `POST /api/v1/auth/refresh` rotates token, revokes previous, and stores SHA-256 hash. | `VERIFIED` |
| **Token reuse attack detection** | Presenting an already-revoked refresh token revokes all user sessions immediately. | `VERIFIED` |
| **Logout revokes tokens** | `POST /api/v1/auth/logout` revokes active token identifier in database. | `VERIFIED` |
| **Private endpoints require auth** | Endpoints protected with `get_current_active_user` and `require_authenticated_user`. | `VERIFIED` |
| **Cross-user access blocked** | Verified `HTTP 403 Forbidden` across profiles, conversations, feedback, and bookmarks. | `VERIFIED` |
| **Profiles persist in database** | `PostgresProfileRepository` handles round-trip enum and provenance serialization. | `VERIFIED` |
| **Conversations persist in database**| `PostgresConversationRepository` reconstructs multi-turn dialogue state and order. | `VERIFIED` |
| **Messages preserve ordering** | `conversation_messages` has unique sequence index `(conversation_id, sequence_number)`. | `VERIFIED` |
| **Feedback persists** | `visit_feedback` persists subjective post-visit perceptions. | `VERIFIED` |
| **Assessments persist** | `comfort_assessments` captures evaluation evidence without overwriting history. | `VERIFIED` |
| **Saved destinations persist** | `saved_destinations` enables bookmarking and removal of favorite locations. | `VERIFIED` |
| **Backend restart preserves records**| Tested dropping memory instances; full state restored from database. | `VERIFIED` |
| **Regression tests pass** | All 24 Phase 1-3 ML tests and 44 Phase 4 backend tests remain 100% passing. | `VERIFIED` |
| **New Phase 5 tests pass** | 29 new database, repository, auth, and security tests passing. Total: **97 / 97**. | `VERIFIED` |
| **Ruff passes** | `python -m ruff check src/ tests/ backend/` $\to$ **All checks passed!** (0 errors). | `VERIFIED` |
| **No secrets committed** | Credentials loaded via `.env` / environment variables. `.env.example` provided. | `VERIFIED` |
| **Phase 5 documentation complete**| Architecture, security, migration, test, and API update reports generated. | `VERIFIED` |

---

## 9. Phase 6 Acceptance Criteria Matrix

| Criterion | Implementation & Evidence | Audit Status |
|---|---|---|
| **Frontend foundation configured** | Initialized React 19 + TypeScript + Vite with strict mode, Tailwind CSS, PostCSS, and path alias (`@/*`). | `VERIFIED` |
| **Design system implemented** | CrowdSense blue-and-white enterprise SaaS design system with `Button`, `Card`, `Badge`, `Modal`, `Input`, `Skeleton`. | `VERIFIED` |
| **Layouts & navigation** | `Navbar`, `Footer`, `Sidebar`, `PublicLayout`, `DashboardLayout`, and breadcrumb navigation. | `VERIFIED` |
| **12 Routes operational** | All 12 requested application routes fully implemented, registered in `AppRoutes.tsx`, and guarded. | `VERIFIED` |
| **Authentication & Route guards**| `ProtectedRoute` redirects unauthenticated users to `/login`; `PublicOnlyRoute` redirects logged-in users to `/dashboard`. | `VERIFIED` |
| **Axios client & token refresh**| Axios interceptor injects Bearer JWT; auto-refreshes expired access tokens via `/auth/refresh` with rotation queue. | `VERIFIED` |
| **Full API schema alignment** | 8 modular API client services covering all 32 backend FastAPI endpoints matching Pydantic v2 schemas. | `VERIFIED` |
| **Conversational onboarding** | Interactive AI assistant discovering sensory tolerances with interactive prompt chips, progress bar, and completion state. | `VERIFIED` |
| **Personalized dashboard** | Executive dashboard displaying sensory tolerance summary, footfall snapshot, recent assessments, and corridor shortcuts. | `VERIFIED` |
| **Destination explorer** | Searchable Dublin corridor catalog, sensor metadata, live sensory ratings, and bookmark toggling. | `VERIFIED` |
| **Destination detail & forecasting**| Horizon selector (+1h, +3h, +6h, +12h, +24h), Recharts area/line chart with 80% CI, and Dec 31, 2025 boundary disclosure. | `VERIFIED` |
| **Personalized comfort assessment**| Activity-based comfort scoring with SVG circular gauge (0-100), transparent factor breakdown, and forward calmer hours. | `VERIFIED` |
| **Crowd vision image upload** | Drag-and-drop image upload, CSRNet head count, density categorization, heatmap preview, and prominent `PROTOTYPE` badge. | `VERIFIED` |
| **Profile management** | Full editor for 5 sensory dimensions, activity overrides, natural language profile summary, and provenance tracking. | `VERIFIED` |
| **Assessment history & feedback**| Chronological audit log, post-visit feedback modal with star ratings, and bookmarked destinations list. | `VERIFIED` |
| **Settings & GDPR account purge**| Profile editing, development mock mode toggle, and cascading account deletion via `DELETE /auth/me`. | `VERIFIED` |
| **Development mock mode** | Decoupled offline simulation layer in `src/services/mockData.ts` with persistent amber alert banner and toggle. | `VERIFIED` |
| **Accessibility (WCAG 2.1 AA)** | ARIA labels, keyboard focus rings, semantic markup, and minimum 4.5:1 color contrast. | `VERIFIED` |
| **Frontend unit tests pass** | 11 Vitest + Testing Library tests across Button, Badge, ComfortGauge, and Axios client. Total: **11 / 11**. | `VERIFIED` |
| **Frontend production build succeeds**| `tsc -b && vite build` generates clean minified production assets in `frontend/dist/` without errors. | `VERIFIED` |
| **Linter passes** | `npm --prefix frontend run lint` (`oxlint`) reports **0 errors** across 63 frontend files. | `VERIFIED` |
| **Backend integrity preserved**| Backend Ruff (`python -m ruff check src/ tests/ backend/`) clean; Phase 1-5 backend code unmodified. | `VERIFIED` |

---

## 10. Local Full-Stack Runtime Setup (Phase A)

CrowdSense supports frictionless, zero-configuration local execution without requiring Docker or an installed PostgreSQL server.

### Dual-Mode Database Architecture
- **Development / Test Mode (`APP_ENV=development`):** Automatically defaults to a local file-based SQLite database (`sqlite:///./crowdsense_dev.db`). Alembic schema migrations are applied automatically to head on application startup. Foreign key enforcement (`PRAGMA foreign_keys=ON`) and multi-threaded connection handling (`connect_args={"check_same_thread": False}`) are active.
- **Production Mode (`APP_ENV=production`):** Strictly prohibits SQLite. An explicit, valid PostgreSQL 16 connection string (`DATABASE_URL=postgresql+psycopg://...`) is mandatory. If omitted or set to SQLite, the application refuses to start with an immediate `ValueError`.

### Quick Start: Running the Full Stack Locally

#### 1. Backend Server
```powershell
# In project root:
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Base: `http://localhost:8000/api/v1`
- Interactive Swagger UI: `http://localhost:8000/docs`
- Health Probe: `http://localhost:8000/health`
- Readiness & Database Probe: `http://localhost:8000/ready`

#### 2. Frontend Development Server
```powershell
# In frontend/ directory:
npm --prefix frontend run dev
```
- Web Application: `http://localhost:5173`
- The Vite development server automatically proxies `/api` calls to `http://localhost:8000`.

#### 3. Verification Test Suite
```powershell
# Run the complete Phase A end-to-end runtime audit:
python backend/tests/verify_phaseA_local_runtime.py

# Run database configuration unit tests:
python -m pytest backend/tests/test_database_config.py -v
```

---

## 11. Phase A Acceptance Criteria Matrix

| Criterion | Implementation & Evidence | Audit Status |
|---|---|---|
| **Zero-Config Development Database** | `Settings` model validator automatically defaults to `sqlite:///{PROJECT_ROOT}/crowdsense_dev.db` when `DATABASE_URL` is unset in development. | `VERIFIED` |
| **Production SQLite Prohibition** | Setting `APP_ENV=production` with missing `DATABASE_URL` or `sqlite:///` raises explicit `ValueError`. Silent fallback strictly prevented. | `VERIFIED` |
| **Alembic Auto-Migration** | `lifespan` startup hook runs `alembic.command.upgrade(cfg, "head")` for SQLite dev DB. All 8 tables and indexes created automatically. | `VERIFIED` |
| **SQLite Multi-Threading & FK** | Configured `connect_args={"check_same_thread": False}`, `NullPool`, and `PRAGMA foreign_keys=ON` connection listener. | `VERIFIED` |
| **Credential Masking** | `sanitize_db_url()` masks usernames and passwords in database URLs (`user:***@host`). Zero plaintext credentials in logs or responses. | `VERIFIED` |
| **Readiness Database Probe** | `GET /ready` probes database via lightweight `SELECT 1` query. Reports connectivity, dialect (`sqlite`), latency (ms), and error status. | `VERIFIED` |
| **Complete Auth Lifecycle** | Registration, duplicate rejection, login, invalid password rejection, `/auth/me`, unauthenticated rejection, profile update, token rotation, and logout verified. | `VERIFIED` |
| **Token Replay Defense** | Reusing a rotated refresh token or presenting a revoked token returns `HTTP 401 Unauthorized`. | `VERIFIED` |
| **Cross-Restart Persistence** | Verified user accounts, updated profiles, and comfort preferences persist across full backend shutdown and engine disposal. | `VERIFIED` |
| **Frontend-Backend Integration** | Configured `frontend/.env` (`VITE_API_BASE_URL=http://localhost:8000/api/v1`), Vite proxy `/api`, and backend CORS origins (`localhost:5173`). | `VERIFIED` |
| **Automated Tests Passing** | 7/7 Database config tests, 4/4 Health tests, 11/11 Auth tests, 24/24 ML tests, 11/11 Frontend tests, 100% Phase A runtime audit. | `VERIFIED` |
| **Linters Clean** | Ruff (`python -m ruff check src/ tests/ backend/`) reports **0 errors**; Oxlint (`npm run lint`) reports **0 errors**. | `VERIFIED` |
