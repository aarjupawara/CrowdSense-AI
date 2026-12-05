# CrowdSense — Master Project Prioritized Completion Roadmap

**Author:** Senior AI/ML Engineer, Full-Stack Architect & Technical Project Lead  
**Date:** November 2026  
**Project:** CrowdSense — Your Personal Crowd Comfort Assistant  
**Objective:** Deliver an exact, phased, and reproducible plan to complete, verify, deploy, and showcase CrowdSense as an industry-grade, production-ready AI application.

---

## 1. Phased Roadmap Architecture

```mermaid
flowchart LR
    PhaseA["Phase A<br/>Integration & Dev Fallback<br/>(Immediate)"] --> PhaseB["Phase B<br/>PostgreSQL 16 Live Verification<br/>(Database)"]
    PhaseB --> PhaseC["Phase C<br/>CSRNet Benchmark Scripts<br/>(ML Enhancement)"]
    PhaseC --> PhaseD["Phase D<br/>Full-Stack Tests & Hardening<br/>(Quality & Security)"]
    PhaseD --> PhaseE["Phase E<br/>Docker & Cloud Deployment<br/>(DevOps)"]
    PhaseE --> PhaseF["Phase F<br/>Portfolio & Showcase Assets<br/>(Presentation)"]
```

---

## 2. Detailed Phase Specifications

### PHASE A — Fix Critical Backend/Frontend Integration Issues & Local Persistence
**Goal:** Enable immediate, seamless full-stack execution on any development machine without requiring Docker or a local PostgreSQL installation.

#### Task A.1: Graceful SQLite Development Fallback
- **What Needs to be Implemented:** Update `get_engine()` in `backend/app/database/session.py` and `backend/app/core/config.py` to support an automatic, zero-configuration local SQLite fallback (`sqlite:///crowdsense_dev.db`) when `APP_ENV=development` and PostgreSQL is unreachable.
- **Why It Is Necessary:** Prevents backend startup crashes and endpoint 500 errors when developers or reviewers run `uvicorn` locally without a running PostgreSQL daemon.
- **Files Involved:**
  - `backend/app/core/config.py`
  - `backend/app/database/session.py`
- **Dependencies:** None.
- **Acceptance Criteria:**
  - If `DATABASE_URL` connects to PostgreSQL, it connects as normal.
  - If connection fails or URL points to SQLite, it creates/uses `crowdsense_dev.db` with foreign keys enabled.
  - `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, and `GET /api/v1/auth/me` succeed locally out-of-the-box.
- **How It Will Be Tested:** Run `uvicorn backend.app.main:app` and execute registration and login via cURL or Postman without Docker.

#### Task A.2: Local Full-Stack Runtime Verification
- **What Needs to be Implemented:** Verify live HTTP communication between the Vite frontend (`http://localhost:5173`) and the FastAPI backend (`http://localhost:8000`) with mock mode toggled off (`VITE_ENABLE_MOCK_MODE=false`).
- **Why It Is Necessary:** Ensures frontend forms (Login, Register, Onboarding, Comfort Assessment, Crowd Vision Upload) function against live backend REST endpoints.
- **Files Involved:**
  - `frontend/.env`
  - `frontend/src/services/client.ts`
- **Dependencies:** Task A.1.
- **Acceptance Criteria:**
  - User can register a new account on `localhost:5173/register` and be automatically logged in and redirected to `/dashboard`.
  - All responses originate from `localhost:8000`, not `mockData.ts`.
- **How It Will Be Tested:** Manual runtime walkthrough in browser and verification of network requests in DevTools.

---

### PHASE B — Complete PostgreSQL Integration and Verify Persistence
**Goal:** Close the database verification gap by executing the full suite of live PostgreSQL integration tests against a real running PostgreSQL 16 instance.

#### Task B.1: Provision Local or Cloud PostgreSQL 16 Instance
- **What Needs to be Implemented:** Start PostgreSQL 16 either via Docker on a machine with Docker Desktop enabled (`docker compose up -d db`) or provision a free managed PostgreSQL 16 database (e.g. Neon, Supabase, or AWS RDS Free Tier).
- **Why It Is Necessary:** Satisfies the strict requirement to verify native PostgreSQL execution without substituting SQLite.
- **Files Involved:**
  - `docker-compose.yml`
  - `.env`
