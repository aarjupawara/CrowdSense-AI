# CrowdSense AI — Final Project Audit Report

**Audit Date:** December 5, 2026  
**Audited Baseline:** Git commit `a6c735b` (`main`, 269 tracked files) + Live Workspace Disk State (December 5, 2026)  
**Audit Scope:** Full-stack code, ML/CV pipelines, data artifacts, API contracts, database persistence, authentication/security, tests, Git hygiene, GitHub readiness, and interview readiness

---

## 1. Executive Summary & Overall Status

CrowdSense AI ("Know before you go. Go where you feel comfortable.") is a full-stack AI/ML platform combining **Smart Dublin pedestrian footfall forecasting**, **CSRNet crowd counting (prototype)**, **rule-based personalized crowd comfort intelligence**, a **37-route FastAPI backend with Argon2id/JWT auth**, and a **12-page React 19 + TypeScript frontend**.

A strict, evidence-based audit across source code, artifacts, Git history, and live runtime commands shows strong core engineering alongside **three critical blockers** that prevent the live system from running cleanly today:

1. **Working Tree Deletion (`Dec 5, ~10:28`):** After commit `a6c735b` (`10:26:54`), **149 tracked files** (`.env.example`, `.gitignore`, `docker-compose.yml`, `artifacts/footfall/*`, `data/processed/*`, all `backend/` files, and `frontend/package.json` + components/context/pages) were deleted from disk (` D` vs `HEAD`). Everything remains intact in commit `a6c735b` and is recoverable via `git restore .` (not run during this read-only audit).
2. **Six Live Frontend ↔ Backend API Contract Mismatches (Hidden by Mock Mode):** `DestinationExplorerPage`, `DestinationDetailPage`, `ConversationalOnboardingPage`, `CrowdVisionPage`, `ComfortAssessmentPage`, `HistoryPage` (feedback), and `ProfileManagementPage` expect DTO fields or enums that differ from live FastAPI responses when `VITE_ENABLE_MOCK_MODE=false`.
3. **Partial In-Memory Wiring & Unverified PostgreSQL:** Three live routers (`onboarding`, `profiles`, `feedback`) still write to singleton `InMemory*Repository` dictionaries (`memory.py`) rather than SQLAlchemy (`Postgres*Repository`), `PostgresProfileRepository` has a `QueueTolerance.MODERATE_WAIT` typo in its fallback branch, and live PostgreSQL 16 testing (`verify_postgresql_live.py`) remains `BLOCKED` locally (no Docker CLI, port `5432` inaccessible).

**Weighted Overall Completion:** **`63.95%` (~`64%`)** across the 14 audited modules (detailed in [FINAL_COMPLETION_SCORECARD.md](./FINAL_COMPLETION_SCORECARD.md)).

---

## 2. Live Verification & Baseline Execution Summary

Full command-by-command outputs are recorded in [FINAL_TEST_RESULTS.md](./FINAL_TEST_RESULTS.md).

