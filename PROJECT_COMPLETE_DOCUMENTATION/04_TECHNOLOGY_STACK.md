# 04 — Technology Stack

Every technology listed below was verified directly in [`requirements.txt`](./../requirements.txt), [`pyproject.toml`](./../pyproject.toml), `frontend/package.json` (`a6c735b`), `backend/app/`, and `src/`.

---

## 1. Programming Languages

| Language | Why Used | Where Used | Connection to Project |
|---|---|---|---|
| **Python 3.12+** | Industry standard for data science, PyTorch, XGBoost, and fast typed async web APIs (`FastAPI` + `SQLAlchemy 2.0`). | `src/`, `backend/`, `tests/`, `legacy/` | Powers all 3 AI/ML engines, ETL scripts, REST API endpoints, ORM models, and database migrations. |
| **TypeScript (~7.0.2)** | Enforces strict static type checking (`"strict": true`, `noUnusedLocals`) over API payloads and React UI state. | `frontend/src/**/*.ts`, `*.tsx` | Prevents silent UI bugs (and helps surface Pydantic↔TS contract drift during compilation). |
| **SQL (SQLite / PostgreSQL dialect)** | Declarative relational queries, foreign keys, `SELECT 1` readiness checks, and DDL migrations. | `backend/alembic/versions/001_initial_schema.py`, `backend/app/database/` | Persists users, refresh tokens, comfort profiles, onboarding turns, bookmarks, assessments, and feedback. |
| **HTML5 / CSS3** | Semantic document shell and utility styling. | `frontend/index.html`, `frontend/src/index.css` | Hosts the React SPA root mount and Tailwind `@layer` styles. |

---

## 2. Backend Frameworks & Web Infrastructure

| Technology | Version / Requirement | What & Why | Where Used |
|---|---|---|---|
| **FastAPI** | `>=0.110.0` | High-performance Python ASGI framework with automatic OpenAPI/Swagger (`/docs`, `/redoc`) generation and Pydantic validation. | `backend/app/main.py`, `backend/app/api/v1/` |
| **Uvicorn** | `>=0.28.0` (`[standard]`) | Lightning-fast ASGI HTTP server running the FastAPI application in development and production. | CLI (`python -m uvicorn backend.app.main:app`) & `backend/verify_runtime.py` |
| **Pydantic v2** | `>=2.6.0` | Runtime data validation, enum enforcement, and JSON serialization for ML profiles and API contracts. | `src/personalization/*_schema.py`, `backend/app/schemas/` |
| **pydantic-settings** | `>=2.2.0` | Loads environment variables from `.env` with `@model_validator` safeguards (blocking SQLite in production). | `backend/app/core/config.py` |
| **python-multipart** | `>=0.0.9` | Parses `multipart/form-data` uploads when users upload crowd images to `/api/v1/vision/estimate`. | `backend/app/api/v1/endpoints/vision.py` |

---

## 3. Machine Learning, Data Science & Computer Vision

| Library | Version / Notes | Why Used & Role in CrowdSense | Where Used |
|---|---|---|---|
| **XGBoost** | `>=2.0.0` | Gradient-boosted decision trees capturing non-linear interactions between cyclical hour/day/month and lagged pedestrian counts; selected as Champion Engine 1 model. | `src/models/footfall/train.py`, `predict.py` |
| **scikit-learn** | `>=1.4.0` | Provides `HistGradientBoostingRegressor` candidate model and regression evaluation metrics (`MAE`, `MSE`, `R2`). | `src/models/footfall/train.py`, `src/evaluation/regression_metrics.py` |
| **Pandas & NumPy** | `pandas>=2.2.0`, `numpy>=1.26.0` | Time-series tabular manipulation, wide-to-long CSV melting, lag/rolling calculations, and Parquet I/O. | `src/data/`, `src/features/`, `src/models/` |
| **SciPy & Joblib** | `scipy>=1.12.0`, `joblib>=1.3.0` | SciPy generates Gaussian kernels (`gaussian_filter`), `KDTree` adaptive distances, and loads UCF-QNRF `.mat` files; Joblib serializes `footfall_model.joblib`. | `src/data/crowd_vision/density_map.py`, `src/models/footfall/` |
| **PyTorch & TorchVision** | `torch>=2.2.0`, `torchvision>=0.17.0` | Implements CSRNet (VGG-16 frontend + 6 dilated conv layers), PyTorch `Dataset`/`DataLoader`, MSE density training, and tensor inference. | `src/models/crowd_vision/*`, `src/data/crowd_vision/ingest_qnrf.py` |
| **Pillow (`PIL`)** | `>=10.2.0` | Safely decodes, verifies (`img.verify()`), checks minimum dimensions (`>=32x32`), and resizes uploaded crowd images. | `backend/app/services/crowd_vision_service.py`, `src/models/crowd_vision/predict.py` |
| **Matplotlib & Seaborn** | `matplotlib>=3.8.0`, `seaborn>=0.13.0` | Headless (`Agg`) rendering of EDA charts, actual-vs-predicted plots, and Base64 jet-colormap crowd density heatmaps. | `src/data/footfall/footfall_eda.py`, `src/models/crowd_vision/predict.py` |