- **Dependencies:** Docker Desktop or Cloud DB credentials.
- **Acceptance Criteria:**
  - `psql` or `pg_isready` connects cleanly to the target database.
- **How It Will Be Tested:** Run `alembic -c backend/alembic.ini upgrade head` and verify table creation.

#### Task B.2: Execute Live PostgreSQL Verification Suite
- **What Needs to be Implemented:** Run the existing verification script `backend/tests/verify_postgresql_live.py` against the running PostgreSQL 16 instance.
- **Why It Is Necessary:** Validates all 8 live PostgreSQL tests: native UUIDs, JSONB column operations, unique indexes, cascading deletes (`ON DELETE CASCADE`), repository CRUD, and connection pooling.
- **Files Involved:**
  - `backend/tests/verify_postgresql_live.py`
  - `backend/app/repositories/postgres/`
- **Dependencies:** Task B.1.
- **Acceptance Criteria:**
  - `python backend/tests/verify_postgresql_live.py --url <postgres_url>` exits with code 0 and reports all 8 test suites passing.
- **How It Will Be Tested:** Execute command and inspect terminal output.

---

### PHASE C — Complete ML Pipeline Verification and CSRNet Benchmark Work
**Goal:** Solidify the machine learning engines with reproducible benchmark scripts and honest experimental documentation.

#### Task C.1: GPU Training & Benchmark Script for UCF-QNRF
- **What Needs to be Implemented:** Create `src/models/crowd_vision/benchmark_qnrf_gpu.py` configured for standalone execution on a cloud GPU instance (AWS EC2 `g4dn.xlarge` or Google Colab T4/A100).
- **Why It Is Necessary:** Provides the exact script and loss logging required to retrain CSRNet on the full 4.55 GB UCF-QNRF dataset whenever GPU resources are allocated.
- **Files Involved:**
  - `src/models/crowd_vision/benchmark_qnrf_gpu.py`
  - `src/data/crowd_vision/ingest_qnrf.py`
- **Dependencies:** PyTorch with CUDA support.
- **Acceptance Criteria:**
  - Script accepts `--data-dir`, `--epochs`, `--batch-size`, `--lr`, and `--output-dir`.
  - Automatically downloads or validates UCF-QNRF folder structure and generates continuous density maps.
  - Logs MAE, RMSE, and MAPE per epoch and saves champion `.pth` checkpoint and metadata JSON.
- **How It Will Be Tested:** Dry-run with `--dry-run` flag on CPU, followed by full execution on GPU instance.

#### Task C.2: Preserving Prototype Designations in Production
- **What Needs to be Implemented:** Ensure all API responses (`/vision/model-status`), documentation, and UI elements maintain the `PROTOTYPE` badge and research disclaimer until full benchmark retraining is executed.
- **Why It Is Necessary:** Adheres strictly to the requirement: *Do not claim benchmark performance without actual benchmark evaluation.*
- **Files Involved:**
  - `backend/app/api/v1/endpoints/vision.py`
  - `frontend/src/pages/vision/CrowdVisionPage.tsx`
- **Dependencies:** None.
- **Acceptance Criteria:**
  - `GET /api/v1/vision/model-status` returns `"model_tier": "PROTOTYPE"`.
  - UI displays amber `PROTOTYPE` badge and research disclaimer.
- **How It Will Be Tested:** Unit test inspection and API response checks.

---

### PHASE D — Complete Full-Stack Testing and Security Hardening
**Goal:** Expand automated test coverage from 11 unit tests to comprehensive component and end-to-end browser coverage, while hardening API security.

#### Task D.1: Frontend Page Component Tests (Vitest)
- **What Needs to be Implemented:** Add Vitest test suites for core application views:
  - `LoginPage.test.tsx`: Form submission, Zod error triggers, auth redirect.
  - `RegisterPage.test.tsx`: Password strength feedback, email validation.
  - `ComfortAssessmentPage.test.tsx`: Score calculation display, factor breakdown rendering.
  - `ForecastChart.test.tsx`: Responsive rendering across different horizon datasets.