### A. Live Checks Executed on December 5, 2026 (Current Disk State)
| Check | Result | Status | Notes |
|---|---|---|---|
| **Python Dependency Imports** | `ALL PYTHON DEPS IMPORTABLE` (`exit 0`) | **PASS** | Runtime packages present in Python 3.12.4, though 5 are omitted from `requirements.txt`. |
| **Backend Import (`backend.app.main`)** | `ModuleNotFoundError` (`exit 1`) | **FAIL** | Blocked by Dec 5 working-tree deletion of `backend/` (present in `a6c735b`). |
| **Backend Pytest (`backend/tests`)** | `file or directory not found` (`exit 4`) | **FAIL** | `backend/tests/` deleted on disk until `git restore .`. |
| **Core ML & Personalization (`pytest tests/ -v`)** | **20 passed, 4 failed** (`39.59s`) | **FAIL** | All 4 failures stem strictly from missing `.parquet` / `.joblib` artifacts on disk (`test_processed_footfall_dataset`, `test_footfall_predictor_service_multi_horizon`, `test_missing_recent_readings_error`, `test_quieter_time_recommendation`). |
| **Footfall Artifact Load (`FootfallPredictor`)** | `FileNotFoundError` | **FAIL** | `artifacts/footfall/footfall_model.joblib` deleted on disk until `git restore .`. |
| **CSRNet Model Load & Inference** | `VISION INFER COUNT: 8`, `HEATMAP_LEN: 9634` (`exit 0`) | **PASS** | `csrnet_checkpoint.pth` (`186.16 MB`) loaded on CPU and generated a Base64 PNG heatmap on `img_0001.jpg`. |
| **Python Lint (`ruff check src/ tests/`)** | `All checks passed!` (`exit 0`) | **PASS** | Zero lint issues on remaining `src/` and `tests/` files. |
| **SQLite Dev DB (`crowdsense_dev.db`)** | `SELECT 1` -> `(1,)`, 9 tables present | **PASS** | Schema migrated cleanly (`alembic_version` + 8 domain tables). |
| **PostgreSQL (`127.0.0.1:5432`) & Docker** | `PermissionError [WinError 10013]` / `docker` missing | **BLOCKED** | No Docker or PostgreSQL 16 service running locally. |
| **Frontend Tests & Build (`npm --prefix frontend ...`)** | `ENOENT ... frontend\package.json` (`exit 1`) | **FAIL** | `frontend/package.json` and root configs deleted on disk until `git restore .`. |
| **Live E2E Browser Flow (`VITE_ENABLE_MOCK_MODE=false`)** | Zero E2E tests in repository | **NOT TESTED** | Code inspection confirms 6 DTO/enum mismatches even after `git restore .`. |

### B. Pre-Deletion Full-Tree Baseline (December 4, 2026)
Executed prior to the Dec 5 disk deletion on the full `a6c735b` tree:
- `python -m pytest -q` (outside restricted sandbox): **105 passed / 105 collected** (`24` in `tests/` + `81` across 15 files in `backend/tests/`, using in-memory SQLite + mocked ML predictors).
- `python -m ruff check src/ backend/ tests/`: **All checks passed! (`0` errors)**.
- `npm --prefix frontend test -- --run`: **11 passed** (4 files: `Badge`, `Button`, `ComfortGauge`, `client`; zero page tests).
- `npm --prefix frontend run lint` (`oxlint`): **0 errors, 5 warnings** (`63` files).
- `npx --prefix frontend tsc -p frontend/tsconfig.app.json --noEmit`: **0 errors** (excludes `src/tests`).

---

## 3. 14-Module Completion Scorecard (~64%)

Matches [FINAL_COMPLETION_SCORECARD.md](./FINAL_COMPLETION_SCORECARD.md):

