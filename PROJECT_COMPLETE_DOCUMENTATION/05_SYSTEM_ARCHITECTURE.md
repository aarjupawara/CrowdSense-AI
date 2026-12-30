# 05 — Complete System Architecture

CrowdSense follows a **4-tier modular architecture** separating:
1. **ML & Decision Core (`src/`)** — Pure Python data engineering, ML training/inference, and deterministic personalization rules (framework-agnostic).
2. **Backend Web & Persistence Layer (`backend/`)** — FastAPI REST controllers, Pydantic v2 validation, SQLAlchemy 2.0 ORM, Alembic migrations, repository adapters, and Argon2id/JWT security.
3. **Frontend Single-Page Application (`frontend/`)** — React 19 + TypeScript 7 UI, TanStack Query cache, Axios token-refresh client, Recharts visuals, and offline Mock Mode.
4. **Offline Training & Data Storage (`data/`, `artifacts/`, `reports/`)** — Raw Dublin CSVs, Parquet dataset, Joblib XGBoost artifact, PyTorch CSRNet checkpoint, and metrics JSONs.

---

## 1. Overall System Architecture Diagram

```mermaid
flowchart TD
    subgraph ClientLayer["Client Layer (React 19 + TypeScript SPA :5173)"]
        UI["12 App Pages & Components"]
        TQ["TanStack Query Cache"]
        AUTHCTX["AuthContext & MockModeContext"]
        AXIOS["Axios Client + 401 Refresh Queue"]
        MOCK["mockData.ts (Offline Fallback)"]
        UI --> TQ --> AXIOS
        UI --> AUTHCTX
        AXIOS -.->|"When Mock Mode ON"| MOCK
    end

    subgraph APILayer["FastAPI Backend Layer (:8000 /api/v1)"]
        MW["RequestIDMiddleware + CORS + Error Handlers"]
        SEC["JWT Bearer + Argon2id Security"]
        R_PERSIST["Persistent Routers: auth, destinations /saved, comfort /history"]
        R_ML["ML Routers: forecast, vision, comfort /assess, /quieter-times"]
        R_MEM["In-Memory Wired Routers: onboarding, profiles, feedback"]
        MW --> SEC
        SEC --> R_PERSIST
        SEC --> R_ML
        SEC --> R_MEM
    end

    subgraph ServiceAndMLLayer["Services & ML Engines (backend/services + src/)"]
        REG["ModelRegistry Singleton"]
        E1["Engine 1: FootfallPredictor (XGBoost .joblib)"]
        E2["Engine 2: CrowdVisionPredictor (CSRNet .pth)"]
        E3["Engine 3: PersonalizedComfortEngine & ConversationManager"]
        REG --> E1
        REG --> E2
        R_ML --> REG
        R_ML --> E3
        R_MEM --> E3
    end

    subgraph PersistenceLayer["Persistence Layer"]
        DB[("SQLite crowdsense_dev.db (Dev)\nPostgreSQL 16 (Prod)")]
        RAM[("In-Memory Dicts (memory.py)\n*Current live bug for 3 routers*")]
        R_PERSIST -->|"SQLAlchemy 2.0 + Alembic"| DB
        R_MEM -->|"Not yet swapped to Postgres repos"| RAM
    end

    AXIOS -->|"HTTPS / JSON + Bearer JWT"| MW
```

---

## 2. Frontend Architecture (`frontend/src/`)

- **Entry & Providers (`main.tsx`, `App.tsx`):** Wraps the tree inside `<ErrorBoundary>` -> `<QueryClientProvider>` (5-minute `staleTime`, `retry: 1`) -> `<BrowserRouter>` -> `<MockModeProvider>` -> `<AuthProvider>` -> `<AppRoutes>`.
- **Route Guards (`routes/ProtectedRoute.tsx`, `PublicOnlyRoute.tsx`):** Checks `AuthContext.isAuthenticated`; redirects unauthenticated users away from dashboard routes to `/login` while preserving target path (`state.from`), and redirects logged-in users from `/login` or `/register` to `/dashboard`.
- **Two Shell Layouts:**
  - `PublicLayout`: Top `Navbar` + `Footer` (`LandingPage`, `LoginPage`, `RegisterPage`).
  - `DashboardLayout`: Persistent header (`MockModeBanner`, user role badge, logout), responsive `Sidebar`, and `<Outlet />` (`9` protected workspace routes).
- **Networking (`services/client.ts` + 8 `*.api.ts` clients):** Automatically injects `localStorage.getItem('crowdsense_access_token')` as `Authorization: Bearer ...`. Intercepts `401 Unauthorized`, locks refresh with `isRefreshing` + `failedQueue`, calls `/api/v1/auth/refresh`, updates tokens, and replays failed requests.

---

## 3. Backend, API & Persistence Architecture (`backend/app/`)

CrowdSense organizes the backend into clean layered boundaries:
1. **Middleware Layer:** `RequestIDMiddleware` (`X-Request-ID`) and centralized exception handlers in `middleware/error_handling.py` mapping `CrowdSenseException`, `RequestValidationError` (422), `StarletteHTTPException`, and SQLAlchemy `OperationalError` (503) to `{ "error": { "code", "message", "request_id", "details" } }`.
2. **Router Layer (`api/v1/endpoints/`):** 9 routers aggregated in `api/v1/api.py` (34 `/api/v1/*` routes + 3 root routes in `main.py`).
3. **Security Layer (`core/security.py`):**
   - Password hashing: `argon2-cffi` (`Argon2id`).
   - Stateless JWT access tokens (`15m`), tracked refresh tokens (`7d`, SHA-256 hash stored in `refresh_tokens`), and reuse/replay detection.
   - **Important nuance:** `auth.py` uses `require_authenticated_user` (strict JWT required), whereas other protected endpoints use `get_current_active_user` (allows `X-User-ID` or `"dev_user"` fallback in `APP_ENV=development|test`).
