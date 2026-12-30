# CrowdSense AI — Final Project Completion Scorecard

**Audit Date:** December 5, 2026  
**Audited Scope:** Commit `a6c735b` (`main`) + Live Workspace State on Disk (December 5, 2026)

---

## 1. 14-Module Completion Scorecard

> **Note on Dec 5 Disk State:** Commit `a6c735b` contains all 269 tracked project files, but **149 tracked files** (`backend/`, `artifacts/footfall/*`, `data/processed/*`, `frontend/package.json`, `.gitignore`, `.env.example`, `docker-compose.yml`, etc.) were deleted from the working directory after `a6c735b`. Percentages below reflect true engineering completeness across the codebase preserved in `a6c735b`, penalized honestly for missing integration, unverified systems, and current disk state.

| # | Module | Completion | Status | Verified Evidence | Remaining Work |
|---|---|---|---|---|---|
| 1 | **Dataset and preprocessing** | **85%** | **PARTIALLY COMPLETE** | `src/data/footfall/ingest_dublin.py` parses 2023–2025 CSVs into `1,052,064` hourly rows (`41` corridors); `density_map.py` & `ingest_qnrf.py` verified by `tests/test_data_ingestion.py` (5/6 pass on disk today). | Restore `dublin_footfall_hourly.parquet` (`a6c735b`) to disk (`git restore .`); update `reports/footfall/eda_summary.json` (still reflects 2023–2024 `692,945` rows); full UCF-QNRF (4.55 GB) not downloaded. |
| 2 | **Footfall forecasting** | **80%** | **PARTIALLY COMPLETE** | 17 zero-leakage causal features (`footfall_features.py`), chronological Train/Val/Test split (`create_chronological_splits`), XGBoost beats Persistence (`138.28` vs `150.53` MAE, $R^2=0.8598$, WAPE `24.33%`), empirical `q10`/`q90` bounds (`a6c735b`). | Restore `artifacts/footfall/*` to disk; save & load separate `h3/h6/h12/h24` models in `train.py`/`predict.py` instead of reusing the 1h artifact for all horizons. |
| 3 | **Computer vision** | **55%** | **PARTIALLY COMPLETE** | `CrowdVisionPredictor` (`src/models/crowd_vision/predict.py`) loads `csrnet_checkpoint.pth` (`186.16 MB`) on CPU, ran live on `img_0001.jpg` (`count: 8`, heatmap Base64 `9,634` chars), and `CrowdVisionService` validates size/MIME/dimensions. | Fix `CrowdVisionPage.tsx` JSON field mismatches (`estimated_people_count`, `density_heatmap`, double `data:image/png;base64,` prefix, `inference_latency_ms`). |
| 4 | **CSRNet** | **40%** | **PARTIALLY COMPLETE** | Architecture (`csrnet.py`: VGG-16 `features[:23]` + 6 dilated convs `d=2` + `1x1` conv) and training loop (`train.py`) work (`test_csrnet_architecture_shapes` passes). | Checkpoint was trained for **12 epochs on CPU using 4 synthetic calibration images** (`MAE 55.9` on 2 images). Full UCF-QNRF (`1,535` images) GPU training and benchmark evaluation have not been performed. |
| 5 | **Personalization** | **75%** | **PARTIALLY COMPLETE** | `profile_schema.py`, `question_strategy.py` (`Q1–Q6`), `MockLLMProvider`, `PersonalizedComfortEngine`, and `QuieterTimeRecommender` verified by `tests/test_personalization.py` (8/9 pass on disk; persona differentiation confirmed). | Replace `MockLLMProvider` with optional real Gemini/OpenAI provider; align `phase3_audit_report.md` documentation with actual discrete scoring logic; fix `ComfortService` reading RAM profiles. |
| 6 | **Backend** | **75%** | **PARTIALLY COMPLETE** | FastAPI app (`a6c735b`) exposes 37 routes across 9 v1 routers + root, standardized error envelopes, `RequestIDMiddleware`, and `/ready` live DB probe. | Restore `backend/` to disk; add missing deps (`argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, `ruff`) to `requirements.txt`; wire `onboarding`, `profiles`, `feedback` routers to SQLAlchemy instead of `memory.py`. |
| 7 | **Database** | **70%** | **PARTIALLY COMPLETE** *(Postgres **BLOCKED**)* | 8 SQLAlchemy 2.0 ORM models, `001_initial_schema.py` Alembic migration, dual SQLite dev fallback + strict prod SQLite rejection (`config.py`), 9 tables verified in `crowdsense_dev.db` (`SELECT 1` passed). | **Live PostgreSQL 16 (`verify_postgresql_live.py`) is BLOCKED** locally (port `5432` PermissionError, no Docker); fix `QueueTolerance.MODERATE_WAIT` fallback typo in `profile_repository.py`; add `optional_max_crowd_threshold` column migration. |
| 8 | **Frontend** | **50%** | **PARTIALLY COMPLETE** | 12 React 19 + TypeScript pages, Tailwind UI primitives, `ProtectedRoute`/`PublicOnlyRoute`, Axios `401` refresh queue, `oxlint`/`tsc`/`vitest` passed Dec 4 (`a6c735b`). | Restore deleted `frontend/` files (`package.json`, `components/`, `context/`, `pages/comfort..profile/`) from `a6c735b`; remove fabricated `T-3h..T-1h` ratios in `ForecastChart.tsx` and hardcoded `recent_counts` in `DestinationDetailPage.tsx`. |
| 9 | **API integration** | **35%** | **PARTIALLY COMPLETE** *(Live UI **BROKEN**)* | `/auth/*`, `/destinations/saved`, `/comfort/history`, `/forecast/*`, and `/health`/`/ready` match backend routes; Axios JWT rotation works in unit tests. | **6 live Frontend ↔ Backend DTO/enum mismatches** crash or return `422` / `insufficient_data` when Mock Mode is off (`Explore`, `Detail`, `Onboarding`, `Vision`, `Comfort`, `Feedback`, `ProfileSummary`). Zero live browser E2E tests executed. |
| 10 | **Authentication** | **85%** | **COMPLETE** *(in `a6c735b`; needs disk restore & route hardening)* | Argon2id password hashing, HS256 access (`15m`) & refresh (`7d`) JWTs, SHA-256 hashed `refresh_tokens`, atomic rotation with replay revocation, `verify_user_ownership()` (`403`), verified via `test_auth_api.py` & `verify_phaseA_local_runtime.py`. | Switch private non-auth routes from `get_current_active_user` (allows `dev_user` fallback in dev mode) to `require_authenticated_user`; reject default dev `JWT_SECRET_KEY` when `APP_ENV=production`. |
| 11 | **Testing** | **55%** | **PARTIALLY COMPLETE** | Dec 4 full-tree baseline passed `105/105` pytest + `11/11` vitest; Dec 5 live disk passes `20/24` in `tests/` + `ruff src/ tests/` clean. | Restore deleted files to restore `105/105` pytest & `vitest`; add frontend page tests & live Playwright E2E tests (`MockMode=false`); run live Postgres suite. |
| 12 | **Security** | **55%** | **PARTIALLY COMPLETE** | Argon2id, token replay revocation, masked DB URLs in `session.py`/`config.py`, `.env` ignored by `.gitignore`, zero real secrets found. | Enforce non-default `JWT_SECRET_KEY` in prod; implement real regex redaction in `SecurityRedactingFormatter` (currently `pass`); add `slowapi` rate limiting & security headers; consider `HttpOnly` refresh cookies. |
| 13 | **Deployment** | **20%** | **NOT IMPLEMENTED** *(local Postgres Compose only)* | `docker-compose.yml` exists in `a6c735b` for local Postgres 16; `frontend/.env.example` & `.env.example` exist. | Create `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.prod.yml`, `.github/workflows/ci.yml`; provision cloud Postgres + hosting; fix incomplete `requirements.txt`. |
| 14 | **Documentation** | **90%** | **COMPLETE** | `README.md`, `docs/INTERVIEW_PREPARATION.md`, `PROJECT_COMPLETE_DOCUMENTATION/`, `reports/` suite accurately document architecture, limitations, and setup. | Fix stale `phase3_audit_report.md` formula note / `eda_summary.json` timestamp mismatch when re-running EDA; add real live UI screenshots after FE fixes. |

---

## 2. Honest Overall Completion Calculation (No Inflation)

Assigning balanced architectural weights across the 14 modules (summing to `100%`):

$$\begin{aligned}
\text{Overall} &= 0.08(85) + 0.10(80) + 0.05(55) + 0.05(40) + 0.08(75) + 0.12(75) + 0.08(70) \\
&\quad + 0.10(50) + 0.10(35) + 0.07(85) + 0.06(55) + 0.05(55) + 0.03(20) + 0.03(90) \\
&= 6.80 + 8.00 + 2.75 + 2.00 + 6.00 + 9.00 + 5.60 + 5.00 + 3.50 + 5.95 + 3.30 + 2.75 + 0.60 + 2.70 \\
&= \mathbf{63.95\%} \approx \mathbf{64\%}
\end{aligned}$$

**Why ~64% is accurate (not 95%+):** Although individual code layers (XGBoost training, FastAPI routers, SQLAlchemy ORM, React design system) are strongly built, **API integration (`35%`), CSRNet benchmark training (`40%`), Deployment (`20%`), and the Dec 5 working-tree deletion** mean the full end-to-end live stack does not yet operate cleanly out of the box without targeted fixes.

---

## 3. Final Readiness Decisions

| Evaluation Question | Verdict | Honest Justification |
|---|---|---|
| **1. Is the application functionally complete?** | **NOT READY** | Live disk is missing 149 files (`git restore .` needed); 3 routers still write to RAM; 6 live frontend↔backend DTO mismatches prevent full live browser flows. |
| **2. Is the AI/ML implementation complete?** | **NEEDS WORK** | Engine 1 (`XGBoost`) + Personalization are genuinely strong, **but** `predict.py` reuses the 1h model across 3h–24h and `ConversationManager` uses keyword-only `MockLLMProvider`. |
| **3. Is the computer vision module complete?** | **NOT READY** | Implemented as a **verified prototype** (12 epochs on 4 synthetic calibration images, `MAE 55.9`); full UCF-QNRF GPU training & live UI field fixes remain. |
| **4. Is backend integration complete?** | **NEEDS WORK** | `auth`, `/destinations/saved`, and `/comfort/history` persist to DB cleanly; `onboarding`, `profiles`, and `feedback` still use `memory.py` RAM dicts, and `requirements.txt` omits auth/DB deps. |
| **5. Is frontend integration complete?** | **NOT READY** | UI components & Mock Mode look polished, **but** 6 schema mismatches crash `Explore`/`Detail` or fail (`422` / `insufficient_data`) against live FastAPI, plus files are deleted on disk today. |
| **6. Is database integration complete?** | **NEEDS WORK** | SQLite auto-migration & 8-table schema work well; live PostgreSQL 16 verification is **BLOCKED** locally, `profile_repository.py` has `MODERATE_WAIT` bug, and 3 routers aren't wired yet. |
| **7. Is testing sufficient?** | **NEEDS WORK** | Python unit/API coverage was strong on Dec 4 (`105/105`), **but** live Postgres is untested, frontend has only `11` component/client tests, and zero live browser E2E tests exist. |
| **8. Is it safe to publish on GitHub?** | **NEEDS WORK** | Zero real secrets exist and `186 MB` `.pth` is gitignored, **but** must first restore 149 disk files, fix `requirements.txt`, clean duplicate `.gitignore`, add `LICENSE`, and resolve dual remotes. |
| **9. Is it ready for a resume?** | **NEEDS WORK** | Strong engineering story once disk files are restored + `requirements.txt` & FE/DB wiring fixes are applied (~1–2 days); risky today if a recruiter clones and tries to boot live. |
| **10. Is it ready for a technical interview?** | **READY (with Honest Framing)** | If you have studied `docs/INTERVIEW_PREPARATION.md` and honestly frame CSRNet as a prototype, Footfall as historical (`2023–2025`), and DB/UI integration gaps transparently, you can defend every design decision credibly. |
