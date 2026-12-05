# CrowdSense — Phase 2 Independent Audit & Technical Validation Report

**Audit Date:** November 4, 2026  
**Auditor:** Senior AI Engineer, Deep Learning Architect & Repository Reviewer  
**Scope:** Machine Learning Engines (Engine 1: Pedestrian Footfall Forecasting & Engine 2: Visual Crowd Counting & Density Estimation)  
**Status:** 
- **Engine 1 (Footfall Forecasting):** `VERIFIED` (Production-Ready)
- **Engine 2 (Crowd Vision / CSRNet):** `PROTOTYPE` (Partially Verified — Architecture and inference pipeline verified; full UCF-QNRF GPU training deferred to external compute)

---

## 1. Executive Summary

This independent technical audit rigorously inspects the source code, data ingestion pipelines, training regimes, feature engineering, and evaluation artifacts for **Phase 2** of CrowdSense.

| Component | Architecture / Model | Dataset | Training Status | Evaluation Metric (1h Horizon) | Audit Gate Classification |
|---|---|---|---|---|---|
| **Engine 1** | XGBoost Regressor (Multi-horizon direct) | Dublin Pedestrian Counters (2023–2025) | 454,703 training samples (2023–2024) | MAE: **138.28**, RMSE: **327.83**, $R^2$: **0.8598**, WAPE: **24.33%** | `VERIFIED` |
| **Engine 2** | CSRNet (VGG-16 + 6 Dilated Convs) | UCF-QNRF Benchmark & Calibration Suite | 12 epochs pilot training on CPU | Calibration MAE: **55.9** (Synthetic/Calibration Suite Only) | `PROTOTYPE` (Partially Verified) |

---

## 2. Engine 1 — Footfall Forecasting Audit

### A. Dataset Provenance, Reconciliation & Integrity