4. **Service & Repository Layer:**
   - **Wired to DB today:** `AuthService` -> `PostgresUserRepository` + `PostgresRefreshTokenRepository`; `destinations.py` -> `PostgresDestinationRepository`; `comfort.py` -> `PostgresAssessmentRepository`.
   - **Prepared in `repositories/postgres/` but NOT wired in endpoints yet:** `ConversationService`, `ProfileService`, and `FeedbackService` still instantiate `InMemory*Repository` singletons from `memory.py`.

---

## 4. Data Flow Diagram (Datasets -> Training -> Live Inference)

```mermaid
flowchart LR
    RAW["Dublin Raw CSVs 2023-2025\n(data/raw/footfall/)"] -->|"ingest_dublin.py\nMelt wide -> long"| PARQ["dublin_footfall_hourly.parquet\n(1,052,064 rows, 41 corridors)"]
    PARQ -->|"footfall_features.py\nZero-leakage lags + cyclical sin/cos"| SPLIT["Chronological Splits\nTrain 23-24 | Val H1-25 | Test H2-25"]
    SPLIT -->|"models/footfall/train.py"| MODEL["XGBoost Regressor Artifact\n(footfall_model.joblib + q10/q90)"]

    IMG["Sample Crowd Images / UCF-QNRF\n(Point annotations .mat)"] -->|"density_map.py\n2D Gaussian integral = N"| GT["Ground Truth Density Maps"]
    GT -->|"models/crowd_vision/train.py"| CKPT["CSRNet PyTorch Checkpoint\n(csrnet_checkpoint.pth - Prototype)"]

    MODEL -->|"POST /forecast/predict"| SCORE["PersonalizedComfortEngine\n(Deterministic Score 0-100)"]
    CKPT -->|"POST /vision/estimate"| SCORE
    USER["User Comfort Profile\n(Onboarding / Sliders)"] --> SCORE
    SCORE --> RESP["Score + Reasons + Calmer Times"]
```

---

## 5. Application Execution & Auth Flow Diagram

```mermaid
sequenceDiagram
    actor User
    participant FE as React SPA (:5173)
    participant API as FastAPI (:8000)
    participant Auth as AuthService + Security
    participant DB as SQLite / PostgreSQL

    User->>FE: Submit Login Form
    FE->>API: POST /api/v1/auth/login
    API->>Auth: verify_password (Argon2id)
    Auth->>DB: SELECT user, INSERT refresh_tokens (SHA-256)
    DB-->>Auth: Committed User + Token row
    Auth-->>FE: 200 OK { access_token, refresh_token, user }
    FE->>FE: Store tokens in localStorage, set AuthContext

    Note over FE,API: Later, access token expires (401)
    FE->>API: GET /api/v1/comfort/history (expired Bearer)
    API-->>FE: 401 Unauthorized
    FE->>API: POST /api/v1/auth/refresh { refresh_token }
    API->>Auth: Verify JWT + lookup jti in refresh_tokens
    Auth->>DB: Revoke old jti, INSERT rotated refresh token
    Auth-->>FE: 200 OK { new access_token, new refresh_token }
    FE->>API: Retry GET /api/v1/comfort/history (new Bearer)
    API-->>FE: 200 OK [Assessment Records]
```

---

## 6. Database Relationships Diagram (ERD)

```mermaid
erDiagram
    users ||--o| user_profiles : "has one (CASCADE)"
    users ||--o{ conversations : "starts many (CASCADE)"
    conversations ||--o{ conversation_messages : "contains ordered (CASCADE)"
    users ||--o{ visit_feedback : "submits many (CASCADE)"
    users ||--o{ saved_destinations : "bookmarks unique (CASCADE)"
    users ||--o{ comfort_assessments : "logs history (CASCADE)"
    users ||--o{ refresh_tokens : "holds active/revoked (CASCADE)"

    users {
        uuid id PK
        string email UK
        string username UK
        string password_hash
        boolean is_active
        string role
        datetime created_at
    }
    user_profiles {
        uuid id PK
        uuid user_id FK
        string overall_crowd_tolerance
        string personal_space_preference
        string noise_tolerance
        string queue_tolerance
        jsonb activity_tolerances
        jsonb preference_sources
        boolean is_complete
    }
    refresh_tokens {
        uuid id PK
        uuid user_id FK
        string token_identifier UK
        string token_hash
        datetime expires_at
        datetime revoked_at
        uuid replaced_by_token_id
    }
```

---

## 7. Major Feature Interaction Map

```mermaid
flowchart TD
    REG["Register / Login\n(/register, /login)"] --> ONB["Conversational Onboarding\n(/onboarding)"]
    ONB --> PROF["Personal Comfort Profile\n(/profile)"]
    EXP["Destination Explorer\n(/explore, 41 Dublin Corridors)"] --> DET["Destination Detail & Forecast\n(/destinations/:id)"]
    EXP -->|"Bookmark"| SAVED["Saved Destinations\n(/history Tab 3)"]
    DET -->|"Check Comfort CTA"| ASSESS["Comfort Assessment\n(/comfort)"]
    PROF --> ASSESS
    VIS["Crowd Vision Upload\n(/crowd-vision - Prototype)"] --> ASSESS
    ASSESS --> HIST["Assessment History & Feedback\n(/history Tabs 1-2)"]
```
