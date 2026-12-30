# CrowdSense AI — Final Test & Verification Results

**Verification Dates:**
- **Live Disk Audit (Today):** December 5, 2026 (working tree missing 149 tracked files deleted after commit `a6c735b`)
- **Pre-Deletion Full-Tree Run:** December 4, 2026 (prior to Dec 5 disk deletion; identical committed codebase to `a6c735b`)

---

## 1. Live Verification Checks Executed on December 5, 2026

| Check | Command | Actual Output / Result | Status | Explanation |
|---|---|---|---|---|
| **Python Dependency Imports** | `python -c "import fastapi, uvicorn, pydantic, sqlalchemy, alembic, xgboost, torch, torchvision, sklearn, pandas, numpy, joblib, argon2, jwt, psycopg, aiosqlite; print('ALL PYTHON DEPS IMPORTABLE')"` | `ALL PYTHON DEPS IMPORTABLE` (`exit 0`) | **PASS** | All runtime libraries are installed in local Python 3.12.4 (note: 5 are missing from `requirements.txt`). |
| **Backend Module Import** | `python -c "import backend.app.main; print('BACKEND OK')"` | `ModuleNotFoundError: No module named 'backend.app.main'` (`exit 1`) | **FAIL** | All `.py` files under `backend/` were deleted from disk on Dec 5 at `~10:28` (recoverable via `git restore .` from `a6c735b`). |
| **Backend Test Suite** | `python -m pytest backend/tests` | `ERROR: file or directory not found: backend/tests` (`exit 4`) | **FAIL** | `backend/tests/*.py` files are missing on disk today until `git restore .`. |
| **Core ML & Personalization Tests** | `python -m pytest tests/ -v` | **20 passed, 4 failed** (`24` collected in `39.59s`) | **FAIL** | `test_processed_footfall_dataset`, `test_footfall_predictor_service_multi_horizon`, `test_missing_recent_readings_error`, and `test_quieter_time_recommendation` failed strictly with missing `.parquet` / `.joblib` (`FileNotFoundError` / `AssertionError`). |
| **Footfall Model Loading** | `python -c "from src.models.footfall.predict import FootfallPredictor; FootfallPredictor()"` | `FileNotFoundError: Model artifact not found at .../artifacts/footfall/footfall_model.joblib` | **FAIL** | `artifacts/footfall/footfall_model.joblib` is in `a6c735b` but deleted from disk today. |
| **CSRNet Model Loading & Inference** | `python -c "from src.models.crowd_vision.predict import CrowdVisionPredictor; p = CrowdVisionPredictor(); res = p.predict_image('data/interim/crowd_images/sample_qnrf/Test/img_0001.jpg', target_size=(256, 256), generate_heatmap=True); print('VISION INFER COUNT:', res['estimated_people_count'], 'HEATMAP_LEN:', len(res['density_heatmap_base64']))"` | `VISION INFER COUNT: 8 HEATMAP_LEN: 9634` (`exit 0`) | **PASS** | `csrnet_checkpoint.pth` (`186.16 MB`, gitignored) loaded on CPU and generated a Base64 heatmap PNG on `img_0001.jpg`. |
| **Python Lint (Remaining Disk)** | `python -m ruff check src/ tests/` | `All checks passed!` (`exit 0`) | **PASS** | All `src/` and `tests/` files on disk pass Ruff linting with 0 errors. |
| **SQLite Dev DB Connectivity** | `python -c "import sqlite3; con = sqlite3.connect('crowdsense_dev.db'); print(con.execute('SELECT 1').fetchone()); ..."` | `(1,)` + 9 tables (`alembic_version`, `users`, `user_profiles`, `conversations`, `conversation_messages`, `visit_feedback`, `saved_destinations`, `comfort_assessments`, `refresh_tokens`) | **PASS** | Local SQLite DB exists on disk (`152 KB`) with migrated schema intact. |
| **PostgreSQL Connectivity** | `python -c "import socket; ... s.connect(('127.0.0.1', 5432))"` | `PermissionError [WinError 10013]` on `127.0.0.1:5432` | **BLOCKED** | No PostgreSQL server running on port 5432; Docker not installed. |
| **Docker Compose Validation** | `docker compose config` | `docker : The term 'docker' is not recognized...` (`exit 1`) | **BLOCKED** | Docker CLI is unavailable on this machine (and `docker-compose.yml` is deleted from disk until `git restore .`). |
| **Frontend Tests** | `npm --prefix frontend test -- --run` | `npm error ENOENT ... frontend\package.json` (`exit 1`) | **FAIL** | `frontend/package.json` was deleted from disk on Dec 5 after commit `a6c735b`. |
| **Frontend Production Build** | `npm --prefix frontend run build` | `npm error ENOENT ... frontend\package.json` (`exit 1`) | **FAIL** | Cannot run Vite build until `frontend/package.json` and missing files are restored from `a6c735b`. |
| **API Health Endpoint Check** | Uvicorn startup against live disk | Cannot start (`backend/app/main.py` missing on disk) | **FAIL** | Blocked by Dec 5 disk deletion (`ModuleNotFoundError`). |
| **Live End-to-End Browser Flow (FE ↔ Live API)** | Browser/Playwright check with `VITE_ENABLE_MOCK_MODE=false` | No Playwright/Cypress E2E tests exist in repository | **NOT TESTED** | Code inspection confirms 6 DTO/enum mismatches that break live UI flows even after `git restore .`. |

---

## 2. Historical Full-Tree Baseline (Observed December 4, 2026 Before Disk Deletion)

These commands were executed and observed directly on **December 4, 2026** before the December 5 working-tree deletion (when all 269 tracked files in `a6c735b` were present on disk):

| Check | Command Executed (Dec 4, 2026) | Result Observed | Caveats / Notes |
|---|---|---|---|
| **Full Pytest Suite** | `python -m pytest -q` *(run outside restricted sandbox)* | **105 passed / 105 collected** (`0` failed) | `24` in `tests/` + `81` across 15 suites in `backend/tests/`. Note: `TestClient` hangs inside restricted Windows sandboxes due to `anyio.from_thread.start_blocking_portal` socket IPC; backend DB tests used in-memory SQLite (`sqlite:///:memory:`) and mocked ML predictors (`conftest.py`). |
| **Full Ruff Check** | `python -m ruff check src/ backend/ tests/` | **All checks passed!** (`0` errors) | — |
| **Frontend Unit Tests** | `npm --prefix frontend test -- --run` | **11 passed** (4 files: `Badge`, `Button`, `ComfortGauge`, `client`) | Zero page-level tests. |
| **Frontend Oxlint** | `npm --prefix frontend run lint` | **0 errors, 5 warnings** (`63` files) | 3 `set-state-in-effect` + 2 `only-export-components` warnings. |
| **TypeScript Strict Check** | `npx --prefix frontend tsc -p frontend/tsconfig.app.json --noEmit` | **0 errors** | Excludes `src/tests`. |

---

## 3. Summary Verdict on Testing Sufficiency

- **Python unit/integration coverage (on full tree):** Good for isolated ML, auth, and repository logic (`105` tests).
- **Database parity:** **SQLite-only verified.** Real PostgreSQL 16 verification (`verify_postgresql_live.py`) remains **BLOCKED**.
- **Frontend & End-to-End QA:** **Insufficient.** Only 11 isolated component/client tests exist; zero real-browser or live API-to-UI contract tests exist, allowing 6 breaking frontend↔backend mismatches to go undetected.