| # | Module | Weight | Completion | Status | Key Reality Check |
|---:|---|---:|---:|---|---|
| 1 | Dataset and preprocessing | 8% | **85%** | **PARTIALLY COMPLETE** | `1,052,064` Dublin rows (`41` corridors, 2023–2025); Parquet deleted on disk; `eda_summary.json` still reflects 2023–2024; full UCF-QNRF (4.55 GB) not downloaded. |
| 2 | Footfall forecasting | 10% | **80%** | **PARTIALLY COMPLETE** | 17 causal features, chronological splits, 1h XGBoost MAE `138.28` vs Persistence `150.53` ($R^2=0.8598$); `predict.py` reuses `h1` artifact for `3h–24h`; `.joblib` deleted on disk. |
| 3 | Computer vision | 5% | **55%** | **PARTIALLY COMPLETE** | CPU inference + Base64 heatmap PNG verified live on Dec 5; `CrowdVisionPage.tsx` has response key & double Base64 prefix bugs. |
| 4 | CSRNet | 5% | **40%** | **PARTIALLY COMPLETE** | VGG-16 + 6 dilated convs architecture works cleanly, **but** weights were trained 12 epochs on 4 synthetic calibration images (`MAE 55.9`), not full UCF-QNRF GPU training. |
| 5 | Personalization | 8% | **75%** | **PARTIALLY COMPLETE** | Persona-differentiated deterministic comfort scoring & quieter-time recommendations verified; `MockLLMProvider` only; `ComfortService` reads RAM profiles. |
| 6 | Backend | 12% | **75%** | **PARTIALLY COMPLETE** | 37 FastAPI routes, standardized envelopes, `RequestIDMiddleware`, `/ready` DB probe; `backend/` deleted on disk; `requirements.txt` omits 5 deps; 3 routers still use RAM. |
| 7 | Database | 8% | **70%** | **PARTIALLY COMPLETE** | 8 ORM models, Alembic `001_initial_schema.py`, SQLite auto-migrate; live Postgres `BLOCKED`; `profile_repository.py` `MODERATE_WAIT` typo; missing `optional_max_crowd_threshold` column. |
| 8 | Frontend | 10% | **50%** | **PARTIALLY COMPLETE** | 12 React 19 + TS pages, Tailwind primitives, Axios refresh queue; files deleted on disk; synthetic `0.72/0.85/0.94` chart ratios & hardcoded `recent_counts`. |
| 9 | API integration | 10% | **35%** | **PARTIALLY COMPLETE** | `/auth/*`, `/destinations/saved`, `/comfort/history`, `/forecast/*` align; **6 live UI↔API mismatches** break live mode (`Explore`, `Detail`, `Onboarding`, `Vision`, `Comfort`, `Feedback`, `Profile`). |
| 10 | Authentication | 7% | **85%** | **COMPLETE** *(needs disk restore & hardening)* | Argon2id, HS256 JWT rotation, SHA-256 hashed refresh tokens with replay revocation; non-auth private routes still permit `dev_user` fallback (`get_current_active_user`). |
| 11 | Testing | 6% | **55%** | **PARTIALLY COMPLETE** | 105 pytest + 11 vitest on Dec 4 tree, 20/24 in `tests/` on Dec 5 disk; zero page tests, zero Playwright E2E tests, live Postgres untested. |
| 12 | Security | 5% | **55%** | **PARTIALLY COMPLETE** | Zero leaked secrets, masked DB logs, `.env` ignored; default dev `JWT_SECRET_KEY` permitted in prod, `SecurityRedactingFormatter` is a `pass` no-op, no rate limiting. |
| 13 | Deployment | 3% | **20%** | **NOT IMPLEMENTED** | Only local Postgres `docker-compose.yml` + `.env.example`; no Dockerfiles, CI/CD workflow, or cloud hosting config. |
| 14 | Documentation | 3% | **90%** | **COMPLETE** | Updated `README.md`, `docs/INTERVIEW_PREPARATION.md`, `PROJECT_COMPLETE_DOCUMENTATION/`, and `reports/` accurately capture real system behavior and gaps. |

$$\text{Weighted Overall} = 6.80 + 8.00 + 2.75 + 2.00 + 6.00 + 9.00 + 5.60 + 5.00 + 3.50 + 5.95 + 3.30 + 2.75 + 0.60 + 2.70 = \mathbf{63.95\%} \approx \mathbf{64\%}$$

---

## 4. Ten Final Readiness Verdicts

| # | Question | Verdict |
|---:|---|---|
| 1 | Functionally complete? | **NOT READY** |
| 2 | AI/ML implementation complete? | **NEEDS WORK** |
| 3 | Computer vision module complete? | **NOT READY** |
| 4 | Backend integration complete? | **NEEDS WORK** |
| 5 | Frontend integration complete? | **NOT READY** |
| 6 | Database integration complete? | **NEEDS WORK** |
| 7 | Testing sufficient? | **NEEDS WORK** |
| 8 | Safe to publish on GitHub? | **NEEDS WORK** |
| 9 | Ready for resume? | **NEEDS WORK** |
| 10 | Ready for technical interview? | **READY (with Honest Framing)** |

---

## 5. Security, GitHub & Resume/Interview Readiness

### A. Security Summary
- **Secrets Check:** Zero real secrets committed (`git grep` found only placeholders like `change_me` and blank `LLM_API_KEY`).
- **Hardening Needed Before Production:** Reject default `JWT_SECRET_KEY` when `APP_ENV=production`; replace `get_current_active_user` with `require_authenticated_user` on protected user endpoints; implement regex redaction inside `SecurityRedactingFormatter`; add rate limiting and security headers; avoid unsafe `pickle` deserialization anywhere in production paths.

