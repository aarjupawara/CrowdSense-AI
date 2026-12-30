# 15 — Final Project Status Classification

Based strictly on inspected code, commit `a6c735b`, live disk state (Dec 5, 2026), and executed tests, this report classifies every subsystem honestly without inflation.

---

## 1. Feature & Subsystem Status Matrix

| Subsystem / Feature | Classification | Evidence & Reasoning |
|---|---|---|
| **Dublin Footfall Ingestion & Causal Feature Pipeline** | **COMPLETED** | Real 2023–2025 CSV parsing, 1,052,064-row Parquet output, zero-leakage lag/rolling transforms, chronological splits. *(Needs `git restore .` for parquet file on disk.)* |
| **Engine 1: XGBoost Footfall Model Training & Benchmark** | **COMPLETED** | Beats all 3 naive baselines across 1h/3h/6h/12h/24h on H2 2025 test data; `footfall_model.joblib` + metrics saved (`a6c735b`). *(Predict uses 1h model for all horizons.)* |
| **Dual-Mode DB Config, SQLite Dev Runtime & Alembic** | **COMPLETED** | `config.py` + `session.py` + `001_initial_schema.py` + `/ready` DB probe + `verify_phaseA_local_runtime.py` verified. |
| **JWT Authentication, Argon2id & Token Rotation** | **COMPLETED** | `auth.py` + `AuthService` + `PostgresUserRepository`/`RefreshTokenRepository` fully DB-backed and tested end-to-end. |
| **Saved Destination Bookmarks & Comfort History DB** | **COMPLETED** | `destinations.py` (`/saved`) and `comfort.py` (`/assess` save + `/history`) persist directly to SQLite/PostgreSQL. |
| **Frontend Foundation, Design System & Routing Shell** | **COMPLETED** | React 19, Vite 8, Tailwind 3, AuthContext, Axios refresh interceptor, 12 routes, Mock Mode, `tsc`/`oxlint` clean (`a6c735b`). |
| **Documentation & Engineering Audit Trail** | **COMPLETED** | `README.md`, 36 `reports/` files, plus `PROJECT_COMPLETE_DOCUMENTATION/`. |
| **Multi-Horizon Dedicated Artifact Serving (`3h..24h`)** | **PARTIALLY COMPLETED** | Trained and evaluated in `train.py`, but only `h1` artifact is saved/loaded in `predict.py`. |
| **Personalized Comfort Engine & Quieter-Time Finder** | **PARTIALLY COMPLETED** | Engine & recommender work cleanly in Python/backend tests, but `ComfortService` reads profiles from RAM and `ComfortAssessmentPage.tsx` misses `footfall_forecast` + mismatches status enums. |
| **Onboarding Chat, Comfort Profiles & Visit Feedback** | **PARTIALLY COMPLETED** | Core logic & Postgres repositories exist and pass unit tests, **but live API routers still use RAM repos** AND frontend types mismatch backend JSON schemas. |
| **Engine 2: CSRNet Crowd Vision Pipeline** | **PARTIALLY COMPLETED** | Architecture, Gaussian maps, and Base64 heatmap inference work (`PROTOTYPE`); weights trained only on 4 synthetic calibration images, and `CrowdVisionPage.tsx` reads mismatched field names. |
| **Destinations & Forecasting UI Pages (Live Mode)** | **BROKEN** *(against live API; works in Mock Mode)* | `DestinationExplorerPage.tsx`, `DestinationDetailPage.tsx`, `ComfortAssessmentPage.tsx` crash (`corridor_type` undefined) when Mock Mode is off; `ForecastChart.tsx` fabricates `T-3h..T-1h` history. |
| **Current Working Directory Execution (Dec 5 Disk State)** | **BROKEN** *(until `git restore .`)* | 149 tracked files (`backend/`, `artifacts/footfall/`, `frontend/package.json`, `.gitignore`) were deleted from disk after commit `a6c735b`. |
| **Fresh `pip install -r requirements.txt` Reproducibility** | **BROKEN** | Missing `argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, `ruff`. |
| **PostgreSQL 16 Live Integration (`verify_postgresql_live.py`)** | **NEEDS VERIFICATION** | Script written, blocked locally due to no Docker/Postgres daemon. |
| **Cross-Stack Live Browser E2E Verification** | **NEEDS VERIFICATION** | Never run with `VITE_ENABLE_MOCK_MODE=false` across all 12 pages. |
| **Live LLM Provider Integration (Gemini / OpenAI)** | **NOT IMPLEMENTED** | `MockLLMProvider` only; `LLM_API_KEY` unused in `src/`. |
| **Rate Limiting, CSP Headers & Production Secret Validation** | **NOT IMPLEMENTED** | Planned hardening; dev `JWT_SECRET_KEY` and `dev_user` fallback need tightening/guards. |
| **Full UCF-QNRF GPU Training** | **PLANNED** | Hardware-dependent (`1,535` images, `4.55 GB`); honest `PROTOTYPE` disclosure currently enforced. |
| **Dockerfiles, CI/CD Workflows & Cloud Hosting** | **PLANNED** | Not created yet (Phase B/E roadmap). |

---

## 2. Overall Completion Assessment (Evidence-Based)

- **Backend / ML Architecture & Offline Core:** **~85% complete** (solid, well-tested algorithms, clean FastAPI routers, Argon2id/JWT auth, SQLAlchemy/Alembic schema).
- **Live End-to-End Full-Stack Integration (Frontend <-> Backend <-> DB):** **~60% functional** (works in frontend Mock Mode and isolated pytest suites, but broken across 5 live UI pages due to schema mismatches + 3 RAM-only endpoints + current disk deletion).
- **Production Cloud Deployment Readiness:** **~35% complete** (lacks live Postgres verification, Dockerfiles, CI/CD, rate limiting, and `requirements.txt` completeness).

**Bottom line:** You have built the hardest 80% of the engineering work, and only targeted integration, wiring, and packaging fixes stand between this codebase and a genuinely working full-stack application.
