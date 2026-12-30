# CrowdSense AI — Evaluation & Verification Summary

---

## 1. Engine 1: Footfall Forecasting Benchmark (`Jul–Dec 2025` Held-Out Test Set)

Evaluated chronologically on unseen July–December 2025 Smart Dublin hourly observations (`artifacts/footfall/footfall_evaluation_metrics.json`, `reports/footfall/multi_horizon_metrics.json`).

| Horizon | Champion Model | Test MAE | Test RMSE | Test $R^2$ | Test WAPE | Persistence MAE | Validation Quantiles (`q10` / `q90`) |
|---|---|---|---|---|---|---|---|
| **1h** | XGBoost | **138.28** | 327.83 | **0.8598** | **24.33%** | 150.53 | `-248.38` / `+232.21` |
| **3h** | XGBoost | **167.32** | 369.17 | **0.8223** | 29.43% | 308.65 | `-323.80` / `+278.84` |
| **6h** | XGBoost | **180.72** | 412.20 | **0.7786** | 31.77% | 511.87 | `-344.64` / `+297.74` |
| **12h** | XGBoost | **192.02** | 450.13 | **0.7358** | 33.77% | 708.62 | `-358.33` / `+280.13` |
| **24h** | XGBoost | **172.39** | 440.01 | **0.7468** | 30.39% | 185.52 | `-307.21` / `+242.00` |

### Key Analytical Notes
- **Why WAPE alongside MAPE?** Nocturnal `0`-count street hours cause `1h` MAPE to spike to `353.79%`, whereas **WAPE (`24.33%`)** divides total absolute error by total footfall volume cleanly.
- **Why 24h improves over 12h:** At `+24h`, daily diurnal rhythm (`lag_24h`, `lag_168h`) repeats at the same time of day; `+12h` crosses opposite day/night regimes.
- **Runtime Caveat:** Offline benchmark runs trained & evaluated all 5 horizons, whereas runtime `train.py` / `predict.py` currently serialize and serve only the `1h` model (`footfall_model.joblib`).

### Visual Evaluation Plots
![Dublin Pedestrian Forecast vs Actual](../reports/footfall/forecast_actual_vs_pred.png)
![Average Hourly Footfall Profile](../reports/footfall/hourly_footfall_profile.png)
![Monthly Footfall Seasonality](../reports/footfall/monthly_seasonality.png)

---

## 2. Engine 2: CSRNet Crowd Vision (`PROTOTYPE` Calibration Only)

From `artifacts/crowd_vision/crowd_vision_metadata.json`:
- **Dataset:** `UCF-QNRF Calibration Suite` (`4` synthetic Train images, `2` Test images)
- **Setup:** `12` epochs on CPU, `256x256`, `batch_size=2`, `lr=1e-5` (`100.57s`)
- **Test Metrics (2 calibration samples):** `MAE = 55.9`, `RMSE = 55.9`, `MAPE = 85.99%`
- **Live Sanity Check:** Loaded `csrnet_checkpoint.pth` (`186.16 MB`) on CPU and predicted `8` on `sample_qnrf/Test/img_0001.jpg` (ground truth `64`) with a valid Base64 heatmap PNG. **Not benchmark-ready** until GPU training on full UCF-QNRF (`1,535` images).

---

## 3. Automated Test & Verification Summary

- **Core ML, Data & Personalization (`python -m pytest tests/ -v`, Dec 5 post-recovery):** **`24 passed, 0 failed`** (`66.89s`).
- **Pre-Recovery Full Baseline (`Dec 4`, identical committed codebase `a6c735b`):**
  - `pytest` (unsandboxed, SQLite + mocked ML predictors): `105/105` passed (`24` core + `81` backend API/auth/DB).
  - `ruff check src/ backend/ tests/`: `0` errors.
  - Frontend (`vitest run`, `oxlint`, `tsc --noEmit`): `11/11` component/client tests passed, `0` errors (`5` lint warnings), `0` TS errors (`tsconfig.app.json`).
- **Blocked / Missing:** Live PostgreSQL 16 verification (`verify_postgresql_live.py`) is **BLOCKED** locally (no Docker / Postgres on port `5432`), and **0 Playwright live browser E2E tests** exist today (`6` live UI↔API DTO mismatches documented in [FINAL_REMAINING_TASKS.md](../reports/FINAL_REMAINING_TASKS.md)).
