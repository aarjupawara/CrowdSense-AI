# 03 — Complete File Structure

This document inventories the complete repository layout as committed in `a6c735b` alongside the **live December 5, 2026 disk state**.

> [!NOTE]
> **Status Legend Used Below:**
> - `[ON DISK]` — Currently present in the working directory on December 5, 2026.
> - `[IN a6c735b / DELETED FROM DISK]` — Safely committed inside Git commit `a6c735b`, but currently missing (` D`) in the working directory on disk due to the Dec 5 `10:28` working-tree deletion. Restorable via `git restore .`.
> - `[IGNORED / LOCAL ONLY]` — Present on disk, ignored by `.gitignore`, not stored in commit `a6c735b`.

---

## 1. High-Level Directory Tree

```text
Crawd Predication/
├── .env.example                          [IN a6c735b / DELETED FROM DISK]
├── .gitignore                            [IN a6c735b / DELETED FROM DISK]
├── .vscode/settings.json                 [IN a6c735b / DELETED FROM DISK]
├── README.md                             [ON DISK]
├── docker-compose.yml                    [IN a6c735b / DELETED FROM DISK]
├── pyproject.toml                        [ON DISK]
├── requirements.txt                      [ON DISK]
├── crowdsense_dev.db                     [IGNORED / LOCAL ONLY - 152 KB SQLite DB]
│
├── app/                                  [Empty legacy dir + __init__.py deleted from disk]
├── configs/                              [ON DISK - Empty directory]
├── docs/                                 [ON DISK - Empty directory]
│
├── src/                                  [ON DISK - Core ML & Personalization]
│   ├── data/
│   │   ├── footfall/                     (ingest_dublin.py, footfall_eda.py)
│   │   └── crowd_vision/                 (density_map.py, ingest_qnrf.py)
│   ├── evaluation/                       (regression_metrics.py, crowd_counting_metrics.py)
│   ├── features/                         (footfall_features.py)
│   ├── models/
│   │   ├── footfall/                     (baselines.py, train.py, predict.py)
│   │   └── crowd_vision/                 (csrnet.py, train.py, predict.py)
│   └── personalization/                  (profile_schema.py, question_strategy.py,
│                                          conversation_manager.py, comfort_engine.py,
│                                          recommendations.py, feedback_schema.py)
│
├── backend/                              [FastAPI + SQLAlchemy + Alembic]
│   ├── .env.example                      [IN a6c735b / DELETED FROM DISK]
│   ├── alembic.ini                       [IN a6c735b / DELETED FROM DISK]
│   ├── verify_runtime.py                 [IN a6c735b / DELETED FROM DISK]
│   ├── alembic/                          [env.py, script.py.mako, versions/001_initial_schema.py - IN a6c735b]
│   ├── app/                              [All .py source files IN a6c735b / DELETED FROM DISK; __pycache__ on disk]
│   │   ├── api/v1/endpoints/             (auth, comfort, destinations, feedback, forecast,
│   │   │                                  health, onboarding, profiles, vision)
│   │   ├── core/                         (config.py, exceptions.py, logging.py, security.py)
│   │   ├── database/                     (base.py, dependencies.py, session.py)
│   │   ├── middleware/                   (error_handling.py, request_id.py)
│   │   ├── models/                       (8 SQLAlchemy ORM model files)
│   │   ├── repositories/                 (interfaces.py, memory.py, postgres/* 7 adapters)
│   │   ├── schemas/                      (12 Pydantic v2 schema files)
│   │   ├── services/                     (10 business service files)
│   │   └── main.py
│   └── tests/                            [19 backend test/verification files - IN a6c735b / DELETED FROM DISK]
│
├── frontend/                             [React 19 + TypeScript + Vite SPA]
│   ├── .env                              [IGNORED / LOCAL ONLY]
│   ├── dist/                             [IGNORED / LOCAL ONLY - Built static bundle]
│   ├── node_modules/                     [IGNORED / LOCAL ONLY - npm packages]
│   ├── .env.example, .gitignore, .oxlintrc.json, package.json, package-lock.json,
│   │   index.html, tailwind.config.js, postcss.config.js, tsconfig*.json,
│   │   vite.config.ts, vitest.config.ts  [IN a6c735b / DELETED FROM DISK]
│   ├── public/                           (favicon.svg, icons.svg - IN a6c735b)
│   └── src/
│       ├── components/, context/         [IN a6c735b / DELETED FROM DISK]
│       ├── pages/comfort..profile/       [IN a6c735b / DELETED FROM DISK]
│       └── pages/public..settings..vision/, routes/, services/, types/, tests/, utils/ [ON DISK]
│
├── artifacts/
│   ├── crowd_vision/
│   │   ├── csrnet_checkpoint.pth         [IGNORED / LOCAL ONLY - 186.16 MB PyTorch checkpoint]
│   │   └── crowd_vision_metadata.json    [IN a6c735b / DELETED FROM DISK]
│   └── footfall/                         [footfall_model.joblib (712.7 KB), footfall_features.json,
│                                          footfall_evaluation_metrics.json - IN a6c735b / DELETED FROM DISK]
│
├── data/
│   ├── README.md                         [IN a6c735b / DELETED FROM DISK]
│   ├── raw/footfall/                     [IGNORED / LOCAL ONLY - 2023/2024/2025 CSVs + locations CSV (~8.5 MB)]
│   ├── interim/crowd_images/sample_qnrf/ [IGNORED / LOCAL ONLY - 6 sample .jpg + 6 .mat files]
│   └── processed/footfall/               [dublin_footfall_hourly.parquet (3.14 MB),
│                                          dublin_footfall_sample.csv (360.5 KB) - IN a6c735b / DELETED FROM DISK]
│
├── tests/                                [ON DISK - 3 Phase 1-3 test suites (24 tests)]
│   ├── test_data_ingestion.py
│   ├── test_ml_engines.py
│   └── test_personalization.py
│
├── legacy/                               [ON DISK except git-ignored .pkl status]
│   ├── app/app_flask.py                  [ON DISK]
│   ├── data/context_crowd_comfort.csv    [ON DISK - 139.7 KB]
│   ├── models/comfort_model_improved.pkl [IGNORED / LOCAL ONLY - 7.65 MB]
│   └── scripts/                          [ON DISK - dataset_synthetic.py, train_synthetic.py, test_synthetic.py]
│
└── reports/                              [ON DISK - 36 audit reports, metrics JSONs, and PNG plots]
```