### B. GitHub Publishing Summary
Full checklist in [FINAL_GITHUB_READINESS.md](./FINAL_GITHUB_READINESS.md):
- **Large File Check:** `artifacts/crowd_vision/csrnet_checkpoint.pth` is **186.16 MB** (`> 100 MB` GitHub limit) and properly ignored by `.gitignore` in `a6c735b`. Next largest on-disk ignored file: `legacy/models/comfort_model_improved.pkl` (`7.65 MB`). Committed binaries in `a6c735b` (`dublin_footfall_hourly.parquet` at `3.14 MB`, `footfall_model.joblib` at `0.70 MB`) are safely under 50 MB.
- **Why Not Push Today:** `149` files are currently deleted in the working tree (` D`), `requirements.txt` omits 5 runtime packages, `a6c735b:.gitignore` contains duplicate rules (lines 79–122), no `LICENSE` file exists, and two separate remotes (`origin` vs `crowdsense-ai`) are out of sync with `a6c735b`.

### C. Resume & Technical Interview Summary
- **Resume Readiness (`NEEDS WORK`):** Once `git restore .` and Critical fixes `C1–C5` + `H1–H2` are completed (~1–2 focused days), this becomes a strong portfolio project.
- **Strongest Verified Engineering Points:**
  1. `1,052,064`-row Smart Dublin pedestrian pipeline (`41` corridors, 2023–2025) with strict causal lags and chronological evaluation (`1h` XGBoost MAE `138.28`, $R^2=0.8598$ vs Persistence `150.53`).
  2. Multi-router FastAPI architecture (`37` routes) with Argon2id, HS256 JWT rotation + refresh replay revocation, and Alembic-managed dual SQLite/PostgreSQL schema portability.
  3. Explainable, deterministic comfort decision engine that handles missing telemetry explicitly via `insufficient_data` instead of inventing scores.
- **Claims You Must Avoid in Interviews:**
  - Do **not** claim live real-time Dublin sensor ingestion (dataset spans 2023–2025).
  - Do **not** claim UCF-QNRF benchmark accuracy for CSRNet (calibration-suite prototype only: 12 CPU epochs on 4 synthetic images, `MAE 55.9`).
  - Do **not** claim live PostgreSQL deployment or passing browser E2E tests until executed.
  - Do **not** describe `MockLLMProvider` or rule-based comfort scoring as a trained neural/LLM model.

---

## 6. Main Project Risks & Prioritized Next Steps

Full implementation specifications reside in [FINAL_REMAINING_TASKS.md](./FINAL_REMAINING_TASKS.md).

1. **Restore Working Tree (`C1`):** Run `git restore .` (after user confirmation) to recover all 149 files from commit `a6c735b`.
2. **Repair Live Stack Integration (`C2`, `C3`, `C4`):** Update `requirements.txt`, wire `onboarding`/`profiles`/`feedback` routers to `Postgres*Repository`, fix `QueueTolerance.MODERATE_WAIT`, and align all 6 frontend DTO/enum mismatches.
3. **Eliminate Synthetic & Single-Horizon Shortcuts (`H1`, `H2`, `C5`):** Serve true `h3–h24` `.joblib` models, remove synthetic chart ratios (`0.72/0.85/0.94`) & hardcoded `recent_counts`, deduplicate `.gitignore`, add `LICENSE`, and clean remote alignment.
4. **Verify End-to-End & Security (`H3`, `H4`):** Re-run `pytest`, `vitest`, `oxlint`, `tsc`, exercise all 12 pages live with `VITE_ENABLE_MOCK_MODE=false`, harden `JWT_SECRET_KEY`/`require_authenticated_user`, and validate live PostgreSQL 16 when Docker/DB is available.
5. **Audit Reports & Docs Index:**
   - [FINAL_COMPLETION_SCORECARD.md](./FINAL_COMPLETION_SCORECARD.md)
   - [FINAL_TEST_RESULTS.md](./FINAL_TEST_RESULTS.md)
   - [FINAL_REMAINING_TASKS.md](./FINAL_REMAINING_TASKS.md)
   - [FINAL_GITHUB_READINESS.md](./FINAL_GITHUB_READINESS.md)
   - [README.md](./../README.md) & [INTERVIEW_PREPARATION.md](./../docs/INTERVIEW_PREPARATION.md)
