# CrowdSense — Phase 6 Frontend Architecture Specification

**Author**: Senior Frontend Architect & Technical Lead  
**Date**: November 2026  
**Project**: CrowdSense — Your Personal Crowd Comfort Assistant  
**Status**: Architecture Implemented & Verified  

---

## 1. Architectural Overview & System Design

The CrowdSense frontend is a production-grade Single-Page Application (SPA) designed to deliver a modern, accessible, and intuitive interface for personalized crowd comfort intelligence.

```mermaid
graph TD
    subgraph Client ["React 19 + TypeScript (Vite SPA)"]
        Router[React Router v7: Public & Protected Routes]
        AuthCtx[AuthContext: Bearer JWT + User Session]
        MockCtx[MockModeContext: Isolated Dev Simulation]
        QueryClient[TanStack Query v5: Cache & Server State]
        AxiosClient[Axios Instance: JWT Interceptor + Auto Refresh]
    end

    subgraph Backend ["FastAPI Backend (Port 8000)"]
        API[API v1: 32 Registered Endpoints]
        PG[(PostgreSQL 16 / SQLAlchemy 2.0)]
        ML[ML Engines: XGBoost Footfall + CSRNet Vision]
    end

    Router --> AuthCtx
    Router --> MockCtx
    AuthCtx --> AxiosClient
    QueryClient --> AxiosClient
    AxiosClient -->|HTTP / JSON| API
    API --> PG
    API --> ML
```

### Key Architectural Principles
1. **Separation of Concerns**: UI components are purely presentational; domain state is managed via React Context and TanStack Query server-state caches; API networking is isolated in `src/services/`.
2. **Strict Type Safety**: TypeScript strict mode enabled without `any`. Every request and response model directly mirrors backend FastAPI Pydantic v2 schemas.
3. **Defense-in-Depth Authentication**: Access tokens (15-min lifetime) are stored securely and refreshed automatically on HTTP 401 via refresh token rotation queues.
4. **Isolated Development Mock Mode**: A decoupled mock data layer allows local UI exploration when backend or PostgreSQL is offline. Mock mode is explicitly flagged with persistent UI banners and badges, ensuring production mode never fabricates metrics.

---

## 2. Technology Stack & Dependencies

| Layer | Library / Tool | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Runtime & Language** | React + TypeScript | React 19.3 / TS 7.0 | Component rendering and strict type safety |
| **Bundler & Build Tool**| Vite | 8.3 | Sub-second HMR and production bundle optimization |
| **Styling & Theme** | Tailwind CSS + PostCSS | 3.4.17 | CrowdSense blue-and-white enterprise SaaS design system |
| **Routing & Navigation**| React Router DOM | 7.18 | Client-side routing with protected route guards |
| **Server State Cache** | TanStack React Query | 5.108 | Server state synchronization, auto-caching, and mutations |
| **HTTP Client** | Axios | 1.21 | Request/response interceptors, automatic JWT injection |
| **Data Visualization** | Recharts | 3.11 | Responsive footfall time-series and confidence band charts |
| **Icons** | Lucide React | 1.80 | Accessible, modern iconography |
| **Form Validation** | React Hook Form + Zod | 7.92 / 4.6 | Typed client-side form validation with error feedback |
| **Unit Testing** | Vitest + Testing Library | 5.1 / 16.3 | Fast unit and component test runner |

---

## 3. Directory & Folder Structure

