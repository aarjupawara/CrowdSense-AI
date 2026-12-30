# CrowdSense AI — Technical Decisions & Engineering Trade-Offs

Each section explicitly separates **Documented Decisions** (verified directly in repository files and reports) from **Inferred Engineering Rationale**.

---

## 1. Tabular Forecasting: XGBoost vs. HistGradientBoosting, Random Forest & LSTM
- **Documented Decision:** `src/models/footfall/train.py` benchmarks Persistence, Daily/Weekly Seasonal Naive, `HistGradientBoostingRegressor`, and `XGBRegressor` chronologically, selecting `XGBRegressor` by lowest Validation MAE across all 5 horizons (`1h..24h`).
- **Inferred Rationale & Trade-Offs:**
  - *Why not LSTM / Transformer?* For 17 engineered calendar + lag features on tabular hourly data, gradient-boosted trees train in under a minute on CPU without GPU sequence tuning while beating Persistence (`138.28` vs `150.53` MAE at `1h`).
  - *Trade-off:* Trees cannot extrapolate linearly above unseen extreme crowd peaks and currently reuse the `1h` joblib artifact at runtime (`predict.py`) until `h3–h24` artifacts are serialized individually.

---

## 2. Storage Format: Apache Parquet vs. Raw CSV
- **Documented Decision:** `src/data/footfall/ingest_dublin.py` outputs `data/processed/footfall/dublin_footfall_hourly.parquet` (`3.29 MB`) alongside `dublin_footfall_sample.csv`.
- **Inferred Rationale & Trade-Offs:** Columnar compression reduces `~8.7 MB` raw yearly CSV text to `3.29 MB` while preserving `datetime64` timestamps and numeric dtypes for fast `pd.read_parquet` loads. Trade-off: binary format requires Python/PyArrow to inspect rather than plain text editors, hence keeping Git LFS tracking + `sample.csv`.

---

## 3. Leakage Prevention: Strict Chronological Split + `shift(1)` Rolling
- **Documented Decision:** `src/features/footfall_features.py` forces `shifted = grouped.shift(1)` before `.rolling()`, and `create_chronological_splits` splits strictly by calendar bounds (`2023–2024` / `H1 2025` / `H2 2025`), verified by `tests/test_ml_engines.py`.
- **Inferred Rationale & Trade-Offs:** Prevents future peaks or same-hour counts from leaking into training features (which random K-Fold splits would cause on continuous time series).

---

## 4. Crowd Counting: CSRNet Density Regression vs. Object Detection (YOLO)
- **Documented Decision:** `src/models/crowd_vision/csrnet.py` implements VGG-16 `features[:23]` + 6 dilated convs (`dilation=2`) + `1x1` conv head paired with Gaussian/KNN density maps (`density_map.py`).
- **Inferred Rationale & Trade-Offs:** In dense street crowds, tiny occluded heads fail bounding-box NMS detectors; dilated convolutions preserve $1/8$ spatial map resolution while growing receptive fields. **Known Limitation:** Local weights (`186.16 MB`) are a CPU prototype trained on 4 synthetic calibration images (`MAE 55.9`), pending GPU training on full UCF-QNRF (`4.55 GB`).

---

## 5. Personalization: Deterministic Rule Engine vs. Black-Box ML / Paid LLM
- **Documented Decision:** `src/personalization/comfort_engine.py` uses deterministic `if/elif` tolerance thresholds (`25–95`, `insufficient_data` guard) and `conversation_manager.py` ships `MockLLMProvider` keyword parsing offline.
- **Inferred Rationale & Trade-Offs:** Guarantees 100% explainable reasons, unavailable-factor disclosures, reproducible tests, and zero paid LLM API dependencies. Trade-off: misses nuanced free-form phrasing outside keyword rules until an optional LLM extractor is plugged in.

---

## 6. Backend & Auth: FastAPI + Argon2id + Rotating JWT + Dual DB (`SQLite` Dev / `PostgreSQL` Prod)
- **Documented Decision:** Migrated from `legacy/app/app_flask.py` to layered FastAPI (`backend/app/`) with Pydantic v2 validation, Argon2id (`memory_cost=65536`), HS256 JWTs (`15m`), SHA-256 `refresh_tokens` rotation + replay revocation, SQLAlchemy 2.0 ORM, Alembic `001_initial_schema.py`, explicit SQLite dev fallback, and `ValueError` blocking SQLite in `APP_ENV=production` (`config.py`).
- **Inferred Rationale & Trade-Offs:** Gives typed OpenAPI contracts, GPU-resistant password storage, session theft protection, and zero-setup Windows execution without Docker — though live PostgreSQL 16 verification remains blocked until Docker/Postgres is available, and 3 routers still need DB dependency injection (`memory.py` -> `Postgres*Repository`).

---

## 7. Frontend & Backup Architecture: React 19 + Git LFS
- **Documented Decision:** `frontend/` uses React 19, TypeScript 7, Vite 8, Tailwind CSS, TanStack Query, Axios (`401` single-flight `failedQueue[]` in `client.ts`), Recharts, and `MockModeContext`. Repository backup uses Normal Git (`src`, `backend`, `frontend`, raw CC-BY CSVs) + **Git LFS** (`.pth`, `.pkl`, `.joblib`, `.parquet`, `~197.65 MB` total).
- **Inferred Rationale & Trade-Offs:** Keeps Git clones lightweight on normal source while safely backing up the `186.16 MB` CSRNet checkpoint inside GitHub Free's `1 GB` LFS quota. Known issue: 6 live UI↔backend DTO mismatches remain documented from building against `mockData.ts`.
