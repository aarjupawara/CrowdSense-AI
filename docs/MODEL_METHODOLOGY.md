# CrowdSense AI — Model Methodology

CrowdSense AI combines three specialized engines across tabular forecasting, computer vision, and deterministic comfort reasoning.

---

## 1. Engine 1: Pedestrian Footfall Forecasting (`src/features/footfall_features.py`, `src/models/footfall/`)

### Feature Engineering (`17` Causal Features in `FEATURE_COLUMNS`)
1. **Calendar (`4`):** `hour` (`0–23`), `day_of_week` (`0–6`), `month` (`1–12`), `is_weekend` (`1` for Sat/Sun).
2. **Cyclical Trigonometric Encodings (`6`):** `hour_sin`, `hour_cos`, `day_sin`, `day_cos`, `month_sin`, `month_cos` so midnight wraps smoothly (`23:00` near `00:00`).
3. **Past Lags (`4`):** Grouped by `location_name` and sorted by `timestamp` -> `lag_1h`, `lag_2h`, `lag_24h` (yesterday same hour), `lag_168h` (last week same weekday & hour).
4. **Shifted Rolling Statistics (`3`):** Computed strictly on `shifted = grouped.shift(1)` -> `rolling_mean_6h` (`min_periods=3`), `rolling_mean_24h` (`min_periods=12`), `rolling_std_24h` (`min_periods=12`). Applying `.shift(1)` **before** `.rolling()` guarantees hour `t` never leaks into its own rolling statistics.

### Chronological Validation & Models
- **Splits (`create_chronological_splits`):**
  - Train: `2023-01-01` – `2024-12-31` (`454,703` samples at `1h`)
  - Validation: `2025-01-01` – `2025-06-30` (`99,214` samples)
  - Held-Out Test: `2025-07-01` – `2025-12-31` (`85,989` samples)
- **Models Benchmarked per Horizon (`target_h1`, `h3`, `h6`, `h12`, `h24`):**
  - Baselines (`baselines.py`): Persistence ($\hat{y}_{t+h} = y_t$), Daily Seasonal Naive, Weekly Seasonal Naive.
  - `HistGradientBoostingRegressor(max_iter=150, max_depth=8, learning_rate=0.08, random_state=42)`
  - **`XGBRegressor(n_estimators=150, max_depth=6, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1)`** (selected champion on Validation MAE across all 5 horizons).
- **Uncertainty Bounds:** Empirical asymmetric 80% coverage interval computed from validation residuals: `[max(0, pred + q10), max(0, pred + q90)]` (`q10 = -248.38`, `q90 = +232.21` at `1h`).
- **Known Serving Gap:** `train.py` currently serializes `footfall_model.joblib` only for `target_h1`, and `FootfallPredictor` reuses that `1h` artifact across `3h–24h` calls. Also `location_name` and weather/holidays are not input features yet.

---

## 2. Engine 2: CSRNet Crowd Vision (`src/models/crowd_vision/`, `PROTOTYPE`)

- **Architecture (`CSRNet` in `csrnet.py`):** Based on Li et al. (*CVPR 2018*):
  - **Frontend:** VGG-16 convolutional layers up to `conv4_3` (`features[:23]`), reducing spatial resolution by $8\times$ (`512x512 -> 64x64`).
  - **Backend:** 6 dilated $3\times 3$ conv layers (`padding=2, dilation=2`) with channels `512->512->512->512->256->128->64` + ReLU, expanding receptive fields without extra max-pooling.
  - **Output:** $1\times 1$ conv projecting to a 1-channel density map; people count = $\max(0, \text{round}(\sum D))$.
- **Ground-Truth Density Maps (`density_map.py`):**
  - `generate_fixed_gaussian_density_map(sigma=15.0)`
  - `generate_knn_adaptive_density_map(k=3, beta=0.3, min_sigma=4.0, max_sigma=25.0)` via `scipy.spatial.KDTree`
  - Normalized after smoothing so total density equals exact dot count (**count conservation**).
- **Prototype Status Disclosure:** Local `artifacts/crowd_vision/csrnet_checkpoint.pth` (`186.16 MB`) was trained on **CPU for 12 epochs using 4 synthetic calibration images** (`256x256`). It demonstrates the full image validation, PyTorch forward pass, and Matplotlib `jet` Base64 heatmap pipeline end-to-end, **not** UCF-QNRF benchmark accuracy.

---

## 3. Engine 3: Personalized Comfort & Recommendations (`src/personalization/`)

- **Rule-Based Deterministic Logic (`PersonalizedComfortEngine`):** Not a neural or statistical black box — ensures 100% explainable, auditable decisions.
- **Inputs:** `PersonalComfortProfile` (6 tolerance dimensions + `activity_tolerances`) plus `footfall_forecast`, `image_estimate`, or `recent_observation`.
- **Missing-Evidence Guard:** Returns `insufficient_data` (score `0`) whenever no crowd observation exists rather than fabricating numbers.
- **Scoring Thresholds:**
  - Footfall buckets: `low (<500)`, `moderate (<1500)`, `high (<3500)`, `very_high (>=3500)`.
  - Visual buckets: `sparse (<20)`, `moderate (<60)`, `dense (<140)`, `congested (>=140)`.
  - Scores range `25–95` by tolerance match (`-20`, floored at `20`, when `NEEDS_LARGE_BUFFER` faces high/dense crowds) and explicitly flag unmeasured dimensions (`realtime_acoustic_decibels`, `physical_queue_length`).
- **Quieter-Time Search (`QuieterTimeRecommender`):** Queries `FootfallPredictor` across candidate hours (`[1, 2, 3, 4, 6, 8, 12]`), scores each with `PersonalizedComfortEngine`, and ranks by `(-match_score, forecasted_count)`.