```
frontend/
├── index.html
├── package.json
├── vite.config.ts
├── vitest.config.ts
├── tailwind.config.js
├── postcss.config.js
├── tsconfig.json
├── tsconfig.app.json
├── .env.example
├── .env
├── src/
│   ├── main.tsx
│   ├── App.tsx
│   ├── index.css
│   ├── utils/
│   │   └── cn.ts                    # Classname merge utility (clsx + tailwind-merge)
│   ├── types/                       # Pydantic v2 mirroring contracts
│   │   ├── auth.ts
│   │   ├── destination.ts
│   │   ├── forecast.ts
│   │   ├── vision.ts
│   │   ├── comfort.ts
│   │   ├── onboarding.ts
│   │   ├── profile.ts
│   │   └── feedback.ts
│   ├── services/                    # Centralized API network client & endpoints
│   │   ├── client.ts                # Axios instance, refresh token queue, mock checks
│   │   ├── mockData.ts              # Isolated offline mock payloads
│   │   ├── auth.api.ts
│   │   ├── destinations.api.ts
│   │   ├── forecast.api.ts
│   │   ├── vision.api.ts
│   │   ├── comfort.api.ts
│   │   ├── onboarding.api.ts
│   │   ├── profiles.api.ts
│   │   └── feedback.api.ts
│   ├── context/
│   │   ├── AuthContext.tsx          # User credentials, JWT session, login/logout
│   │   └── MockModeContext.tsx      # Runtime development mock mode toggle
│   ├── routes/
│   │   ├── AppRoutes.tsx            # Route tree definition
│   │   ├── ProtectedRoute.tsx       # Auth guard (redirects unauthenticated to /login)
│   │   └── PublicOnlyRoute.tsx      # Auth guard (redirects authenticated to /dashboard)
│   ├── components/
│   │   ├── ui/                      # Button, Card, Input, Badge, Modal, Skeleton
│   │   ├── layout/                  # Navbar, Sidebar, Footer, PublicLayout, DashboardLayout
│   │   ├── feedback/                # MockModeBanner, EmptyState, ErrorBoundary
│   │   └── charts/                  # ForecastChart, ComfortGauge
│   ├── pages/
│   │   ├── public/                  # LandingPage, LoginPage, RegisterPage
│   │   ├── onboarding/              # ConversationalOnboardingPage
│   │   ├── dashboard/               # PersonalizedDashboardPage
│   │   ├── explore/                 # DestinationExplorerPage, DestinationDetailPage
│   │   ├── comfort/                 # ComfortAssessmentPage
│   │   ├── vision/                  # CrowdVisionPage
│   │   ├── profile/                 # ProfileManagementPage
│   │   ├── history/                 # HistoryPage
│   │   └── settings/                # SettingsPage
│   └── tests/                       # Vitest unit and component tests
│       ├── setup.ts
│       ├── Button.test.tsx
│       ├── Badge.test.tsx
│       ├── ComfortGauge.test.tsx
│       └── client.test.ts
```

---

## 4. Authentication, Session & Token Refresh Architecture

```mermaid
sequenceDiagram
    autonumber
    actor User as Client Application
    participant Axios as Axios Client (client.ts)
    participant Auth as FastAPI /api/v1/auth
    participant Storage as Browser Storage

    User->>Axios: Protected API Request (e.g. GET /destinations/saved)
    Axios->>Axios: Attach "Authorization: Bearer <access_token>"
    Axios->>Auth: HTTP Request
    alt Access Token is Valid
        Auth-->>Axios: 200 OK (Data payload)
        Axios-->>User: Resolved Data
    else Access Token is Expired (401 Unauthorized)
        Auth-->>Axios: 401 Unauthorized
        Note over Axios: Intercept 401 & Trigger Refresh Flow
        Axios->>Auth: POST /api/v1/auth/refresh { refresh_token }
        alt Refresh Token is Valid
            Auth-->>Axios: 200 OK { new access_token, new refresh_token }
            Axios->>Storage: Store rotated tokens
            Axios->>Auth: Re-execute original protected request
            Auth-->>Axios: 200 OK (Data payload)
            Axios-->>User: Resolved Data
        else Refresh Token Expired or Revoked
            Auth-->>Axios: 401 Unauthorized
            Axios->>Storage: Clear tokens
            Axios->>User: Emit 'auth_logout' & redirect to /login
        end
    end
```

---

## 5. Development Mock Mode Isolation

CrowdSense strictly enforces data integrity:
- **Default Mode**: Direct integration with the FastAPI backend at `http://localhost:8000/api/v1`.
- **Mock Mode**: Explicitly toggled via `VITE_ENABLE_MOCK_MODE=true` or runtime UI switch.
- **Visual Transparency**: When active, a persistent high-contrast banner (`DEVELOPMENT MOCK MODE ACTIVE`) is pinned to the header, and all components clearly reflect simulated data.
- **Production Guard**: Production builds do not fall back to mock data silently.