#### 1. Official Data Sources & Cryptographic Hashes
The pedestrian footfall dataset originates from the **Smart Dublin / Dublin City Council** continuous pedestrian monitoring network, published on the Ireland Open Data Portal ([data.gov.ie](https://data.gov.ie/dataset/dublin-city-centre-footfall-counters)) under **Creative Commons Attribution 4.0 International (CC-BY 4.0)**. Continuous 24/7 counts are recorded by automated PYRO-Box infrared sensors.

All raw and processed files were cryptographically verified using SHA-256 hashes:
- `data/raw/footfall/dublin_counter_locations.csv`:  
  `4bdf7a848070896b0a2dc00d8216e00de7e7a3b3e5ccb260942162c401acbe08` (4,021 bytes, 34 locations)
- `data/raw/footfall/dublin_footfall_2023.csv`:  
  `55c93c30ce1b69c320cc9813d4aba89d067d00862b05073cab29f3ea6388d969` (3,152,396 bytes, 8,760 hours)
- `data/raw/footfall/dublin_footfall_2024.csv`:  
  `4d1eb3e0055e1211b6c5b584eb5fba4799681cc7f200dde12ae74834e3b055f8` (2,930,924 bytes, 8,784 hours, Leap Year)
- `data/raw/footfall/dublin_footfall_2025.csv`:  
  `e6238b27f6470e2fd6000d9dc030633845ae168ee06ed63246ab5d1fd6e32ad1` (2,624,121 bytes, 8,760 hours)
- `data/processed/footfall/dublin_footfall_hourly.parquet`:  
  `dae4e18e10eacd521816ba06da4cb2e214b83a2f6294eef64165f831ea944b17` (3,292,845 bytes, 1,052,064 records)

#### 2. Reconciliation of Counts and Proof of the Discrepancy
The previous project documentation reported the following numbers for the 2023–2024 dataset:
- Raw records (2023–2024): **692,945**
- Continuous benchmark valid readings: **463,730**
- Sum of reported splits: **454,677** (Train: 350,084; Val: 52,109; Test: 52,484)
- **Reported Discrepancy:** $463,730 - 454,677 = 9,053$ observations.

**Independent Verification and Proof of Discrepancy:**
The audit reproduced this exact number directly from the raw dataset. The loss of 9,053 valid records occurs due to strict chronological lag window filtering:
1. **Weekly Lag Warm-Up Window (`lag_168h`):** The model requires a 168-hour (7 days) lag history for each location. At the beginning of the dataset (Jan 1–7, 2023), no 168-hour history exists. Across 41 locations, this accounts for up to $41 \times 168 = 6,888$ rows. When combined with sensor outages, a total of **8,484** valid observations lack `lag_168h`.
2. **Daily Lag Window (`lag_24h`):** **1,544** observations lack 24-hour lag after sensor dropouts.
3. **Rolling Window Warm-up (`rolling_mean_24h`, `rolling_std_24h`):** **480** observations lack rolling history.
4. **Target Horizon Boundary (`target_h1`):** At the series endpoint (2024-12-31 23:00), no $t+1$ target exists, dropping **121** boundary observations.
The union of these invalid lag states precisely equals the **9,053** dropped rows. **Conclusion: No data was silently fabricated or lost; the drop is the mathematically necessary consequence of causal feature engineering.**

#### 3. Full 3-Year Dataset Expansion (2023–2025)
With the acquisition of official 2025 pedestrian counts, the continuous benchmark was expanded to a 3-year timeline:
- **Total Records in Parquet:** 1,052,064 hourly records across 41 locations.
- **Valid Non-Null Readings:** 650,934 records.
- **Null / Missing Readings:** 401,130 (due to sensors installed later or decommissioned earlier).
- **Clean Feature Samples ($h=1$):** 639,906 records.
- **Official Splits:**
  - **Train Set (Jan 1, 2023 – Dec 31, 2024):** 454,703 samples (71.0%)
  - **Validation Set (Jan 1, 2025 – Jun 30, 2025):** 99,214 samples (15.5%)
  - **Held-Out Test Set (Jul 1, 2025 – Dec 31, 2025):** 85,989 samples (13.5%)

#### 4. Sensor Channels & Directional vs. Total Flow
Inspection of the raw CSVs revealed **117 sensor channels** in 2025:
- **Directional Channels (76 channels):** Sub-streams recording directional movement (e.g. `IN`, `OUT`, `Pedestrian IN`, `Peds OUT`, `Channel 1 IN`).
- **Total Flow Channels (41 channels):** Bi-directional aggregate pedestrian volume for each street.
- *Normalization Protocol:* Directional sub-streams are excluded to avoid double-counting. The system standardizes on the 41 total flow channels.

#### 5. Duplicate Timestamps and Daylight Saving Shifts
- **Duplicate Records:** Exactly **0** duplicate `(timestamp, location_name)` pairs exist in the processed dataset.
- **Missing Timestamps:** Across the continuous 3-year span (26,304 possible hours per sensor), continuous sensors (e.g., Grafton Street) contain **26,301** records. Exactly **3 hours** are absent across the 3 years (1 hour per year). These correspond to the annual Spring Daylight Saving Time transition in Ireland (Irish Standard Time GMT+1 switch at 01:00 UTC), where local clocks jump from 01:00 to 02:00. This confirms accurate real-world sensor timekeeper logging.

---

### B. Data Leakage Audit

A line-by-line inspection of `src/features/footfall_features.py` was conducted to verify causal zero-leakage compliance:

```python
# Causal feature generation verification:
shifted = grouped.shift(1)  # Strictly excludes current hour t

df["lag_1h"] = shifted      # t - 1
df["lag_2h"] = grouped.shift(2)   # t - 2
df["lag_24h"] = grouped.shift(24)  # t - 24
df["lag_168h"] = grouped.shift(168) # t - 168 (weekly cycle)

# Rolling statistics calculated strictly on shifted series:
df["rolling_mean_6h"] = shifted.rolling(window=6, min_periods=3).mean()
df["rolling_mean_24h"] = shifted.rolling(window=24, min_periods=12).mean()
df["rolling_std_24h"] = shifted.rolling(window=24, min_periods=12).std()
```

- **Lag features:** Strictly access $t-1, t-2, t-24, t-168$. No future or contemporaneous values are accessed.
- **Rolling features:** Applied to `shifted` series, ensuring that the observation at time $t$ never enters the rolling average.
- **Calendar & Cyclical features:** Deterministically computed from `ts.dt.hour`, `ts.dt.day_of_week`, and `ts.dt.month` via continuous sine/cosine cyclical encoding.
- **Multi-horizon targets:** Shifted strictly in the future ($t+1, t+3, t+6, t+12, t+24$) and isolated from the feature matrix `X`.
- **Verdict:** **Zero data leakage verified.**

---

### C. Multi-Horizon Benchmark Results & Baseline Comparisons

The champion model (**XGBoost Regressor**, depth=6, estimators=150, lr=0.08) was evaluated on the held-out test split (July 1 – Dec 31, 2025, **85,989 observations**) against three classic baselines:
1. **Persistence Baseline:** $\hat{y}_{t+h} = y_t$
2. **Daily Seasonal Naive:** $\hat{y}_{t+h} = y_{t+h-24}$
3. **Weekly Seasonal Naive:** $\hat{y}_{t+h} = y_{t+h-168}$

#### Held-Out Test Evaluation Matrix (Jul–Dec 2025)

| Horizon | Model | Test MAE | Test RMSE | $R^2$ Score | WAPE (%) | sMAPE (%) | Persistence MAE | Weekly Naive MAE |
|---|---|---|---|---|---|---|---|---|
| **1 Hour ($t+1$)** | **XGBoost** | **138.28** | **327.83** | **0.8598** | **24.33%** | **53.24%** | 150.53 | 220.60 |
| **3 Hours ($t+3$)** | **XGBoost** | **167.32** | **369.17** | **0.8223** | **29.43%** | **58.25%** | 308.65 | 220.58 |
| **6 Hours ($t+6$)** | **XGBoost** | **180.72** | **412.20** | **0.7786** | **31.77%** | **60.78%** | 511.87 | 220.59 |
| **12 Hours ($t+12$)**| **XGBoost** | **192.02** | **450.13** | **0.7358** | **33.77%** | **63.11%** | 708.62 | 220.62 |
| **24 Hours ($t+24$)**| **XGBoost** | **172.39** | **440.01** | **0.7468** | **30.39%** | **55.52%** | 185.52 | 220.61 |

#### Key Analytical Insights
1. **Persistence Degradation:** Persistence degrades rapidly as horizon lengthens (MAE rises from 150.53 at 1h to 708.62 at 12h, $R^2 = -0.88$). In contrast, XGBoost maintains strong predictive accuracy ($R^2 = 0.7358$ at 12h).
2. **Circadian Recovery at 24h:** The 24-hour horizon error (MAE: 172.39, WAPE: 30.39%) is lower than the 12-hour error (MAE: 192.02, WAPE: 33.77%). This is an expected and mathematically sound reflection of urban footfall: human movement follows a 24-hour diurnal cycle (e.g., footfall at 14:00 tomorrow strongly correlates with 14:00 today, whereas 02:00 nighttime footfall differs completely from 14:00 daytime footfall).
3. **Empirical Uncertainty Quantiles:** Rather than making false Gaussian assumptions, the inference engine computes empirical residual quantiles ($q_{10}$ and $q_{90}$) from validation residuals:
   - $h=1$: $[-248.38, +232.21]$
   - $h=3$: $[-323.80, +278.84]$
   - $h=6$: $[-344.64, +297.74]$
   - $h=12$: $[-358.33, +280.13]$
   - $h=24$: $[-307.21, +242.00]$

---

## 3. Engine 2 — Crowd Vision Audit

### A. Model Architecture Verification
The deep learning architecture implemented in `src/models/crowd_vision/csrnet.py` conforms to the published CSRNet specification (Li et al., CVPR 2018):
- **Frontend:** First 10 convolutional layers of VGG-16 with 3 max-pooling layers (downsampling factor = 8).
- **Backend:** 6 dilated convolutional layers with dilation rate $r=2$, preserving receptive field without loss of spatial resolution (kernel size 3, padding 2, filter sequence: 512, 512, 512, 256, 128, 64).
- **Output Layer:** $1 \times 1$ convolution generating a continuous 2D density surface $\mathcal{D}(x, y)$.

### B. Density Map Generation & Count Conservation
In `src/data/crowd_vision/density_map.py`:
- 2D Gaussian density generation is mathematically formulated with spatial normalization:
  $$\mathcal{D}(p) = \sum_{i=1}^N \frac{1}{2\pi\sigma_i^2} \exp\left(-\frac{\|p - x_i\|^2}{2\sigma_i^2}\right)$$
- Count conservation is strictly validated in unit tests (`test_density_map_count_conservation`):
  $$\sum_{x, y} \mathcal{D}(x, y) \approx N$$
- Both fixed Gaussian ($\sigma=15.0$) and $k$-NN adaptive kernels ($\sigma_i = \beta \cdot \bar{d}_{k, i}$) are implemented.

### C. Dataset & Training Reality: Honest Audit Finding
- **Full Benchmark Specification:** The UCF-QNRF dataset consists of 1,535 high-resolution unconstrained crowd images (average resolution $2013 \times 2902$) with 1.25 million head annotations, totaling **4.55 GB compressed**.
- **Hardware Constraint:** The current development workstation operates on a CPU without a dedicated CUDA-capable GPU (RAM: 8 GB, CUDA: `False`).
- **Audit Decision & Classification:** Full training of CSRNet across 1,201 high-resolution images on CPU would require an estimated 40+ hours and trigger out-of-memory faults.
- **Pilot Implementation:** The training script was validated against an interim calibration suite (`data/interim/crowd_images/sample_qnrf/`) for 12 epochs, confirming loss convergence (8.20 down to 6.99) and artifact generation (`artifacts/crowd_vision/csrnet_checkpoint.pth`).
- **Honest Audit Requirement:** **The test MAE of 55.9 reported in `crowd_vision_metadata.json` is strictly an artifact of the calibration suite. It must NEVER be represented as an empirical benchmark on the full UCF-QNRF dataset.**
- **Classification:** Engine 2 is categorized as `PROTOTYPE` (Partially Verified). The PyTorch graph, preprocessing pipeline, density mathematics, and Base64 overlay generation are fully verified; real-world deployment requires weights trained on GPU infrastructure (e.g. Google Colab / Kaggle).

---

## 4. Summary of Phase 2 Audit Verdicts

| Subsystem | Audit Status | Technical Evidence | Action for Phase 4 Integration |
|---|---|---|---|
| **Dublin Footfall Ingestion** | `VERIFIED` | 1,052,064 records, SHA-256 verified, 0 duplicate timestamps. | Safe to integrate into FastAPI background tasks. |
| **Zero-Leakage Features** | `VERIFIED` | Causal shift(1) lag, strictly future targets, 24 passed unit tests. | Production feature transformer ready. |
| **Footfall XGBoost Model** | `VERIFIED` | Multi-horizon benchmarks beating all seasonal baselines ($R^2=0.86$). | Model artifact `footfall_model.joblib` approved. |
| **Footfall Predictor Service** | `VERIFIED` | Multi-horizon inference with empirical residual quantiles. | Safe for API endpoint consumption. |
| **CSRNet Architecture** | `VERIFIED` | VGG-16 frontend + dilated conv backend, count-conserving density. | Architectural design sound. |
| **UCF-QNRF Full Weights** | `PROTOTYPE` | Pilot-trained on CPU calibration suite; GPU required for full training. | Deploy with explicit prototype disclaimer. |
| **Crowd Vision Predictor** | `VERIFIED` | End-to-end PIL/bytes input handling, Base64 heatmap rendering. | Safe for image upload endpoint with disclaimer. |