---

## 4. Database, Migrations & Authentication

| Technology | Installed / Config Version | Why Used | Where Used |
|---|---|---|---|
| **SQLAlchemy 2.0** | `>=2.0.0` | Modern type-annotated ORM (`Mapped[...]`, `mapped_column`), cross-dialect `JSONBType`, connection pooling (`QueuePool` for Postgres, `NullPool` for SQLite). | `backend/app/database/`, `backend/app/models/`, `backend/app/repositories/postgres/` |
| **Alembic** | `>=1.13.0` | Authoritative database schema versioning supporting batch DDL mode (`render_as_batch=True`) so the exact migration works on both SQLite and PostgreSQL. | `backend/alembic/env.py`, `001_initial_schema.py`, `backend/app/main.py` |
| **SQLite** | Built-in Python `sqlite3` (`aiosqlite 0.22.1` installed) | Zero-configuration local file DB (`crowdsense_dev.db`) with `PRAGMA foreign_keys=ON` so developers can run locally without Docker/Postgres. | `backend/app/core/config.py`, `backend/app/database/session.py` |
| **PostgreSQL 16 + `psycopg`** | `postgres:16-alpine` (Docker); `psycopg 3.3.8` installed locally | Enterprise production RDBMS with native UUIDs, JSONB indexing, and connection pre-pinging. *(Wait: `psycopg` & `aiosqlite` are missing from `requirements.txt` — see Doc 13.)* | `docker-compose.yml`, `backend/tests/verify_postgresql_live.py` |
| **Argon2id (`argon2-cffi`)** | `25.1.0` installed locally | Memory-hard OWASP-recommended password hashing (`time_cost=3, memory_cost=65536, parallelism=4`). *(Missing from `requirements.txt`.)* | `backend/app/core/security.py` |
| **PyJWT** | `2.15.1` installed locally | Issues and verifies HS256 access tokens (15 min) and refresh tokens (7 days) with `jti`, `sub`, `iat`, `exp`, `type` claims. *(Missing from `requirements.txt`.)* | `backend/app/core/security.py`, `backend/app/services/auth_service.py` |

---

## 5. Frontend Frameworks & Libraries (`frontend/package.json`)

| Package | Version | What & Why | Where Used |
|---|---|---|---|
| **React & ReactDOM** | `^19.3.1` | Component UI library powering all 12 views and stateful contexts. | `frontend/src/` |
| **Vite** | `^8.3.6` | Fast ESM dev server (`:5173`), `/api` proxy to `:8000`, and production bundler (`vite build`). | `frontend/vite.config.ts` |
| **Tailwind CSS & PostCSS** | `^3.4.17` | Utility-first styling with custom `brand` blue, `navy`, and `comfort` semantic palette tokens. | `frontend/tailwind.config.js`, `frontend/src/` |
| **React Router DOM** | `^7.18.7` | Client-side routing with `ProtectedRoute` and `PublicOnlyRoute` auth guards. | `frontend/src/routes/` |
| **TanStack React Query** | `^5.108.4` | Async server-state caching, loading skeletons, and query invalidation (e.g., invalidating bookmarks on save). | `frontend/src/App.tsx`, Dashboard/Explore/History/Profile pages |
| **Axios** | `^1.21.1` | HTTP client with automatic `Bearer` header injection and queued `401` token refresh rotation. | `frontend/src/services/client.ts` |
| **Recharts** | `^3.11.1` | Responsive composed area/line chart displaying footfall forecast points and 80% confidence interval bands. | `frontend/src/components/charts/ForecastChart.tsx` |
| **React Hook Form + Zod** | `^7.92.0`, `^4.6.7` | Declarative form validation on Login and Register pages. | `frontend/src/pages/public/LoginPage.tsx`, `RegisterPage.tsx` |
| **Lucide React** | `^1.80.0` | Clean SVG icon set across navbars, sidebars, cards, and gauges. | Throughout `frontend/src/` |

---

## 6. Third-Party Integrations, Hosting & Dev Tools

- **External Data Source:** **Smart Dublin / data.gov.ie** CSV endpoints (downloaded via `urllib.request` in `src/data/footfall/ingest_dublin.py`, CC-BY 4.0) + **UCF-QNRF** dataset loader support (not auto-downloaded).
- **LLM Integration (Prepared Interface Only):** `MockLLMProvider` handles all onboarding extraction locally; `LLM_PROVIDER` and `LLM_API_KEY` exist in `config.py` / `.env.example`, **no live Gemini/OpenAI SDK or HTTP client is implemented yet**.
- **Hosting / Deployment Services:** **None configured yet** (no `Dockerfile`, Kubernetes, Render/Railway/AWS/Vercel manifests exist; only local `docker-compose.yml` for Postgres 16).
- **Package Managers & Dev Tools:** `pip` (Python), `npm` (Node.js — `pnpm`/`yarn` unused), `pytest` (`9.2.0`), `vitest` (`5.1.1`) + `jsdom` + Testing Library, `ruff` (`0.17.3`), `oxlint` (`1.90.0`).