- **Why It Is Necessary:** Guarantees regression protection across core user interface workflows.
- **Files Involved:**
  - `frontend/src/tests/pages/`
- **Dependencies:** Vitest + React Testing Library.
- **Acceptance Criteria:**
  - All new tests pass; frontend test count increases from 11 to 25+ tests.
- **How It Will Be Tested:** Run `npm --prefix frontend test`.

#### Task D.2: Playwright End-to-End (E2E) Browser Suite
- **What Needs to be Implemented:** Set up Playwright in `frontend/e2e/` with automated browser workflows:
  - User Registration $\to$ Onboarding Chat $\to$ Dashboard Navigation $\to$ Corridor Explorer $\to$ Comfort Assessment $\to$ History Check $\to$ Settings Account Purge.
- **Why It Is Necessary:** Verifies genuine full-stack integration across real browser DOM, routing, local storage, and HTTP network requests.
- **Files Involved:**
  - `frontend/playwright.config.ts`
  - `frontend/e2e/auth_and_onboarding.spec.ts`
  - `frontend/e2e/comfort_assessment.spec.ts`
- **Dependencies:** Playwright (`@playwright/test`).
- **Acceptance Criteria:**
  - Headless browser test passes cleanly against local backend server.
- **How It Will Be Tested:** Run `npx playwright test`.

#### Task D.3: Rate Limiting & Security Headers Middleware
- **What Needs to be Implemented:** Integrate `slowapi` rate limiting on sensitive API routes (`POST /auth/login`, `POST /auth/register`, `POST /vision/estimate`) and add standard security response headers (`X-Frame-Options`, `X-Content-Type-Options`, `Content-Security-Policy`).
- **Why It Is Necessary:** Protects against credential brute-forcing, image upload denial-of-service, and clickjacking attacks.
- **Files Involved:**
  - `backend/app/middleware/security_headers.py`
  - `backend/app/api/v1/endpoints/auth.py`
  - `backend/app/main.py`
- **Dependencies:** `slowapi`.
- **Acceptance Criteria:**
  - Exceeding 5 login attempts in 1 minute returns `HTTP 429 Too Many Requests`.
- **How It Will Be Tested:** Automated test in `backend/tests/test_rate_limiting.py`.

---

### PHASE E — Prepare Production Configuration and Deploy the Application
**Goal:** Containerize the full stack and deploy CrowdSense to public cloud infrastructure.

#### Task E.1: Multi-Stage Production Dockerfiles
- **What Needs to be Implemented:** Create production Dockerfiles:
  - `backend/Dockerfile`: Multi-stage Python 3.12 slim build with non-root `appuser`.
  - `frontend/Dockerfile`: Multi-stage Node.js build with Nginx alpine runner and SPA routing config.
  - `docker-compose.prod.yml`: Production composition orchestrating Backend, Frontend, and PostgreSQL.
- **Why It Is Necessary:** Enables reproducible containerized deployment across any cloud provider (Render, Railway, Fly.io, AWS ECS).
- **Files Involved:**
  - `backend/Dockerfile`
  - `frontend/Dockerfile`
  - `frontend/nginx.conf`
  - `docker-compose.prod.yml`
- **Dependencies:** Docker runtime.
- **Acceptance Criteria:**
  - Containers build and start without errors; health checks pass.
- **How It Will Be Tested:** Run `docker compose -f docker-compose.prod.yml up --build`.

#### Task E.2: Cloud Deployment Execution
- **What Needs to be Implemented:** Deploy services to public cloud providers:
  - Backend API: Deploy to Render or Railway with production environment variables.
  - Database: Deploy to Neon or Supabase (managed PostgreSQL 16).
  - Frontend SPA: Deploy to Vercel or Cloudflare Pages with API proxy/environment variables.
- **Why It Is Necessary:** Delivers on the master project goal: a publicly accessible, live AI/ML product.
- **Files Involved:**
  - `backend/.env.production`
  - `frontend/.env.production`