---

## 2. Exact File Counts Observed

| Scope | Count | Notes |
|---|---|---|
| **Tracked in Git commit `a6c735b`** | **269 files** | Complete full-stack codebase (`src/`, `backend/`, `frontend/`, `tests/`, `reports/`, configs, footfall parquet & XGBoost joblib). |
| **Still present in working tree (Dec 5)** | **120 tracked + untracked/ignored** | Includes `src/` (22 files), `tests/` (3 files), `reports/` (36 files), `legacy/` (6 files), `frontend/src/pages/public..tests/` (~33 files), `README.md`, `pyproject.toml`, `requirements.txt`, plus ignored `raw/`, `interim/`, `csrnet_checkpoint.pth`, `frontend/dist/`, `frontend/.env`, `crowdsense_dev.db`. |
| **Missing from working tree vs `a6c735b`** | **149 tracked files** | `.env.example`, `.gitignore`, `.vscode/settings.json`, `app/__init__.py`, `artifacts/*`, `backend/*` (all source & test files), `data/README.md`, `data/processed/*`, `docker-compose.yml`, and `frontend/` root configs + `components/`, `context/`, `pages/comfort` through `pages/profile`. |

---

## 3. Hidden, Environment & Configuration Files

| File | Tracked in Git? | Contains Secrets? | Purpose |
|---|---|---|---|
| `.env.example` | Yes (`a6c735b`) | **No** (dev placeholder only) | Root environment template documenting SQLite dev default vs. PostgreSQL prod. |
| `backend/.env.example` | Yes (`a6c735b`) | **No** (placeholder `"change_me"`) | Backend-specific environment template. |
| `frontend/.env.example` | Yes (`a6c735b`) | **No** | Frontend template for `VITE_API_BASE_URL` and `VITE_ENABLE_MOCK_MODE`. |
| `frontend/.env` | **No** (ignored by `.gitignore`) | **No** | Active local settings: `VITE_API_BASE_URL=http://localhost:8000/api/v1`, `VITE_ENABLE_MOCK_MODE=false`. |
| `.gitignore` | Yes (`a6c735b`) | N/A | Updated in `a6c735b` to ignore `.env*`, `*.db`, `*.sqlite*`, `frontend/dist/`, `data/raw/`, `data/interim/`, `*.pth`, `*.pkl`, `__pycache__/`, `node_modules/`. |
| `.vscode/settings.json` | Yes (`a6c735b`) | **No** | Leftover 4-line editor config from initial July 2026 commit `47c53e3`. |
| `frontend/.oxlintrc.json` | Yes (`a6c735b`) | N/A | Oxlint linter configuration for React/TypeScript. |

---

## 4. Unused, Empty, Duplicate, and Legacy Files Identified

1. **Empty directories:** `configs/`, `docs/`, and `app/` (`app/api`, `app/core`, `app/database`, `app/schemas`, `app/services` contain zero files; `app/__init__.py` in `a6c735b` is 0 bytes). Leftover scaffolding from before `backend/app/` became the canonical backend package.
2. **Duplicate `.gitignore` rules:** Lines 79–122 of `a6c735b:.gitignore` repeat `.env`, `*.db`, `__pycache__`, `node_modules/`, `frontend/dist/`, `data/raw/`, `data/interim/`, `artifacts/crowd_vision/csrnet_checkpoint.pth`, and `*.log` twice at the bottom of the file. Harmless functionally, but messy.
3. **Archived `legacy/` folder:** Preserves the original July 2026 Flask prototype (`app_flask.py`), synthetic CSV (`139.7 KB`), synthetic training/test scripts, and `comfort_model_improved.pkl` (`7.65 MB`, gitignored). None of these are imported by `src/`, `backend/`, or `frontend/`.
4. **Duplicate metrics JSON:** `artifacts/footfall/footfall_evaluation_metrics.json` and `reports/footfall/multi_horizon_metrics.json` hold identical JSON content written by `src/models/footfall/train.py`.
5. **Runtime verification scripts inside `backend/`:** `backend/verify_runtime.py` and `backend/tests/verify_phaseA_local_runtime.py` are standalone CLI verification scripts rather than `test_*.py` pytest suites.