- **Dependencies:** Cloud provider accounts.
- **Acceptance Criteria:**
  - Public URL accessible worldwide via HTTPS (e.g. `https://crowdsense.app`).
  - Real user can register, complete onboarding, and perform comfort assessments on the live URL.
- **How It Will Be Tested:** Execute live smoke test and latency check on public domain.

#### Task E.3: Continuous Integration (CI/CD) Workflow
- **What Needs to be Implemented:** Create `.github/workflows/ci.yml` running on pull requests:
  - Step 1: Lint Python with Ruff.
  - Step 2: Run backend pytest suite.
  - Step 3: Lint TypeScript with Oxlint.
  - Step 4: Run frontend Vitest suite.
  - Step 5: Execute frontend production build.
- **Why It Is Necessary:** Prevents regressions and guarantees code quality for future open-source contributors.
- **Files Involved:**
  - `.github/workflows/ci.yml`
- **Dependencies:** GitHub repository.
- **Acceptance Criteria:**
  - All CI steps pass with green checks on push to `main`.
- **How It Will Be Tested:** Trigger workflow run on GitHub.

---

### PHASE F — Final Documentation, Architecture Diagrams, Screenshots & Portfolio Preparation
**Goal:** Package CrowdSense into a premier AI/ML engineering portfolio centerpiece.

#### Task F.1: Technical Case Study & Architecture Diagrams
- **What Needs to be Implemented:** Create a comprehensive portfolio case study:
  - High-resolution system architecture diagrams (SVG/Mermaid).
  - Machine learning methodology breakdown (Causal lag features vs Naive baselines; VGG16 dilated convolutions; Deterministic comfort formula).
  - Real-world Dublin City Council data attribution and licensing.
- **Files Involved:**
  - `docs/CASE_STUDY.md`
  - `docs/architecture_diagram.png`
- **Dependencies:** Phase E deployment.
- **Acceptance Criteria:**
  - Reads as an industry-grade technical whitepaper and portfolio showpiece.
- **How It Will Be Tested:** Review against senior engineering hiring benchmarks.

#### Task F.2: Interactive Video Walkthrough & Screenshots
- **What Needs to be Implemented:** Capture high-resolution screenshots and a 2-minute video walkthrough of the deployed platform:
  - Landing page value proposition.
  - Conversational AI onboarding discovering sensory tolerances.
  - Interactive pedestrian forecast charts with confidence intervals.
  - Custom SVG comfort gauge dynamically evaluating Dublin corridor comfort.
  - Prototype crowd vision image upload rendering continuous density heatmaps.
- **Files Involved:**
  - `docs/screenshots/`
  - `docs/demo.mp4`
- **Dependencies:** Live deployment.
- **Acceptance Criteria:**
  - Embedded cleanly into `README.md` and personal engineering portfolio.
- **How It Will Be Tested:** Visual audit across desktop and mobile aspect ratios.

---

## 3. Recommended Implementation Order & Timeline

| Phase | Focus Area | Estimated Effort | Target Outcome |
|---|---|:---:|---|
| **Phase A** | Backend SQLite Dev Fallback & Full-Stack Local Execution | 1 day | Instant local runtime for reviewer & developer. |
| **Phase B** | PostgreSQL 16 Live Persistence & Alembic Migration | 1 day | Confirms native PostgreSQL 16 execution. |
| **Phase C** | CSRNet UCF-QNRF GPU Script & Prototype Transparency | 1–2 days | Completes ML research scripts & documentation. |
| **Phase D** | Frontend Component Tests, Playwright E2E & Rate Limiting | 2 days | Total QA coverage and security hardening. |
| **Phase E** | Dockerfiles, Cloud Deployment (Vercel + Render + Neon) | 2 days | Live, publicly accessible web application. |
| **Phase F** | Case Study, Architecture Diagrams, & Portfolio Demo | 1 day | Premier portfolio showpiece ready for presentation. |
| **Total** | **End-to-End Production & Portfolio Completion** | **8–9 days** | **100% Deployed, Verified AI Product** |
