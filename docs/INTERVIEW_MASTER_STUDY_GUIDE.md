# CrowdSense AI — Complete Project Understanding & Interview Master Study Guide

> **How to use this guide:** Read this from top to bottom once to understand the big picture, then use **Part 12 (Mermaid Flows)**, **Part 14 (125 Interview Q&As)**, **Part 15 (42 Scenarios)**, and **Part 16 (23 Comparisons)** for daily revision before technical interviews.
>
> **Reality Check Banner (Honest Engineering Baseline):**
> - **Workspace state:** All `149` missing tracked files were safely restored from Git commit `a6c735b` (`main`) while preserving updated `README.md`, `crowdsense_dev.db`, `frontend/.env`, and `csrnet_checkpoint.pth`.
> - **Audited overall completion:** **`~64%`** across 14 modules — strong individual ML/API/DB/UI components, with known integration and prototype gaps that are explicitly marked **[IMPLEMENTED]**, **[PROTOTYPE]**, **[PARTIAL]**, or **[KNOWN BUG / GAP]** throughout this guide so you never overclaim in an interview.

---

## Teaching Framework Used Across Every Module

For every core technology, concept, and module in Parts 4–11, this guide covers the **13 interview checkpoints**:
1. **What is it?** | 2. **Why is it needed?** | 3. **Why chosen for CrowdSense AI?** | 4. **Where used in our project?** | 5. **How it works internally** | 6. **Step-by-step workflow** | 7. **Actual files, classes & functions** | 8. **Important parameters & variables** | 9. **Alternatives** | 10. **Why our approach is suitable** | 11. **Advantages & limitations** | 12. **Interviewer questions** | 13. **Natural student-level answer**

---

## PART 3 — Complete Project Introduction

### 1. Project Identity & Purpose (Simple English)
1. **What is CrowdSense AI?** An AI-powered **Personal Crowd Comfort Assistant** (*"Know before you go. Go where you feel comfortable."*). It combines historical pedestrian footfall forecasting, prototype image-based crowd density counting, and a personalized comfort decision engine inside a FastAPI + React web application.
2. **What real-world problem does it solve?** Standard maps and crowd widgets only say *"Busy"* or *"500 people."* They ignore that **500 people feels fine to a festival-goer and overwhelming to someone sensitive to dense crowds or queues**. CrowdSense translates raw crowd estimates into **personalized comfort advice** and **quieter-time alternatives**.
3. **Why is crowd prediction useful?** Knowing expected pedestrian pressure 1–24 hours ahead lets people plan calmer commutes, quiet café visits, or off-peak shopping trips **before** leaving home.
4. **Who are the intended users?** Daily commuters, tourists planning visits, neurodivergent or crowd-sensitive visitors seeking low-stress windows, and students/researchers exploring multimodal urban crowd intelligence.
5. **What is the main objective?** Predict expected crowd conditions cleanly without data leakage, match them against an explicit user preference profile, recommend quieter windows, and expose everything explainably without fabricating missing data.
6. **What makes it different from a simple crowd counter?** A plain counter outputs one raw number (`64 people` or `1,200 pedestrians/hr`). CrowdSense combines **(a) time-series street footfall forecasts**, **(b) image-based visual density estimates**, and **(c) an individual's 6-dimension sensory comfort profile** to answer *"Will **I** feel comfortable there?"*
7. **Major Modules:**
   - **Module 1 — Dublin Footfall Forecasting Engine (`src/models/footfall/`):** Historical hourly forecasting on Smart Dublin data using XGBoost.
   - **Module 2 — Computer Vision Crowd Counting (`src/models/crowd_vision/`):** Prototype CSRNet model estimating visible crowd count + Base64 heatmap PNGs.
   - **Module 3 — Personalization & Comfort Engine (`src/personalization/`):** Conversational onboarding, preference profiles, deterministic comfort scoring, and quieter-time ranking.
   - **Module 4 — FastAPI Backend & Auth (`backend/app/`):** 37 HTTP routes, Pydantic validation, Argon2id + JWT rotation.
   - **Module 5 — Database Layer (`backend/app/models/`, `backend/alembic/`):** 8 SQLAlchemy 2.0 tables supporting SQLite (dev) and PostgreSQL 16 (prod target).
   - **Module 6 — React + TypeScript Frontend (`frontend/src/`):** 12-page SPA with TanStack Query, Axios auth refresh queue, Recharts, and Mock Mode toggle.

### 2. End-to-End User Experience & Request Workflow
8. **How modules work together:** FastAPI acts as the central hub (`backend/app/main.py`). On startup, `ModelRegistry` lazily loads the saved XGBoost artifact and CSRNet checkpoint; API routers validate requests with Pydantic, authenticate via JWT, query SQLAlchemy repositories or `src/` ML engines, and return structured JSON to React (`frontend/src/services/`).
9. **When a user opens the app:** React renders `LandingPage.tsx` (public), checks `localStorage` tokens via `AuthContext.tsx` (`authApi.getMe()`), and protects private routes (`/dashboard`, `/explore`, `/comfort`, `/crowd-vision`, `/profile`, `/history`) with `ProtectedRoute`.
10. **When a user searches for a destination:** `DestinationExplorerPage` calls `GET /api/v1/destinations` (returns Smart Dublin corridors + current coordinates/notes). Clicking one loads `DestinationDetailPage` and queries `POST /api/v1/forecast/predict` and `POST /api/v1/recommendations/quieter-times`. *(Known bug: live UI contract mismatches affect `Explore`/`Detail` when Mock Mode is off — detailed in Part 10.)*
11. **How crowd conditions are estimated:** `FootfallPredictor.predict_next_hours()` extracts recent lag/rolling features from historical counts and calls `XGBRegressor` to predict `pedestrians_per_hour` + empirical `q10`/`q90` uncertainty intervals. Note: **the underlying dataset is historical (2023–2025), NOT a live real-time city sensor stream.**
12. **How personalization influences recommendations:** Two users checking the exact same forecast (`e.g., 1,200 pedestrians/hr`) receive completely different results: someone with `CrowdTolerance.PEACEFUL_ONLY` sees `moderately_crowded` (score `55`), whereas someone with `CrowdTolerance.HIGH_TOLERANCE` sees `likely_comfortable` (score `95`).
13. **When a user submits a crowd image:** `POST /api/v1/vision/estimate` passes bytes to `CrowdVisionService.estimate_from_bytes()`, validates size (`<=10 MB`), extension, MIME type, PIL integrity (`>=32x32`), resizes to `512x512`, runs `CSRNet` on CPU (`torch.no_grad()`), sums the density map, and returns `estimated_people_count` + a Matplotlib `jet` heatmap Base64 PNG.
14. **Complete request-to-response cycle:** `React UI -> Axios interceptor (adds Bearer JWT) -> CORS & RequestIDMiddleware -> FastAPI Router -> Depends(auth/db/service) -> Service Layer -> Repository / ML Predictor -> Pydantic Response Schema -> JSON -> React Query / UI`.

### 3. Ready-to-Speak Project Pitches

> **30-Second Introduction (Elevator Pitch):**  
> *"CrowdSense AI is a full-stack Personal Crowd Comfort Assistant I built using Python, FastAPI, XGBoost, PyTorch CSRNet, SQLAlchemy, and React TypeScript. Instead of just saying a street is busy, it predicts hourly pedestrian volume on 1.05 million Smart Dublin sensor records, supports prototype crowd-image density counting, and matches those signals against an individual user's crowd, noise, and queue tolerances to explain whether a place suits them and when quieter visiting hours occur."*

> **1-Minute Introduction:**  
> *"Traditional crowd tools treat every user identically—one raw count doesn't tell you if *you* will feel comfortable there. In CrowdSense AI, I combined three core modules. First, a time-series forecasting pipeline trained chronologically on 3 years of Smart Dublin pedestrian counters (2023–2025, ~1.05M rows) using XGBoost with strict zero-leakage lag features, achieving a 1-hour test MAE of 138.28 and $R^2$ of 0.86. Second, a PyTorch CSRNet prototype that predicts 2D density maps and person counts from uploaded images. Third, a transparent deterministic comfort engine that builds a 6-dimension user preference profile during conversational onboarding and combines forecast/vision signals into an explainable 0–100 comfort score plus quieter-hour recommendations—all served through a modular FastAPI backend with Argon2id/JWT auth and a React TypeScript frontend."*

> **2-Minute Detailed Technical Walkthrough:**  
> Cover 5 beats calmly: **(1) Problem:** objective crowd count != subjective comfort. **(2) Data & ML:** Smart Dublin 2023–2025 hourly Parquet (`1,052,064` rows, `41` channels), strict causal lags (`shift(1)` before rolling windows), Train `2023–2024` / Val `H1 2025` / Test `H2 2025`, XGBoost beating Persistence across `1h–24h`, empirical `q10/q90` uncertainty intervals. **(3) CV Prototype:** CSRNet VGG-16 frontend + 6 dilated convs (`dilation=2`) + Gaussian density maps — explicitly noting it is calibrated on 4 synthetic images pending full UCF-QNRF GPU training. **(4) Personalization & Architecture:** FastAPI layered design (Router → Schema → Service → Repository → SQLAlchemy 2.0 ORM with Alembic migrations, Argon2id + JWT rotation + replay revocation). **(5) Honest Gaps:** live UI/backend schema mismatches, 3 routers still needing DB injection wiring, single `h1` artifact served at runtime, and local PostgreSQL remaining blocked pending Docker/hosted Postgres.

> **Simple Explanation for a Non-Technical Interviewer:**  
> *"Imagine Google Maps tells you a shopping street is busy, and you just give up going. CrowdSense AI learns how much crowding, waiting, and noise **you** personally tolerate—like preferring quiet mornings for reading at a café, even if you don't mind lively streets on weekends. Using 3 years of historical city foot-traffic data, it predicts how busy a street will be in the next few hours, warns you if it doesn't match your comfort style, and suggests calmer hours instead."*

---

## PART 4 — Dataset, Data Preprocessing & Data Leakage

### Deep Dive: Smart Dublin Footfall Pipeline (`src/data/footfall/ingest_dublin.py` & `src/features/footfall_features.py`)

1. **What is it?** The data ingestion, cleaning, and time-series feature pipeline turning multi-year Irish open-data pedestrian spreadsheets into a unified, leak-free Parquet dataset.
2. **Why is it needed?** Raw municipal counter CSVs arrive yearly (`2023`, `2024`, `2025`), contain `115–118` wide columns including total/IN/OUT sub-channels, noisy renamed column headers (like `(Counter nonrepsonsive - Removed to return to supplier)`), and gaps. ML models require long-format `(timestamp, location_name, pedestrian_count)` tables sorted per sensor.
3. **Why chosen for CrowdSense AI?** Smart Dublin via Ireland's Open Data Portal (**data.gov.ie**) provides real, continuous, hourly pedestrian counts across central Dublin streets under **CC-BY 4.0** open license (*"Contains Irish Public Sector Data licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence"*).
4. **Where used?**
   - Ingestion: `src/data/footfall/ingest_dublin.py`
   - Feature engineering & splitting: `src/features/footfall_features.py`
   - Raw inputs: `data/raw/footfall/dublin_footfall_{2023,2024,2025}.csv` + `dublin_counter_locations.csv` (`34` counter rows, `7` columns)
   - Processed outputs: `data/processed/footfall/dublin_footfall_hourly.parquet` (`3.29 MB`, `1,052,064` rows, `41` locations) & `dublin_footfall_sample.csv`
5. **How it works internally (CSV vs Parquet, Pandas, NumPy):**
   - **CSV vs Parquet:** CSV is human-readable plain text (~`8.7 MB` raw across 3 years), slow to parse, and loses dtypes. **Apache Parquet** stores data **columnarly** with binary compression (`3.29 MB` for `1.05M` rows), preserves exact `datetime64` and `float/int` types, and reads columns selectively ~10–50x faster.
   - **Pandas & NumPy:** A **Pandas `DataFrame`** is a 2D labeled table; each column is a `Series` backed by contiguous **NumPy `ndarray`** C-arrays for vectorized math (`np.sin`, `np.cos`, `.shift()`, `.rolling()`) instead of slow Python `for` loops.
6. **Step-by-step preprocessing workflow:**
   - Parse yearly CSVs (`8,760` rows in `2023`, `8,784` leap-year rows in `2024`, `8,760` rows in `2025`), unify timestamps, drop aggregate/non-primary directional sub-columns (`IN`/`OUT`) where appropriate to extract primary location totals, melt wide columns into long `(timestamp, location_name, pedestrian_count)` rows, deduplicate `(timestamp, location_name)`, enforce numeric/non-negative types, sort strictly by `["location_name", "timestamp"]`, handle missing values (`NaN` preserved cleanly before strict `.dropna(subset=FEATURE_COLUMNS + [target_col])` per horizon), and export Parquet.
7. **Actual files, functions & parameters:**
   - `build_calendar_features(df)` computes `hour`, `day_of_week`, `month`, `is_weekend` (`day_of_week.isin([5, 6])`), and cyclical `hour_sin/cos`, `day_sin/cos`, `month_sin/cos`.
   - `engineer_time_series_features(df, include_targets=True)` sorts `["location_name", "timestamp"]`, groups `df.groupby("location_name")["pedestrian_count"]`, builds `lag_1h`, `lag_2h`, `lag_24h`, `lag_168h`, builds `shifted = grouped.shift(1)` for `rolling_mean_6h` (`min_periods=3`), `rolling_mean_24h` (`min_periods=12`), `rolling_std_24h` (`min_periods=12`), and builds targets `target_h1/h3/h6/h12/h24` (`grouped.shift(-1)` .. `shift(-24)`).
   - `create_chronological_splits(df, target_col="target_h1")`: Train `< 2025-01-01`, Val `2025-01-01..2025-06-30`, Test `2025-07-01..2025-12-31`.
8. **Important variables:** `FEATURE_COLUMNS` (all 17 features), `grouped`, `shifted = grouped.shift(1)`.
9. **Alternatives:** Spark/Polars (overkill for 1M rows in RAM), CSV storage (slower), interpolating all gaps blindly (can inject false smoothness across broken sensor outages).
10. **Why suitable:** Handles 1M rows in seconds on a laptop CPU in pure Pandas/PyArrow with explicit provenance documented in `data/README.md`.
11. **Advantages & Limitations:** Real urban multi-year seasonal patterns; **Limitation:** dataset ends `2025-12-31` (historical only — not live sensors), and `dublin_counter_locations.csv` has `34` rows while normalized series tracks `41` named channels across renamed sensors over 2023–2025.
12. **Interviewer questions & 13. Student answer:** Covered carefully below under **Data Leakage** and **Part 14**.

### Critical Concept: Data Leakage & Causal Features
- **What is data leakage?** When information from **after** the prediction timestamp (`t+1`, `t+2`, or test-set statistics) accidentally enters training features (`X`), giving fake high validation accuracy that collapses in production.
- **Why random train/test splitting fails on time series:** At 3:00 PM on Friday, randomly putting 2:00 PM and 4:00 PM in `Train` and 3:00 PM in `Test` lets the model interpolate between known past AND known future neighbors! In reality, at forecast time you NEVER know 4:00 PM.
- **What causal features mean:** Features computable using *only* timestamps $\le t$ before predicting $t+h$.
- **Why `shifted = grouped.shift(1)` matters in `footfall_features.py` (lines 73–76):** Calling `.rolling(24).mean()` directly on `pedestrian_count` would include hour `t`'s own count (or worse, overlapping future windows if shifted wrong). Using `grouped.shift(1)` first guarantees rolling means strictly average `[t-1, t-2, ..., t-24]`, verified by unit tests (`tests/test_features.py`).
- **Practical example:** Suppose sensor count spikes at `18:00` during a concert. If `rolling_mean_6h` didn't shift past `t` (or if you filled `NaN` with global column mean across 2023–2025 before splitting), future 2025 holiday averages leak into 2023 training rows! Our `create_chronological_splits` prevents this: **Train (`2023–2024`)**, **Validation (`Jan–Jun 2025`)**, **Test (`Jul–Dec 2025`)**.

---

## PART 5 — Machine Learning & Footfall Forecasting

### 1. Core ML Foundations (Simple English + Correct Terms)
- **AI vs ML vs Deep Learning:** AI is any software mimicking intelligent decisions (including rules). Machine Learning learns mathematical patterns from labeled data. Deep Learning uses multi-layer neural networks (`CSRNet`).
- **Traditional Algorithm vs Trained ML Model:** In `comfort_engine.py`, *we* hand-coded rules (`if forecast < 500: "low"`). In `XGBoost`, *the algorithm* discovers thousands of split rules (`if hour_sin > 0.5 and lag_24h < 420 ...`) automatically from 454,703 historical rows.
- **Supervised Regression:** Learning a mapping $f(X) \to y$ where $y$ is a continuous number (`pedestrian_count`), unlike **Classification** (`spam` vs `not spam`) or **Unsupervised Learning** (clustering unlabeled data).
- **Train / Validation / Test:** `Train` fits tree weights; `Validation` selects the champion model (`XGBoost` vs `HistGradientBoosting`) and computes residual quantiles (`q10`, `q90`); `Held-Out Test` measures unbiased real-world generalization once.
- **Overfitting vs Underfitting:** Overfitting memorizes training noise (great train score, bad test score); underfitting is too simple (misses rush-hour peaks on both).
- **Hyperparameters vs Model Parameters:** Tree split thresholds are learned *parameters*; `max_depth=6` and `learning_rate=0.08` are human-chosen *hyperparameters*. **Serialization** (`joblib.dump`) saves the trained Python object to disk (`footfall_model.joblib`) so FastAPI doesn't retrain on every request.

### 2. Deep Dive: XGBoost & Feature Engineering (`src/models/footfall/train.py` & `predict.py`)

1. **What is XGBoost?** **eXtreme Gradient Boosting** — an optimized ensemble library that builds decision trees **sequentially**, where each new tree learns to predict and correct the **residual errors** (gradients of the loss function) left by all previous trees, controlled by a shrinkage **learning rate** (`eta`) and **L1/L2 tree regularization**.
2. **Why needed & why chosen:** Hourly urban footfall mixes non-linear interactions (`weekday 8 AM on Grafton Street != Sunday 8 AM`). Linear Regression fails on curves; Random Forest builds trees independently (bagging), often leaving bias; XGBoost captures sharp diurnal/weekend interactions rapidly on CPU (`454k` rows in seconds) with strong accuracy.
3. **Comparison — Linear vs Tree vs RF vs Gradient Boosting vs XGBoost:**
   - *Linear Regression:* Fits one straight hyperplane; fast baseline, misses non-linear rush-hour spikes.
   - *Single Decision Tree:* High variance (overfits one outlier day easily).
   - *Random Forest:* Averages many independent trees trained on bootstrap samples (bagging) — reduces variance, slower than GBDT on tabular data for the same accuracy.
   - *Gradient Boosting / HistGradientBoosting / XGBoost:* Builds shallow trees **sequentially** to shrink residual error step by step, adding regularization + column/row subsampling (`subsample=0.8`, `colsample_bytree=0.8`) to prevent overfitting.
4. **Where used in CrowdSense AI:**
   - Training & selection: `train_multi_horizon_benchmark()` in `src/models/footfall/train.py`
   - Live inference: `FootfallPredictor.predict_next_hours()` in `src/models/footfall/predict.py`
   - Wrapped by FastAPI: `backend/app/services/footfall_service.py` -> `POST /api/v1/forecast/predict`
5. **Actual 17 Implemented Features (`FEATURE_COLUMNS` in `src/features/footfall_features.py`):**
   - **Calendar (4):** `hour` (`0–23`), `day_of_week` (`0–6`), `month` (`1–12`), `is_weekend` (`1` if Sat/Sun else `0`).
   - **Cyclical Trigonometric (6):** `hour_sin`, `hour_cos` ($\sin/\cos(2\pi \cdot \text{hour}/24)$), `day_sin`, `day_cos` (`/7`), `month_sin`, `month_cos` (`(month-1)/12`) — guarantees `23:00` and `00:00` sit mathematically adjacent instead of `23` vs `0` apart!
   - **Lags (4):** `lag_1h`, `lag_2h`, `lag_24h` (yesterday same hour), `lag_168h` (last week same weekday & hour).
   - **Rolling Past Stats (3, on `shift(1)`):** `rolling_mean_6h`, `rolling_mean_24h`, `rolling_std_24h` (recent volatility).
   - *(Implemented vs Suggested note: Notice `location_name` is NOT encoded as an input feature in `FEATURE_COLUMNS`! The global model distinguishes corridors through their recent lag/rolling scale rather than a location ID embedding/categorical feature — adding target-encoded or one-hot location ID + weather/holidays are future improvements, not currently implemented.)*
6. **Exact XGBoost Hyperparameters in `train.py` (line 88):**
   - `n_estimators=150` (150 sequential trees), `max_depth=6`, `learning_rate=0.08`, `subsample=0.8`, `colsample_bytree=0.8`, `random_state=42`, `n_jobs=-1`. Competes against `HistGradientBoostingRegressor(max_iter=150, max_depth=8, learning_rate=0.08)` by **Validation MAE**.
7. **Multi-Horizon Forecasting (`1h, 3h, 6h, 12h, 24h`) & Known Bug:**
   - Why multiple horizons? Going out in 1 hour (`1h`), planning lunch (`3h`), or planning tonight/tomorrow (`12h/24h`) require different lead times.
   - **[HONEST CODE REALITY — IMPORTANT INTERVIEW FACT]:** In `src/models/footfall/train.py`, the benchmark loop trains and evaluates all 5 horizons (`target_h1..target_h24`), **but line 133 (`if horizon == "target_h1":`) only saves `footfall_model.joblib` for `1h`!** And `FootfallPredictor` in `predict.py` loads only `footfall_model.joblib` + `target_h1`'s `q10=-248.38` / `q90=+232.21` quantiles for **every** requested `horizon_hours`. Correct design: save `footfall_model_h{1,3,6,12,24}.joblib` and load the matching horizon artifact + quantiles at inference. Also note `predict.py` builds calendar features for `forecast_ts` (`curr_ts + horizon`) using `recent_counts[-1]` as `lag_1h` (so at runtime `lag_1h` acts as last-observed anchor rather than `forecast_ts - 1h`).
8. **Natural Student-Level Answer:**  
   > *"I chose XGBoost for footfall forecasting because hourly street counts have strong non-linear calendar and lag interactions—for example, Friday at 5 PM looks completely different from Sunday at 5 PM. In `footfall_features.py`, I engineered 17 causal features including cyclical sin/cos time encodings, 1h/2h/24h/168h lags, and shifted 6h/24h rolling statistics, evaluated chronologically on 2023–2025 Dublin data. XGBoost won validation MAE against HistGradientBoosting and beat Persistence (`138.28` vs `150.53` MAE at 1h). One known bug I audited and plan to fix is that `train.py` only saved the `1h` joblib file for serving, so 3h–24h inference currently reuses the 1h weights rather than loading separate horizon artifacts."*

### 3. Evaluation Metrics & Baselines (Formulas, Examples & Verified Results)

Let $y_i$ be actual footfall, $\hat{y}_i$ be predicted footfall, $\bar{y}$ be mean actual footfall across $n$ samples:

- **MAE (Mean Absolute Error):** $\frac{1}{n}\sum |y_i - \hat{y}_i|$ — average error in original units (pedestrians/hour). *Example:* errors of `+100` and `-200` give MAE = `150`. Easy for non-technical stakeholders to read.
- **MSE & RMSE (Root Mean Squared Error):** $\text{RMSE} = \sqrt{\frac{1}{n}\sum (y_i - \hat{y}_i)^2}$ — squares errors before averaging, so large misses (e.g., off by `1,000` during an event vs `100` normal misses) weigh heavily. Notice in `1h` test results RMSE (`327.83`) > 2x MAE (`138.28`), proving occasional big crowd spikes exist.
- **$R^2$ (Coefficient of Determination):** $1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$ — proportion of variance explained (`0.8598` = ~86% of hourly variance captured). **Why can $R^2$ be negative?** If a model performs *worse* than simply predicting the flat average $\bar{y}$ (e.g., on a tiny dead sensor like `Henry Street/Coles Lane/Dunnes`, where test $R^2$ is `-391.6` in `multi_horizon_metrics.json` because sensor counts near 0 cause tiny errors to dwarf near-zero variance!).
- **MAPE vs WAPE:** Plain MAPE ($\frac{100}{n}\sum \frac{|y_i-\hat{y}_i|}{|y_i|}$) explodes toward infinity whenever `y_i` is `0` or `1` at 3:00 AM (`1h` MAPE is `353.79%`!). **WAPE (Weighted Absolute Percentage Error)** = $\frac{\sum |y_i - \hat{y}_i|}{\sum |y_i|} \times 100$ solves zero-inflation by dividing total error by total city footfall (`24.33%` at `1h`).
- **Why Baselines Matter (`src/models/footfall/baselines.py`):** Always compare ML against simple no-ML rules!
  - **Persistence Baseline:** Predict tomorrow/next hour equals the last known count ($\hat{y}_{t+h} = y_t$). Test MAE at 1h = `150.53` ($R^2 = 0.8382$).
  - **Daily Seasonal Naive:** Same hour yesterday ($\hat{y}_{t+h} = y_{t+h-24}$). Test MAE at 1h = `224.00`.
  - **Weekly Seasonal Naive:** Same hour last week ($\hat{y}_{t+h} = y_{t+h-168}$). Test MAE at 1h = `220.60`.

| Horizon | Champion (`train.py`) | Test MAE | Test RMSE | Test $R^2$ | Test WAPE | Persistence MAE | Held-Out Test Samples |
|---|---|---:|---:|---:|---:|---:|---:|
| **1h** | XGBoost | **138.28** | 327.83 | **0.8598** | **24.33%** | 150.53 | 85,989 |
| **3h** | XGBoost | **167.32** | 369.17 | **0.8223** | 29.43% | — | 85,935 |
| **6h** | XGBoost | **180.72** | 412.20 | **0.7786** | 31.77% | — | 85,854 |
| **12h** | XGBoost | **192.02** | 450.13 | **0.7358** | 33.77% | — | 85,692 |
| **24h** | XGBoost | **172.39** | 440.01 | **0.7468** | 30.39% | — | 85,370 |

*(Why does 24h MAE `172.39` improve compared to 12h MAE `192.02`? Because pedestrian patterns 24 hours later match the same time-of-day cycle via `lag_24h` / `lag_168h`, whereas +12h shifts opposite day-to-night regimes!)*


---

## PART 6 — Computer Vision & CSRNet

### 1. Computer Vision & CNN Fundamentals
- **What is Computer Vision?** Teaching computers to extract structured meaning from pixel matrices `(H x W x Channels)` where each RGB pixel has Red, Green, Blue intensities (`0–255`).
- **Four Vision Tasks Compared:**
  - *Image Classification:* 1 label for the whole image ("crowded street").
  - *Object Detection (YOLO/Faster R-CNN):* Bounding boxes `[x1, y1, x2, y2]` around each object.
  - *Image Segmentation:* Pixel-by-pixel mask labeling.
  - *Object / Crowd Counting (CSRNet):* Outputs a **continuous density map** whose spatial integral equals person count.
- **Why Object Detection Fails in Dense Crowds:** In concerts, plazas, or busy avenues, faraway heads may be only **3–8 pixels wide** and overlap heavily (**occlusion**). Bounding-box detectors suppress overlapping boxes via **Non-Maximum Suppression (NMS)** and miss tiny heads, drastically undercounting crowds.
- **How a CNN Works Internally:**
  - **Convolution (`Conv2d`) & Kernels/Filters:** A small $3\times 3$ weight matrix slides across the image, multiplying and summing pixels to output **feature maps** detecting edges, textures, and head shapes.
  - **Stride & Padding:** *Stride* is how many pixels the filter jumps each step; *padding* adds border pixels (zeroes) so spatial dimensions stay aligned.
  - **ReLU (`max(0, x)`):** Adds non-linearity so stacked layers learn complex curves instead of collapsing into one linear function.
  - **Pooling (`MaxPool2d`):** Shrinks spatial height/width (e.g., by `2x`) to summarize features and cut compute.
  - **Tensors & Shapes (`B, C, H, W`):** PyTorch stores images as 4D tensors: Batch size `B`, Channels `C` (`3` for RGB), Height `H`, Width `W`. Inside `CrowdVisionPredictor`, input is `(1, 3, 512, 512)` and output density map is `(1, 1, 64, 64)` ($1/8$ resolution).

### 2. Deep Dive: CSRNet, Dilated Convolutions & Density Maps (`src/models/crowd_vision/` & `src/data/crowd_vision/`)

1. **What is CSRNet?** **Congested Scene Recognition Network** (Li, Zhang & Chen, *CVPR 2018*) — a CNN designed specifically to count highly congested crowds by pairing a **VGG-16 feature frontend** with a **dilated convolutional backend**.
2. **Why needed & why chosen:** Plain encoder-decoder CNNs either lose spatial resolution through too many max-pools or require huge parameters to enlarge receptive fields. **Dilated (atrous) convolutions** expand what each neuron sees *without* downsampling below $1/8$ or adding extra weights.
3. **Where used in CrowdSense AI:**
   - Architecture: `CSRNet` in `src/models/crowd_vision/csrnet.py`
   - Ground-truth density generation: `src/data/crowd_vision/density_map.py`
   - Training script: `src/models/crowd_vision/train.py`
   - Inference & Base64 heatmap: `CrowdVisionPredictor` in `src/models/crowd_vision/predict.py`
   - Backend wrapper: `CrowdVisionService.estimate_from_bytes()` (`backend/app/services/crowd_vision_service.py`) -> `POST /api/v1/vision/estimate`
4. **How it works internally (Architecture & Math):**
   - **Frontend (`self.frontend = nn.Sequential(*features[:23])`):** Takes the first 10 convolutional layers of VGG-16 (`conv1_1` through `conv4_3`, containing 3 `MaxPool2d` layers). Spatial size drops by $2^3 = 8\times$ (`512x512 -> 64x64`), expanding channels to `512`.
   - **Backend (`self.backend`):** **6 dilated 2D convolution layers (`kernel_size=3, padding=2, dilation=2`)** with channel schedule `512 -> 512 -> 512 -> 512 -> 256 -> 128 -> 64` + `ReLU`. Why `dilation=2`? It inserts a 1-pixel gap between the $3\times 3$ kernel taps, giving a **$5\times 5$ receptive field** per layer using only `9` weights instead of `25`! Stacking 6 layers grows the **receptive field** wide enough to tell a group of heads apart from background clutter while keeping exact `64x64` map resolution.
   - **Output Head (`nn.Conv2d(64, 1, kernel_size=1)`):** Compresses 64 feature channels into a 1-channel 2D **density map**.
   - **Count Integration:** `raw_count = float(torch.sum(density_out).item())`, then `max(0, round(raw_count))`.
5. **Gaussian Density Maps & Count Conservation (`src/data/crowd_vision/density_map.py`):**
   - Crowd datasets label **each person's head center `(x, y)`** as a dot (`.mat` key `annPoints`).
   - Why turn dots into blurry Gaussians? Single 1-pixel spikes make pixelwise MSE training unstable if predictions shift by 1 pixel. Smoothing each dot with a **2D Gaussian kernel** creates a continuous hill peaking at the head.
   - `generate_fixed_gaussian_density_map(..., sigma=15.0)`: Places `1.0` at each `(x, y)`, runs `scipy.ndimage.gaussian_filter`, then multiplies by `len(points) / sum_density` for **exact count conservation** ($\sum D(x,y) = N$).
   - `generate_knn_adaptive_density_map(..., k=3, beta=0.3, min_sigma=4.0, max_sigma=25.0)`: Uses `scipy.spatial.KDTree` to compute each head's average distance to its `k=3` nearest neighbors ($\sigma_i = \text{clip}(0.3 \cdot \bar{d}_i, 4, 25)$). Tiny dense background heads get narrow Gaussians; close foreground heads get wider Gaussians!
6. **Complete Image-to-Count Inference Pipeline (`CrowdVisionPredictor.predict_image`):**
   1. Open image bytes/path via PIL and `.convert("RGB")`; record `orig_w, orig_h`.
   2. Resize via `BILINEAR` to `target_size=(512, 512)`.
   3. Convert to tensor (`[0, 1]`) and normalize using ImageNet `mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`.
   4. Run `self.model.eval()` inside `torch.no_grad()` on CPU/CUDA -> `density_out` `(1, 1, 64, 64)`.
   5. Sum `density_out` -> `estimated_people_count = max(0, round(raw_count))`.
   6. Render `density_np` with Matplotlib `jet` colormap (`Agg` headless backend) into `io.BytesIO`, Base64-encode as `"data:image/png;base64,..."`.
7. **Actual UCF-QNRF Status & Honest Limitations (`[PROTOTYPE]`):**
   - **Real UCF-QNRF dataset:** `1,535` high-res crowd photos (`1,201` train / `334` test, `1.25M` head annotations, Idrees et al. *ECCV 2018*), ~`4.55 GB`.
   - **What is actually in CrowdSense AI today:** Full UCF-QNRF was **not** downloaded. `data/interim/crowd_images/sample_qnrf/` contains only **4 synthetic training images** (`47, 45, 73, 40` points) and **2 test images** (`64, 64` points).
   - **Checkpoint reality (`artifacts/crowd_vision/crowd_vision_metadata.json` & `csrnet_checkpoint.pth`, `186.16 MB`):** Trained on **CPU for 12 epochs** on those **4 calibration images** at `256x256` (`batch_size=2`, `lr=1e-5`, duration `100.57s`), achieving `MAE: 55.9`, `RMSE: 55.9`, `MAPE: 85.99%` on 2 test samples. Running live CPU inference on `Test/img_0001.jpg` outputs count **`8`** vs ground-truth **`64`**.
   - **Service safety & known UI bug:** `CrowdVisionService` safely limits uploads (`MAX_UPLOAD_SIZE_BYTES`), checks extensions/MIME, verifies PIL decoding (`>=32x32`), and measures latency — **but** `CrowdVisionPage.tsx` currently expects wrong JSON keys (`estimated_head_count` instead of `estimated_people_count`, `heatmap_base64` instead of `density_heatmap`, and prepends `"data:image/png;base64,"` a second time!).
8. **Natural Student-Level Answer (CV Prototype):**  
   > *"For image-based counting I implemented CSRNet in PyTorch (`src/models/crowd_vision/csrnet.py`) using the first 10 layers of VGG-16 (`features[:23]`) followed by 6 dilated convolution layers (`dilation=2`) and a `1x1` head. Unlike YOLO bounding boxes which miss heavily occluded heads in dense scenes, CSRNet predicts a continuous 2D density map whose integral estimates total head count. Right now, because I trained locally on CPU without a GPU or downloading the 4.55 GB UCF-QNRF dataset, my checkpoint is explicitly scoped and disclosed as a 12-epoch calibration prototype trained on 4 images (`MAE ~55.9` on 2 samples)—proving the full preprocessing, density-map, and FastAPI Base64 heatmap pipeline end-to-end, while clearly not claiming research benchmark accuracy yet."*

---

## PART 7 — Personalization & Comfort Engine

### Deep Dive (`src/personalization/`)

1. **What is it?** A **deterministic, rule-based personalized comfort scoring and quieter-time recommendation engine** tailored to individual sensory tolerances.
2. **Why is it needed?** A count of `1,200 pedestrians/hr` means completely different experiences to two people. CrowdSense captures *why* someone dislikes crowds (density, personal space buffer, noise, queues, activity context) so advice fits the person.
3. **Why chosen (`Rule-Based` instead of black-box ML/LLM):** No large labeled dataset of personal crowd-comfort surveys tied to Dublin sensors existed (`legacy/data/context_crowd_comfort.csv` was tiny/synthetic). Deterministic Python rules guarantee **100% explainability, reproducibility, zero hallucination, and easy unit testing** while working alongside XGBoost forecasts.
4. **Where used in our project:**
   - Profile schema: `PersonalComfortProfile` in `src/personalization/profile_schema.py`
   - Question bank: `QuestionStrategy` (`Q1`–`Q6`) in `src/personalization/question_strategy.py`
   - Conversational state & mock NLP: `ConversationManager` & `MockLLMProvider` in `src/personalization/conversation_manager.py`
   - Comfort scoring: `PersonalizedComfortEngine.assess_destination_comfort()` in `src/personalization/comfort_engine.py`
   - Quieter windows: `QuieterTimeRecommender.recommend_alternative_hours()` in `src/personalization/recommendations.py`
   - Feedback schema: `src/personalization/feedback_schema.py`
5. **The 6 Structured Profile Dimensions (`PersonalComfortProfile`):**
   - `overall_crowd_tolerance`: `peaceful_only`, `low_tolerance`, `moderate_tolerance`, `high_tolerance`, `thrives_in_crowds`, `unknown`
   - `personal_space_preference`: `needs_large_buffer`, `comfortable_normal`, `tolerates_close`, `unknown`
   - `noise_tolerance`: `prefers_quiet`, `moderate_noise`, `enjoys_lively`, `unknown`
   - `queue_tolerance`: `avoids_queues`, `short_queues_ok`, `patient`, `unknown`
   - `preferred_environment`: `indoor_only`, `outdoor_preferred`, `any_environment`, `unknown`
   - `preferred_visit_times`: `list[TimePreference]` (`early_morning`, `midday`, `afternoon`, `evening`, `late_night`, `no_preference`)
   - Plus `activity_tolerances` (`dict`, e.g., `{'cafe': 'peaceful_only', 'concert': 'high_tolerance'}`), `optional_max_crowd_threshold`, `preference_sources` (`explicit_answer`, `inferred_by_llm`, `user_manual_edit`), and `unknown_fields`.
6. **How Conversational Onboarding & `MockLLMProvider` Work (`conversation_manager.py`):**
   - **What is `MockLLMProvider`?** A deterministic **keyword-matching extractor** (not a real neural LLM!) used so onboarding runs locally without paid API keys or network dependencies. It inspects lowercased text per `question_id` (`Q1_GENERAL_TOLERANCE`..`Q6_TIME_PREFERENCE`), handles `"skip"` by marking the dimension `unknown`, and updates `PersonalComfortProfile`.
   - **Rules vs ML vs LLM:** *Rules* = explicit human `if/elif` policy (here: comfort scoring & `MockLLMProvider`); *ML* = statistical pattern learner (`XGBoost`); *LLM* = large pretrained transformer handling open-ended language understanding (optional future adapter behind `LLM_PROVIDER`).
7. **Exact Deterministic Comfort Scoring Logic (`comfort_engine.py` lines 53–198):**
   - **Step 1 — Honest Data Availability Guard:** Requires at least one of `footfall_forecast`, `image_estimate`, or `recent_observation`. If none exist -> returns status **`insufficient_data`**, score **`0`**, and disclaimer *"CrowdSense does not fabricate missing crowd observations."*
   - **Step 2 — Effective Tolerance:** Uses `activity_tolerances[activity_type.lower()]` if configured; otherwise `overall_crowd_tolerance`.
   - **Step 3 — Footfall & Visual Buckets:**
     - `footfall_level`: `<500` -> `low`; `<1500` -> `moderate`; `<3500` -> `high`; `>=3500` -> `very_high`.
     - `visual_level`: `<20` -> `sparse`; `<60` -> `moderate`; `<140` -> `dense`; `>=140` -> `congested`.
   - **Step 4 — Preference Match Score (`0–100`) & Status Mapping:**
     - `PEACEFUL_ONLY`: `low/sparse` -> **`95`** (`likely_comfortable`); `moderate` -> **`55`** (`moderately_crowded`); `high/very_high/dense/congested` -> **`25`** (`may_exceed_preference`).
     - `LOW_TOLERANCE` / `UNKNOWN`: `low` -> **`90`** (`likely_comfortable`); `moderate` -> **`65`** (`moderately_crowded`); `high+` -> **`35`** (`may_exceed_preference`).
     - `MODERATE_TOLERANCE`: `low/moderate` -> **`92`** (`likely_comfortable`); `high/dense` -> **`70`** (`moderately_crowded`); `very_high/congested` -> **`45`** (`may_exceed_preference`).
     - `HIGH_TOLERANCE` / `THRIVES_IN_CROWDS`: -> **`95`** (`likely_comfortable`).
     - *(Default baseline before branches is `75` — e.g., when only `recent_observation` was passed without forecast/image buckets.)*
   - **Step 5 — Personal Space Modifier:** If `personal_space_preference == NEEDS_LARGE_BUFFER` and `footfall_level in ["high","very_high"]` or `visual_level in ["dense","congested"]`: subtracts `20` points (`max(20, match_score - 20)`) and escalates `moderately_crowded` -> `may_exceed_preference`.
   - **Step 6 — Unavailable Dimension Transparency:** Explicitly appends `"realtime_acoustic_decibels"` and `"physical_queue_length"` to `unavailable_factors` and clarifies the score is heuristic decision-support, not a clinical probability.
8. **Quieter-Time Recommender (`QuieterTimeRecommender.recommend_alternative_hours`):**
   - Iterates `search_horizons` (default `[1, 2, 3, 4, 6, 8, 12]`), calls `FootfallPredictor.predict_next_hours()` + `PersonalizedComfortEngine.assess_destination_comfort()`, and ranks windows by **`(-match_score, forecasted_count)`** so the most comfortable & calmest window sits first.
9. **Honest Persistence Gap (`[PARTIAL / KNOWN BUG]`):** While `PersonalComfortEngine` and unit tests (`8/9` pass on disk, `1` fails on `tests/`? Wait: all `src/personalization` logic passes when `.joblib`/`.parquet` exist; `105/105` Dec 4!) are complete, in the **live FastAPI server**, `onboarding`, `profiles`, `feedback`, and `comfort` services default to **RAM-only `InMemory*Repository` singletons (`memory.py`)** rather than `Postgres*Repository`, so profiles vanish across server restarts and `/comfort/assess` reads RAM instead of the database!
10. **Natural Student-Level Answer:**  
    > *"Our comfort engine is intentionally deterministic and rule-based (`PersonalizedComfortEngine` in `comfort_engine.py`) rather than an opaque black-box classifier. We capture 6 sensory dimensions plus activity-specific overrides in a versioned Pydantic `PersonalComfortProfile`, map forecast/vision intensities into human-readable tiers, score 0–100 with explicit reasons and penalties like `-20` for users needing a large walking buffer, and return `insufficient_data` whenever observations are absent. It pairs directly with XGBoost inside `QuieterTimeRecommender` to rank candidate hours by match score and lowest predicted crowd. Today onboarding text extraction uses a deterministic `MockLLMProvider` keyword engine, and wiring the live API routers from in-memory repositories to SQLAlchemy is one of the high-priority fixes I identified."*


---

## PART 8 — Backend Development (`backend/app/`)

### 1. Python Concepts Used Directly in CrowdSense AI
- **Functions & Type Hints:** Standalone reusable blocks with static type annotations (`def predict_next_hours(..., recent_counts: list[float], horizon_hours: int = 1) -> dict[str, Any]:`) used by FastAPI & Pydantic to auto-validate inputs.
- **Classes, Objects & Inheritance:** `class CSRNet(nn.Module)` inherits PyTorch's `Module`; `class PostgresProfileRepository(IProfileRepository)` implements an abstract repository interface; `class UserModel(Base)` inherits SQLAlchemy's declarative `Base`.
- **Decorators (`@router.post`, `@asynccontextmanager`, `@model_validator`):** Functions wrapping other functions to attach HTTP routes, startup/shutdown lifecycles, or Pydantic validation rules.
- **Modules & Packages (`__init__.py`):** Organize `src/` (reusable ML/domain logic) separately from `backend/app/` (HTTP delivery) so ML scripts work offline without importing FastAPI.
- **Exceptions & Custom Handlers:** Custom domain exceptions (`InvalidImageException`, `FileTooLargeException`) caught by `register_exception_handlers(app)` in `backend/app/middleware/error_handling.py` return uniform JSON error envelopes instead of crashing with raw tracebacks.
- **`async`/`await`:** Non-blocking route/middleware handlers (`async def lifespan(app)`, `async def require_authenticated_user(...)`, `RequestIDMiddleware`) let FastAPI serve I/O smoothly without blocking the event loop. *(Note: CPU ML inference endpoints use standard `def` routes so FastAPI offloads them safely to AnyIO worker threads rather than blocking the event loop!)*
- **Environment Variables, Virtual Environments & `requirements.txt`:** Keep runtime secrets/URLs out of code and isolate Python packages. **[KNOWN BUG]:** `requirements.txt` currently omits 5 installed runtime/lint packages needed by the backend (`argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, `ruff`).

### 2. Deep Dive: FastAPI, Layered Architecture, Repository Pattern & DI

1. **What is FastAPI?** A high-performance Python web framework built on Starlette (ASGI) and Pydantic v2 for building typed REST APIs with automatic OpenAPI (`/openapi.json`) and interactive Swagger UI (`/docs`).
2. **Why needed & why chosen:** CrowdSense needs HTTP endpoints for React, strict JSON validation (`422` errors on bad payloads), cleanly injected auth/DB dependencies, and zero boilerplate OpenAPI documentation (critical for team & interviewer demos compared to raw Flask in `legacy/`).
3. **Where used:** `backend/app/main.py` (`create_application()`, mounts `/health`, `/ready`, `/`, CORS, `RequestIDMiddleware`, and `api_router` under `/api/v1`) aggregating 9 sub-routers in `backend/app/api/v1/api.py`:
   - `/auth` (`auth.py`) | `/` (`health.py`) | `/forecast` (`forecast.py`) | `/vision` (`vision.py`) | `/onboarding` (`onboarding.py`) | `/profiles` (`profiles.py`) | `/comfort` (`comfort.py`) | `/feedback` (`feedback.py`) | `/destinations` (`destinations.py`).
4. **REST API, HTTP Methods & Status Codes:**
   - `GET` (read `/health`, `/destinations`, `/profiles/{id}`), `POST` (create/compute `/auth/login`, `/forecast/predict`, `/vision/estimate`, `/comfort/assess`), `PUT`/`PATCH` (update profile `/profiles/{id}`), `DELETE` (remove saved destination).
   - Standard status codes: `200 OK`, `201 Created`, `401 Unauthorized` (bad/missing JWT), `403 Forbidden` (`verify_user_ownership()`), `404 Not Found`, `413 Payload Too Large` (`FileTooLargeException`), `422 Unprocessable Entity` (Pydantic field error), `503 Service Unavailable` (DB failure on `/ready`).
5. **Why Separate 6 Backend Layers?**
   - **Routers (`api/v1/endpoints/`):** Parse HTTP & check auth; **never** write raw SQL or ML math here.
   - **Schemas (`schemas/`):** Pydantic v2 DTOs defining exact API request/response shapes.
   - **Services (`services/`):** Orchestrate business workflows (image validation + latency timing in `CrowdVisionService`, `FootfallService`, `AuthService`).
   - **Repositories (`repositories/`):** Abstract storage behind interfaces (`interfaces.py`) so business services don't care whether storage is SQLite, PostgreSQL, or memory.
   - **ORM Models (`models/`):** SQLAlchemy 2.0 table definitions.
   - **Core & Middleware (`core/`, `middleware/`):** Settings (`config.py`), Argon2/JWT (`security.py`), request UUID tracing (`X-Request-ID`), CORS, global error envelope.
6. **Dependency Injection (`Depends`):** FastAPI automatically resolves `session: Session = Depends(get_db_session)` or `current_user = Depends(require_authenticated_user)`. In tests (`backend/tests/conftest.py`), we override dependencies cleanly to inject in-memory SQLite and mocked ML predictors!
7. **Natural Student-Level Answer:**  
   > *"I structured the FastAPI backend into clean layers—routers, Pydantic schemas, service classes, repositories, and SQLAlchemy 2.0 models—glued together with `Depends()` dependency injection. Routers handle HTTP and auth only, services coordinate ML/personalization rules, and repositories isolate persistence. That let me run isolated unit/API tests with `conftest.py` overrides and expose interactive `/docs` out of the box."*

### 3. Authentication & Security (`backend/app/core/security.py`, `auth_service.py`, `config.py`)

1. **Authentication vs Authorization:**
   - *Authentication ("Who are you?"):* Verifying email + password on `/auth/login` or decoding a signed Bearer access token (`require_authenticated_user`).
   - *Authorization ("Are you allowed to access this?"):* `verify_user_ownership(resource_owner_id, current_user)` raises `403 Forbidden` if User A tries to read/edit User B's profile, conversation, or history.
2. **Argon2id Password Hashing:**
   - Why never store plain text (or fast MD5/SHA-256)? If a DB leaks, attackers crack fast hashes at billions/sec on GPUs. **Encryption** is reversible with a key; **hashing** is one-way!
   - CrowdSense uses **`argon2-cffi` (`PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4, hash_len=32, salt_len=16)`)** — requiring `64 MB` RAM per guess, resisting GPU/ASIC cracking. Also enforces password strength (`>=8` chars, >=1 letter, >=1 number/special char) and lowercase email normalization.
3. **JWT (JSON Web Tokens), HS256, Access vs Refresh Rotation:**
   - **Important interview fact:** Standard JWTs are **signed (HMAC-SHA256 / `HS256`), NOT encrypted** (`base64url` header + payload + signature). Never put secrets or passwords inside JWT claims (`sub`, `email`, `role`, `type`, `jti`, `iat`, `exp`)! Signing prevents tampering (`InvalidSignatureError`).
   - **Access Token (`15 min`):** Short-lived stateless Bearer token so stolen tokens expire quickly.
   - **Refresh Token (`7 days`) + SHA-256 Storage + Replay Defense:** Stored in `refresh_tokens` table hashed with **`SHA-256` (`hash_token()`)**, never plaintext! Calling `/auth/refresh` marks the old token revoked and issues a brand-new pair (**token rotation**). If someone tries to reuse an already-revoked refresh token (**replay attack**), the backend revokes **all** refresh tokens for that user!
4. **Honest Security Weaknesses (`[PARTIAL / HARDENING NEEDED]`):**
   - Non-auth private routes currently depend on `get_current_active_user` instead of `require_authenticated_user`, which still falls back to `dev_user` (`is_authenticated=False`) in `APP_ENV=development/test`.
   - `APP_ENV=production` forbids SQLite (`validate_and_resolve_database_url`), **but** does not yet reject the default `JWT_SECRET_KEY` placeholder (`"crowdsense_dev_super_secret_jwt_key_2026_change_in_production"`).
   - `SecurityRedactingFormatter` in `logging.py` has a `pass` stub, and rate limiting (`slowapi`) / HTTP security headers are not yet added.

---

## PART 9 — Database & ORM (`backend/app/models/`, `database/`, `alembic/`)

1. **What is a Relational DB & ORM?** Stores structured records in normalized tables connected via **Primary Keys (`id` UUID)** and **Foreign Keys (`user_id` with `ondelete="CASCADE"`)** inside atomic **Transactions** (ACID). **SQLAlchemy 2.0 ORM** lets Python classes (`Mapped[...]`) read/write rows cleanly across SQL dialects; **Alembic** tracks schema DDL versions (`001_initial_schema.py`).
2. **Why SQLite (Dev) vs PostgreSQL 16 (Prod)?**
   - **SQLite (`crowdsense_dev.db`, `NullPool`, `PRAGMA foreign_keys=ON`):** Single-file zero-install local DB (`init_database_schema()` in `main.py` auto-runs Alembic `upgrade("head")` on SQLite dev startup so anyone can run locally without Docker!).
   - **PostgreSQL 16 (`QueuePool(pool_size=5, max_overflow=10, pool_pre_ping=True)`):** True multi-writer concurrency, native UUID/JSONB types, row-level locking. Explicitly enforced in `config.py` (`SQLite is strictly prohibited in production mode`).
3. **All 8 ORM Models (`backend/app/models/__init__.py`) Verified on Disk:**
   1. `UserModel` (`users`): `id (UUID PK)`, `email (unique indexed)`, `username`, `password_hash`, `is_active`, `is_verified`, `role`, timestamps, cascading `1:1`/`1:N` relationships to all user data.
   2. `RefreshTokenModel` (`refresh_tokens`): `jti`, `token_hash (SHA-256)`, `expires_at`, `revoked_at`, `replaced_by_jti` (enables rotation + replay detection).
   3. `UserProfileModel` (`user_profiles`): stores 6 comfort dimensions, `activity_tolerances` JSON, `preferred_visit_times` JSON, `preference_sources`, `unknown_fields`, `is_complete`, `summary_text`. *(Missing column vs Pydantic schema: `optional_max_crowd_threshold`.)*
   4. `ConversationModel` (`conversations`) & 5. `ConversationMessageModel` (`conversation_messages`): store multi-turn onboarding sessions & messages.
   6. `VisitFeedbackModel` (`visit_feedback`): post-visit feedback (`destination_name`, `reported_crowd_level`, etc.).
   7. `SavedDestinationModel` (`saved_destinations`): user bookmarks.
   8. `ComfortAssessmentModel` (`comfort_assessments`): stored assessment logs (`comfort/history`).
4. **Honest Persistence Bugs & PostgreSQL Status (`[KNOWN BUG / BLOCKED]`):**
   - **Working on SQLite DB:** `/auth/*`, `/destinations/saved`, `/comfort/history`, and `/ready` (`check_database_connectivity()` executing `SELECT 1`). Local `crowdsense_dev.db` (`152 KB`) has all 9 tables (`alembic_version` + 8 domain tables).
   - **RAM-Only Today:** Live endpoints `onboarding.py`, `profiles.py`, `feedback.py`, and `comfort.py` still instantiate in-memory singletons (`memory.py`), so onboarding profiles and feedback vanish on restart and `/comfort/assess` doesn't read `user_profiles` from DB!
   - **Crash Bug in PG Profile Adapter:** `backend/app/repositories/postgres/profile_repository.py:69` has a typo in its `except ValueError:` fallback referencing `QueueTolerance.MODERATE_WAIT` (doesn't exist; valid enum is `QueueTolerance.UNKNOWN`).
   - **PostgreSQL 16 Status:** **`BLOCKED` locally** — Docker CLI is unavailable and port `5432` returned `PermissionError [WinError 10013]`. Live Postgres (`verify_postgresql_live.py`) has NOT passed yet; only SQLite and offline Alembic SQL were executed.

---

## PART 10 — Frontend Development (`frontend/src/`)

1. **Stack & Architecture:** Built with **React 19**, **TypeScript 7**, **Vite 8**, **Tailwind CSS 3**, **React Router**, **TanStack Query**, **Axios**, and **Recharts**.
2. **Core Frontend Concepts in Action:**
   - **Components, Props & State:** Reusable UI primitives (`src/components/ui/{Badge,Button,Card,Input,Modal,Skeleton}.tsx`) + domain charts (`ComfortGauge.tsx`, `ForecastChart.tsx`).
   - **Hooks & Context:** `useState`, `useEffect`, custom `useAuth()` (`AuthContext.tsx`), `useMockMode()` (`MockModeContext.tsx`), TanStack `useQuery`/`useMutation`.
   - **Routing Guards (`routes/AppRoutes.tsx`):** Public routes (`/`, `/login`, `/register` wrapped in `PublicOnlyRoute`) vs 9 protected routes (`/dashboard`, `/onboarding`, `/explore`, `/destinations/:id`, `/comfort`, `/crowd-vision`, `/profile`, `/history`, `/settings` inside `ProtectedRoute` + `DashboardLayout`).
   - **Axios Auth & Single-Flight Refresh Queue (`services/client.ts`):** Request interceptor attaches `Bearer crowdsense_access_token`. Response interceptor catches `401`, sets `isRefreshing = true`, queues simultaneous failed calls in `failedQueue[]`, refreshes once via `POST /auth/refresh`, updates tokens, and replays all queued requests seamlessly!
   - **Mock Mode Toggle (`MockModeContext.tsx` / `mockData.ts`):** Lets UI demos work even offline — **and accidentally hid live API schema drift!**
3. **CRITICAL Honest Findings — 6 Live API Contract Mismatches & Synthetic Chart Data (`[BROKEN LIVE]`):**
   When `VITE_ENABLE_MOCK_MODE=false` (live FastAPI backend), **these exact mismatches break pages:**
   1. **Destinations (`Explore` / `Detail`):** Frontend reads `corridor_type` / `primary_sensor_id` / `description`, whereas FastAPI `destination.py` returns `sensor_channel_name` / `data_freshness` -> runtime crash (`corridor_type.replace(...)`).
   2. **Onboarding (`ConversationalOnboardingPage.tsx`):** UI expects `initial_message` & `options[]`, whereas `onboarding.py` returns `assistant_message` & `suggested_options`.
   3. **Vision (`CrowdVisionPage.tsx:225-256`):** UI reads `estimated_head_count`, `heatmap_base64`, `inference_time_ms` (vs `estimated_people_count`, `density_heatmap`, `inference_latency_ms`) and wraps `src={`data:image/png;base64,${...}`}` around a value that **already** starts with `"data:image/png;base64,"`!
   4. **Comfort (`ComfortAssessmentPage.tsx` & `ComfortGauge.tsx`):** UI omits `footfall_forecast` in `POST /comfort/assess`, causing the backend honest-guard to return **`insufficient_data` (score `0`)**; status badges also mismatch.
   5. **Feedback (`HistoryPage.tsx`):** Omits required `visit_timestamp` and sends mismatched enum labels -> HTTP **`422`**.
   6. **Profile Summary (`ProfileManagementPage.tsx`):** Reads `summary` + `core_traits` vs backend `summary_text`.
   - **Synthetic Chart Data (`ForecastChart.tsx:34-61` & `DestinationDetailPage.tsx`):** `ForecastChart.tsx` fabricates `T - 3h`, `T - 2h`, `T - 1h` "Actual" line points as **`baseCount * 0.72 / 0.85 / 0.94`**, and `DestinationDetailPage` submits hardcoded `recent_counts` (`[350, 420, 510, 580, 620]`) with `new Date().toISOString()`! Always disclose this honestly and plan to serve genuine historical window points instead.

---

## PART 11 — Software Engineering, Testing & Deployment Reality

| Tool / Practice | Concept & Role | Actual Verified State in CrowdSense AI Today |
|---|---|---|
| **Git & GitHub** | Version control & portfolio hosting (`main`, commit `a6c735b`, remotes `origin` & `crowdsense-ai`) | `149` deleted files just recovered cleanly; `.gitignore` needs deduplication; `LICENSE` missing; dual remotes out of sync (`88f7c58` vs `f443deb` vs `a6c735b`); `186.16 MB` `.pth` properly gitignored (`>100 MB` limit). |
| **Environments (`.env`)** | Isolate secrets & DB URLs from code | `.env.example`, `backend/.env.example`, `frontend/.env.example`, `frontend/.env` (`VITE_ENABLE_MOCK_MODE=false`) exist; **zero real secrets leaked**; `requirements.txt` missing 5 runtime packages. |
| **Pytest (`pytest`)** | Python unit, ML, DB & API test runner | Dec 4 full-tree baseline: **105/105 passed** (SQLite + mocked ML predictors in `conftest.py`; note `TestClient` hangs inside restricted Windows sandboxes due to AnyIO portal sockets). **Live PostgreSQL `verify_postgresql_live.py` is BLOCKED.** |
| **Vitest + Oxlint + TSC** | Frontend test & static checks | Dec 4 baseline: **11/11 Vitest** (only 4 files: `Badge`, `Button`, `ComfortGauge`, `client`), `oxlint` `0` errors (`5` warnings), `tsc` `0` errors. **Zero page tests & zero Playwright E2E tests exist.** |
| **Docker & Compose** | Containerization (`docker-compose.yml`) | Only local PostgreSQL 16 `docker-compose.yml` exists; Docker CLI is not installed on this machine; **no `Dockerfile`s exist yet**. |
| **CI/CD & Cloud Hosting** | Automated checks & live URL | **Not implemented** — no `.github/workflows/ci.yml` and no cloud deployment exists yet. |


---

## PART 12 — Complete Project Flows (8 Mermaid Diagrams & Step-by-Step Explanations)

### Diagram 1: Overall System Architecture
```mermaid
flowchart TD
    UI["React 19 + TS SPA (frontend/src)"] -->|Axios + Bearer JWT| API["FastAPI App (backend/app/main.py)"]
    API --> MW["CORS + RequestIDMiddleware + Global Error Handler"]
    MW --> R1["v1 Routers (auth, health, forecast, vision, onboarding, profiles, comfort, feedback, destinations)"]
    R1 --> S1["Service Layer (backend/app/services/)"]
    S1 --> ML1["Engine 1: XGBoost FootfallPredictor (src/models/footfall/predict.py)"]
    S1 --> ML2["Engine 2: CSRNet CrowdVisionPredictor (src/models/crowd_vision/predict.py)"]
    S1 --> ML3["Engine 3: Personalization & ComfortEngine (src/personalization/)"]
    S1 --> REPO["Repository Layer (interfaces.py -> postgres/ vs memory.py)"]
    REPO --> DB["SQLite Dev (crowdsense_dev.db) / PostgreSQL 16 (Prod Target)"]
```
**Simple step-by-step explanation:** The React SPA sends authenticated JSON or multipart image requests to FastAPI (`main.py`). Requests pass CORS, request-ID tracing, and validation before entering v1 routers and services. Services call `src/` AI/rule engines (`FootfallPredictor`, `CrowdVisionPredictor`, `PersonalizedComfortEngine`) and persist data through repositories into SQLite (dev) or PostgreSQL (prod). *(Current gap: 3 routers still call `memory.py` instead of `postgres/` adapters.)*

---

### Diagram 2: Dataset Ingestion & Preprocessing (Dublin Footfall)
```mermaid
flowchart LR
    RAW["Raw Yearly CSVs 2023-2025 + Locations Metadata"] --> ING["ingest_dublin.py (Parse, Unify Columns, Melt)"]
    ING --> CLEAN["Sort by location_name + timestamp, Handle Missingness"]
    CLEAN --> PARQ["dublin_footfall_hourly.parquet (1,052,064 rows, 41 channels)"]
    PARQ --> FEAT["footfall_features.py: Calendar + Cyclical + Lags + shift(1) Rolling"]
    FEAT --> SPLIT["create_chronological_splits (Train 2023-24 / Val H1 2025 / Test H2 2025)"]
```
**Simple step-by-step explanation:** Raw annual Smart Dublin CSVs (`115–118` wide columns) are melted into long hourly `(timestamp, location_name, pedestrian_count)` rows and saved as compressed Parquet (`3.29 MB`). `footfall_features.py` generates 17 causal features (`shift(1)` before rolling averages) and splits rows strictly by calendar date so future 2025 peaks never leak into training.

---

### Diagram 3: Footfall Model Training & Runtime Forecasting
```mermaid
flowchart TD
    SPLIT["Chronological Splits"] --> TRAIN["train.py: Persistence, Seasonal Naive, HistGB, XGBoost (h1..h24)"]
    TRAIN --> SELECT["Compare Validation MAE & Compute q10 / q90 Residual Quantiles"]
    SELECT --> TEST["Score Held-Out Test (Jul-Dec 2025 -> MAE 138.28, R2 0.8598 at h1)"]
    TEST --> SAVE["Save footfall_model.joblib (h1) + multi_horizon_metrics.json"]
    SAVE --> SERVE["predict.py: Build 17 Features from recent_counts -> Forecast + q10/q90 CI"]
```
**Simple step-by-step explanation:** `train.py` trains baselines and gradient-boosted candidates across `1h, 3h, 6h, 12h, 24h`, picks the Validation MAE winner (`XGBoost`), computes `q10`/`q90` uncertainty quantiles from validation residuals, evaluates on untouched late-2025 data, and saves `footfall_model.joblib`. At runtime, `FootfallPredictor` converts `recent_counts` + target timestamp into the 17 features and returns count + 80% confidence bounds. *(Current limitation: only `h1` `.joblib` is saved/served today.)*

---

### Diagram 4: CSRNet Crowd Counting Inference
```mermaid
flowchart LR
    UP["Image Upload (POST /vision/estimate)"] --> VAL["CrowdVisionService: Size, MIME, PIL Integrity >= 32x32"]
    VAL --> PRE["Resize 512x512 RGB + ImageNet Normalize"]
    PRE --> VGG["CSRNet Frontend (VGG-16 features[:23] -> 1/8 map)"]
    VGG --> DIL["Backend (6 Dilated Convs dilation=2) + 1x1 Output Layer"]
    DIL --> SUM["torch.sum(density_map) -> Count + Jet Matplotlib Base64 PNG"]
```
**Simple step-by-step explanation:** Uploaded images are validated before decoding pixels, resized to `512x512`, normalized, and passed through VGG-16 + 6 dilated convolutions (`dilation=2`) inside `torch.no_grad()`. The predicted `64x64` density map is summed into an integer count and rendered as a heatmap PNG. *(Prototype disclosure: trained 12 CPU epochs on 4 synthetic calibration images.)*

---

### Diagram 5: User Authentication & Refresh Token Rotation
```mermaid
sequenceDiagram
    participant U as User / React AuthContext
    participant A as FastAPI /auth/*
    participant S as Argon2id + PyJWT
    participant DB as users & refresh_tokens Tables
    U->>A: POST /auth/login (email, password)
    A->>DB: Look up normalized email in users
    DB-->>A: password_hash (Argon2id)
    A->>S: Verify password -> Mint 15m Access JWT + 7d Refresh Token
    A->>DB: Store SHA-256(refresh_token) + jti
    A-->>U: Access JWT + Refresh Token + UserResponse
    U->>A: POST /auth/refresh (on 401 expiry)
    A->>DB: Check SHA-256(refresh_token) not revoked
    Note over A,DB: If already revoked -> REPLAY ATTACK! Revoke all user tokens!
    A->>DB: Mark old token revoked, save new rotated SHA-256 hash
    A-->>U: New Access JWT + New Refresh Token
```
**Simple step-by-step explanation:** Passwords are verified against one-way memory-hard Argon2id hashes. Successful logins return a short-lived `15m` HS256 JWT plus a `7d` refresh token whose SHA-256 hash lives in `refresh_tokens`. On expiry, `/auth/refresh` rotates the token once; reusing any old revoked token triggers replay protection revoking all user sessions.

---

### Diagram 6: Personalized Comfort & Quieter-Time Recommendation
```mermaid
flowchart TD
    Q["Q1-Q6 Onboarding / Manual Edit"] --> PROF["PersonalComfortProfile (6 Sensory Dimensions + Activity Overrides)"]
    FC["Footfall Forecast or Vision Count"] --> GUARD{"Any Crowd Observation Available?"}
    PROF --> GUARD
    GUARD -->|No| INSUF["Return insufficient_data (Score 0, Honest Disclaimer)"]
    GUARD -->|Yes| RULES["PersonalizedComfortEngine: Bucket Intensity + Match Tolerance + Personal Space (-20)"]
    RULES --> RES["Score (0-100) + Status + Explainable Reasons + Unavailable Factors"]
    PROF --> REC["QuieterTimeRecommender: Evaluate Horizons [1,2,3,4,6,8,12] -> Rank Best Window"]
```
**Simple step-by-step explanation:** First, an explicit guard prevents fabricating scores when signals are absent (`insufficient_data`). When signals exist, `PersonalizedComfortEngine` applies activity overrides if present, scores 0–100 against tolerance & buffer rules, discloses missing sensors (noise decibels, physical queue length), and lets `QuieterTimeRecommender` rank calmer upcoming hours.

---

### Diagram 7: Frontend-to-Backend API Request (with Single-Flight 401 Queue)
```mermaid
sequenceDiagram
    participant Page as React Page / TanStack Query
    participant Ax as Axios client.ts Interceptor
    participant FastAPI as FastAPI Protected Endpoint
    Page->>Ax: apiClient.get("/destinations/saved")
    Ax->>Ax: Inject Authorization Bearer access_token
    Ax->>FastAPI: HTTP GET
    FastAPI-->>Ax: 401 Unauthorized (token expired)
    Ax->>FastAPI: POST /auth/refresh (single request, concurrent calls queued in failedQueue)
    FastAPI-->>Ax: 200 OK (new tokens)
    Ax->>Ax: Update localStorage + replay failedQueue
    Ax->>FastAPI: Retry GET with fresh Bearer token
    FastAPI-->>Page: 200 OK JSON data
```
**Simple step-by-step explanation:** `client.ts` injects the access token automatically. If multiple dashboard widgets hit `401` simultaneously when the 15-minute token expires, only **one** `/auth/refresh` call runs while other failed calls pause inside `failedQueue[]` and seamlessly retry with the new token.

---

### Diagram 8: Database Persistence & Dual Dialect Setup
```mermaid
flowchart TD
    CFG["config.py Settings (APP_ENV, DATABASE_URL)"] -->|APP_ENV=production + sqlite| FAIL["Raise ValueError (SQLite Prohibited in Prod)"]
    CFG -->|APP_ENV=development/test| SQLITE["Fallback sqlite:///./crowdsense_dev.db (NullPool + PRAGMA FK=ON)"]
    CFG -->|APP_ENV=production + postgres| PG["PostgreSQL psycopg + QueuePool (pool_size=5)"]
    SQLITE --> ALEMBIC["main.py startup: alembic upgrade head (001_initial_schema.py)"]
    PG --> HEALTH["GET /ready -> check_database_connectivity (SELECT 1)"]
```
**Simple step-by-step explanation:** `Settings` strictly bans SQLite when `APP_ENV=production` while automatically creating and Alembic-migrating local `crowdsense_dev.db` in development so the app starts without PostgreSQL or Docker installed. `/ready` probes real DB health via `SELECT 1`.

---

## PART 13 — Actual Source Code Walkthrough

| File Path | Why It Exists | Key Classes / Functions | Receives -> Returns | Interacts With |
|---|---|---|---|---|
| `src/data/footfall/ingest_dublin.py` | Clean & merge multi-year raw Dublin CSVs | Yearly ingestion & normalization pipeline | Raw CSVs (`2023–2025`) -> `dublin_footfall_hourly.parquet` (`1.05M` rows) | `footfall_features.py`, `train.py` |
| `src/features/footfall_features.py` | Guarantee zero-leakage feature engineering | `build_calendar_features()`, `engineer_time_series_features()`, `create_chronological_splits()` | Hourly DF -> `FEATURE_COLUMNS` (17 features) + chronological splits | `train.py`, `predict.py`, `tests/test_features.py` |
| `src/models/footfall/train.py` | Benchmark candidates & serialize model | `train_multi_horizon_benchmark()` | Parquet -> `footfall_model.joblib` (`h1`), `multi_horizon_metrics.json`, PNG plots | `baselines.py`, `regression_metrics.py`, `footfall_features.py` |
| `src/models/footfall/predict.py` | Serve CPU footfall forecasts + 80% CI | `FootfallPredictor.predict_next_hours()` | `location_name`, `current_timestamp`, `recent_counts`, `horizon_hours` -> dict with forecast + `q10/q90` bounds | `footfall_service.py`, `recommendations.py` |
| `src/data/crowd_vision/density_map.py` | Convert head dot `.mat` coords to density maps | `generate_fixed_gaussian_density_map()`, `generate_knn_adaptive_density_map()` | `(N, 2)` points, `(H, W)` -> `(H, W)` float32 conserved map | `ingest_qnrf.py`, `crowd_vision/train.py` |
| `src/models/crowd_vision/csrnet.py` | PyTorch dilated CNN architecture | `CSRNet(nn.Module)` (`frontend`, `backend`, `output_layer`) | `(B, 3, H, W)` tensor -> `(B, 1, H/8, W/8)` density tensor | `crowd_vision/train.py`, `crowd_vision/predict.py` |
| `src/models/crowd_vision/predict.py` | Run CSRNet CPU inference + heatmap rendering | `CrowdVisionPredictor.predict_image()` | Path/bytes/PIL -> `estimated_people_count`, `density_heatmap_base64` | `crowd_vision_service.py` |
| `src/personalization/profile_schema.py` | Strongly typed user sensory profile | `PersonalComfortProfile` + 6 sensory Enums + `PreferenceSource` | Validated dict/args -> typed Pydantic model | `conversation_manager.py`, `comfort_engine.py`, `profile_repository.py` |
| `src/personalization/conversation_manager.py` | Adaptive Q1–Q6 dialogue & offline NLP | `ConversationManager`, `MockLLMProvider` | User text -> extracted tolerance dimensions & next prompt | `question_strategy.py`, `conversation_service.py` |
| `src/personalization/comfort_engine.py` | Explainable comfort score calculation | `PersonalizedComfortEngine.assess_destination_comfort()` | `PersonalComfortProfile` + forecast/image -> `0–100` match score, status, reasons, disclaimers | `comfort_service.py`, `recommendations.py` |
| `src/personalization/recommendations.py` | Multi-window calmer visit finder | `QuieterTimeRecommender.recommend_alternative_hours()` | Profile, location, timestamp, `recent_counts` -> ranked windows | `FootfallPredictor`, `PersonalizedComfortEngine` |
| `backend/app/main.py` | FastAPI factory, lifecycle & middleware | `create_application()`, `lifespan()`, `init_database_schema()` | HTTP requests -> routed FastAPI ASGI responses | All `api/v1/endpoints/*`, `config.py`, `session.py` |
| `backend/app/core/config.py` | Strict env settings & PG vs SQLite guard | `Settings` (`validate_and_resolve_database_url()`, `masked_database_url`) | `.env` -> validated singleton settings | `session.py`, `security.py`, `main.py` |
| `backend/app/core/security.py` | Password hashing & JWT Bearer validation | `hash_password()`, `verify_password()`, `create_access_token()`, `require_authenticated_user()`, `verify_user_ownership()` | Credentials / Bearer header -> `AuthenticatedUser` or `401/403` | `auth_service.py`, `endpoints/*` |
| `backend/app/database/session.py` | SQLAlchemy 2.0 Engine & pool setup | `get_engine()`, `get_session_maker()`, `check_database_connectivity()` | `DATABASE_URL` -> pooled `Engine` / health check | `dependencies.py`, `health.py` |
| `backend/app/repositories/postgres/profile_repository.py` | ORM <-> Pydantic profile adapter | `PostgresProfileRepository.get()`, `.save()` *(has `MODERATE_WAIT` bug on L69)* | `user_id` / `PersonalComfortProfile` <-> `user_profiles` row | `UserProfileModel` |
| `frontend/src/services/client.ts` | Shared HTTP client & 401 refresh queue | `apiClient`, request/response interceptors, `processQueue()` | API call -> JSON data or refreshed retry | `auth.api.ts` & all `*.api.ts` |
| `frontend/src/context/AuthContext.tsx` | Global auth state & token persistence | `AuthProvider`, `useAuth()`, `login()`, `register()`, `logout()` | Auth forms / mount -> `user`, `isAuthenticated` | `AppRoutes.tsx`, `ProtectedRoute` |
| `frontend/src/components/charts/ForecastChart.tsx` | Visualize forecast & uncertainty band | `ForecastChart` *(currently synthesizes `T-3h..T-1h` ratios)* | `ForecastResponse` -> Recharts `ComposedChart` | `DestinationDetailPage.tsx` |
| `frontend/src/pages/vision/CrowdVisionPage.tsx` | Upload photo & show density heatmap | `CrowdVisionPage` *(has JSON key & double-prefix bugs)* | `File` -> `visionApi.estimateCrowd()` UI cards | `vision.api.ts` |


---

## PART 14 — Project-Specific Interview Question Bank (125 Q&As Across 23 Topics)

### 1. Project Introduction (Q1–Q5)
- **Q1: What is CrowdSense AI in one sentence?**  
  *A:* It is a personalized crowd intelligence assistant that combines Smart Dublin footfall forecasting, prototype CSRNet image counting, and user sensory preferences to recommend comfortable places and quieter times to visit.
- **Q2: What problem does CrowdSense solve that Google Maps "Popular Times" does not?**  
  *A:* Generic busyness tools give one label for everyone, ignoring individual comfort boundaries—a bustling street may suit someone who loves lively places (`95` match score) while stressing someone who needs peaceful spaces (`25` score).
- **Q3: Who are your primary users?**  
  *A:* Crowd-sensitive or neurodivergent visitors, commuters planning calmer trips, tourists choosing quieter hours, and users wanting transparent reasoning before going out.
- **Q4: How do the three intelligence modules work together?**  
  *A:* XGBoost forecasts street footfall (`pedestrians/hr`), CSRNet estimates visible head count from an optional photo, and `PersonalizedComfortEngine` scores both against the user's 6-dimension `PersonalComfortProfile`.
- **Q5: Does CrowdSense monitor live real-time cameras or sensors today?**  
  *A:* Honestly, no—our footfall data covers historical 2023–2025 municipal records, and image counting works on user-uploaded photos rather than live CCTV streams.

### 2. Dataset (Q6–Q10)
- **Q6: What dataset did you use for footfall forecasting and where did it come from?**  
  *A:* I used the Smart Dublin / Dublin City Council pedestrian footfall counters from Ireland's `data.gov.ie` portal under a CC-BY 4.0 open license, spanning `2023`, `2024`, and `2025`.
- **Q7: How big is the processed footfall dataset?**  
  *A:* `dublin_footfall_hourly.parquet` has `1,052,064` hourly rows across `41` counter locations, paired with `dublin_counter_locations.csv` (`34` location metadata rows).
- **Q8: Why is the column count `41` while `dublin_counter_locations.csv` has `34` rows?**  
  *A:* Between 2023 and 2025, several physical sensors were renamed in the yearly CSVs (for example when a counter went offline or returned to the supplier), producing `41` standardized channel series across the 3-year melt.
- **Q9: What computer vision dataset is CrowdSense designed around, and what is actually on disk?**  
  *A:* The CV design targets the UCF-QNRF crowd-counting benchmark (`1,535` high-density annotated photos), though locally I only keep a small `sample_qnrf/` subset (`4` training, `2` test `.mat` images) because full UCF-QNRF (`4.55 GB`) hasn't been downloaded for GPU training yet.
- **Q10: Did you leave open-data licensing intact?**  
  *A:* Yes—Smart Dublin attribution (*CC-BY 4.0*) is documented in `data/README.md` and `README.md`, and I have not pushed restricted raw/benchmark datasets into Git.

### 3. Python (Q11–Q15)
- **Q11: Why build both ML and backend in Python?**  
  *A:* Python gives me `pandas`/`xgboost`/`torch` for modeling and `FastAPI`/`SQLAlchemy`/`pydantic` for the API in one shared codebase (`src/` imported directly by `backend/`), avoiding multi-language glue overhead.
- **Q12: Why separate `src/` and `backend/` into two top-level Python packages?**  
  *A:* Keeping ingestion, feature engineering, training, CSRNet, and comfort rules inside `src/` ensures researchers can run training scripts and unit tests (`tests/`) without ever starting FastAPI or touching HTTP code.
- **Q13: How do type hints actually help in CrowdSense?**  
  *A:* Beyond editor safety, FastAPI and Pydantic v2 read Python type annotations (`horizon_hours: int`, `list[float]`) at runtime to enforce schema validation and auto-generate Swagger docs.
- **Q14: Why are our CPU ML routes standard `def` instead of `async def` in FastAPI?**  
  *A:* Calling blocking CPU work like `xgb.predict()` or `torch` inside an `async def` route freezes the asyncio event loop; using synchronous `def` tells FastAPI to execute it safely in an AnyIO worker threadpool.
- **Q15: What dependency packaging bug exists right now in `requirements.txt`?**  
  *A:* During my audit I found `requirements.txt` missed `argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, and `ruff`, which are installed in my local Python 3.12.4 environment and must be pinned before sharing on GitHub.

### 4. Data Preprocessing (Q16–Q21)
- **Q16: Why did you convert raw CSVs into Apache Parquet (`dublin_footfall_hourly.parquet`)?**  
  *A:* Parquet stores columns compactly in binary (`3.29 MB` vs `~8.7 MB` raw CSVs), preserves exact `datetime64` and numeric types, and loads far faster in `train.py` and `ingest_dublin.py`.
- **Q17: How did `ingest_dublin.py` handle wide multi-year CSVs (`115–118` columns)?**  
  *A:* Each yearly sheet has a `Time` column plus total/IN/OUT columns per street; ingestion filters primary location totals, melts wide columns into long `(timestamp, location_name, pedestrian_count)` format, deduplicates, and sorts chronologically.
- **Q18: Why sort strictly by `["location_name", "timestamp"]` before computing features?**  
  *A:* `shift(1)` and `.rolling(24)` assume neighboring rows belong to consecutive hours of the **same** street. Without sorting and `groupby("location_name")`, Aston Quay's midnight would bleed into Grafton Street's 1 AM!
- **Q19: Why do `lag_168h` and `rolling_std_24h` create missing (`NaN`) rows at the start?**  
  *A:* The first week (`168` hours) of each sensor has no row from 7 days earlier. `create_chronological_splits()` drops rows containing `NaN` in `FEATURE_COLUMNS + [target_col]` cleanly instead of guessing fake startup history.
- **Q20: Why didn't you forward-fill every missing sensor outage across months?**  
  *A:* Freezing a dead sensor's last count for weeks teaches the model flat horizontal lies; requiring `min_periods=3` / `12` and dropping incomplete feature windows preserves honest signals.
- **Q21: Why use NumPy vectorization in `build_calendar_features()`?**  
  *A:* Vectorized `np.sin` and `np.cos` execute in compiled C over `1.05M` timestamps in milliseconds rather than slow row-by-row Python loops.

### 5. Machine Learning (Q22–Q27)
- **Q22: Why is footfall prediction framed as regression rather than classification?**  
  *A:* Pedestrian count is a continuous non-negative quantity (`0` to several thousand/hour). Predicting an exact volume keeps precision for both forecast charts and confidence intervals (`q10/q90`), then `comfort_engine.py` converts counts to comfort tiers cleanly.
- **Q23: Why couldn't we use standard 5-fold random K-Fold cross-validation here?**  
  *A:* Random shuffling mixes future hours (`Jul 2025`) into training while validating on earlier months (`May 2025`), letting tomorrow's crowd patterns leak backward into yesterday's model.
- **Q24: Explain your exact Train / Validation / Test split.**  
  *A:* In `create_chronological_splits()`, **Train** = `2023–2024` (`454,703` rows at `h1`), **Validation** = `Jan–Jun 2025` (`99,214` rows, used to pick XGBoost vs HistGradientBoosting and calibrate `q10/q90`), and **Test** = `Jul–Dec 2025` (`85,989` rows, untouched final benchmark).
- **Q25: Why compute validation residual quantiles (`q10`, `q90`) instead of returning one single number?**  
  *A:* Point predictions alone hide uncertainty during unpredictable peaks. Taking the 10th (`-248.38`) and 90th (`+232.21`) percentiles of validation residuals (`y_val - y_hat_val`) gives an empirical 80% uncertainty band without assuming symmetric Gaussian errors.
- **Q26: Why wasn't `legacy/models/comfort_model_improved.pkl` used in the modern platform?**  
  *A:* That was an early `7.65 MB` pickle experiment on small synthetic comfort data; we archived it in `legacy/` because `pickle` poses deserialization risks and real Dublin footfall forecasting + transparent rules give far stronger, explainable engineering.
- **Q27: How do you prevent negative count predictions in regression?**  
  *A:* Tree ensembles can occasionally output `-3.2` late at night; `predict.py` clamps both the point prediction and `ci_low/ci_high` with `max(0.0, round(..., 1))`.

### 6. XGBoost (Q28–Q33)
- **Q28: How does XGBoost learn compared to Random Forest?**  
  *A:* Random Forest grows independent trees in parallel and averages them (reducing variance). XGBoost grows shallow trees (`max_depth=6`) **sequentially**, where each tree fits the residual errors left by previous trees, using gradient descent + L1/L2 leaf regularization.
- **Q29: Which exact hyperparameters did you use in `src/models/footfall/train.py`?**  
  *A:* `XGBRegressor(n_estimators=150, max_depth=6, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1)`, competing against `HistGradientBoostingRegressor`.
- **Q30: Why set `subsample=0.8` and `colsample_bytree=0.8`?**  
  *A:* Each tree sees 80% of training rows and 80% of features, preventing all trees from copying one dominant lag (`lag_1h`) and reducing overfitting.
- **Q31: Why does `train.py` also include `HistGradientBoostingRegressor`?**  
  *A:* Benchmarking two gradient-boosted implementations on the exact same Validation MAE guarantees we select the stronger model objectively rather than trusting defaults blindly.
- **Q32: What are the top limitations of tree models like XGBoost on time series?**  
  *A:* Trees cannot extrapolate linearly beyond seen historical maximums (e.g., an unprecedented city-wide parade double 2023–2025 peaks), and our current `FEATURE_COLUMNS` omits `location_name` identity & weather/holidays.
- **Q33: How is the trained model loaded at API runtime?**  
  *A:* `FootfallPredictor.__init__` loads `artifacts/footfall/footfall_model.joblib` once via `ModelRegistry` so FastAPI avoids disk reloads per HTTP request.

### 7. Forecasting & Features (Q34–Q39)
- **Q34: Walk through all 17 features in `FEATURE_COLUMNS`.**  
  *A:* `4` raw calendar (`hour`, `day_of_week`, `month`, `is_weekend`), `6` cyclical encodings (`hour_sin/cos`, `day_sin/cos`, `month_sin/cos`), `4` past lags (`lag_1h`, `lag_2h`, `lag_24h`, `lag_168h`), and `3` shifted rolling stats (`rolling_mean_6h`, `rolling_mean_24h`, `rolling_std_24h`).
- **Q35: Why encode `hour` with both `sin` and `cos` instead of just `0–23`?**  
  *A:* Numerically `23` and `0` look farthest apart, even though `23:00` and `00:00` are 1 hour apart. Mapping `hour` onto the 2D unit circle keeps midnight smooth; keeping both `sin` AND `cos` avoids ambiguity between pairs like `6 AM` and `6 PM` having the same sine value.
- **Q36: Why did you include `lag_168h` specifically?**  
  *A:* `168 = 24 * 7` captures the **exact same weekday and hour one week earlier**, strongly modeling recurring patterns like Friday lunchtime or Saturday shopping.
- **Q37: How did `shift(1)` stop data leakage inside `rolling_mean_24h`?**  
  *A:* `shifted = grouped.shift(1)` pushes current hour `t` out of the window first, so `.rolling(24)` averages `[t-24 .. t-1]` only.
- **Q38: Explain the multi-horizon bug you discovered during your audit.**  
  *A:* `train.py` trains and evaluates all 5 horizons (`1h, 3h, 6h, 12h, 24h`) cleanly in `multi_horizon_metrics.json`, **but line 133 only saves `footfall_model.joblib` for `target_h1`**, so `predict.py` currently serves the `1h` model + quantiles for `3h–24h` calls too.
- **Q39: Why is `24h` test MAE (`172.39`) actually lower than `12h` test MAE (`192.02`)?**  
  *A:* Predicting `+24h` lands on the identical daytime/nighttime rhythm via `lag_24h` and `lag_168h`, whereas `+12h` crosses between peak daytime hours and quiet late nights.

### 8. Evaluation Metrics (Q40–Q45)
- **Q40: Why did XGBoost beat Persistence (`138.28` vs `150.53` MAE) and why does that matter?**  
  *A:* Persistence just predicts "next hour equals this hour." Beating it across held-out `Jul–Dec 2025` proves our calendar, cyclical, and weekly lag features add genuine predictive value over naive heuristics.
- **Q41: Why is `1h` RMSE (`327.83`) more than double `1h` MAE (`138.28`)?**  
  *A:* RMSE squares errors before averaging, so a small fraction of large crowd spikes (concerts, holidays, sudden weather shifts) disproportionately pulls RMSE upward.
- **Q42: Why was `1h` MAPE `353.79%` while WAPE was `24.33%`?**  
  *A:* Dublin sensors record `0` or near-`0` counts at 3–4 AM. Dividing `|pred - actual| / actual` by tiny counts blows up MAPE; **WAPE** divides sum of all errors by sum of all pedestrians (`24.33%`), staying well-behaved around zero.
- **Q43: Why did one location (`Henry Street/Coles Lane/Dunnes`) get a massive negative `R²` (`-391.6`) despite MAE `16.43`?**  
  *A:* On near-dead or extremely low-variance sensors, `sum((y - mean)^2)` is tiny, so small error variance relative to tiny ground-truth variance turns $1 - \text{SSE}/\text{SST}$ strongly negative!
- **Q44: Which split should you report as your final generalization metric: train, val, or test?**  
  *A:* Always the **held-out test split** (`Jul–Dec 2025`), because validation (`Jan–Jun 2025`) helped select XGBoost and compute residual quantiles.
- **Q45: What does WAPE `24.33%` mean in plain English?**  
  *A:* Across `85,989` unseen test hours across all 41 corridors, total absolute error equals roughly `24.3%` of total actual pedestrian volume.

### 9. Computer Vision (Q46–Q50)
- **Q46: Why can't we simply run YOLOv8 to count dense plaza crowds?**  
  *A:* Dense crowd scenes suffer severe occlusion and tiny head sizes (just a few pixels); YOLO misses overlapping heads or suppresses boxes via NMS, while density-map regression counts spatial head distribution directly.
- **Q47: What shape goes into `CrowdVisionPredictor.predict_image` and what comes out?**  
  *A:* Input RGB image is resized to `(512, 512)` -> normalized tensor `(1, 3, 512, 512)` -> `CSRNet` outputs `(1, 1, 64, 64)` density map (`1/8` resolution).
- **Q48: Why apply ImageNet normalization (`mean=[0.485, 0.456, 0.406]`) to uploaded photos?**  
  *A:* Because `CSRNet`'s frontend uses VGG-16 convolutional filters pretrained on ImageNet (`load_pretrained_vgg=True` in `train.py`), matching that pixel scale keeps activations stable.
- **Q49: What safety checks run before PyTorch touches an uploaded image?**  
  *A:* `CrowdVisionService.estimate_from_bytes()` rejects empty files, payloads over `MAX_UPLOAD_SIZE_BYTES`, disallowed extensions/MIME types, corrupt PIL streams (`img.verify()`), and images smaller than `32x32`.
- **Q50: Why do we wrap inference in `torch.no_grad()` and `.eval()`?**  
  *A:* `.eval()` fixes inference behavior (BatchNorm/Dropout if present), and `torch.no_grad()` disables gradient graph tracking—cutting RAM usage and speeding up CPU prediction.

### 10. CNN & CSRNet (Q51–Q56)
- **Q51: Explain the two halves of `CSRNet` in `csrnet.py`.**  
  *A:* The **frontend** (`features[:23]` of VGG-16) extracts visual features down to $1/8$ spatial resolution (`512` channels). The **backend** runs 6 `3x3` dilated convolutions (`dilation=2`, `padding=2`) stepping channels `512->256->128->64` before a `1x1` conv outputs the `1`-channel density map.
- **Q52: Why use dilated convolutions (`dilation=2`) instead of more MaxPool layers?**  
  *A:* More pooling would shrink the spatial map too far (`1/16`, `1/32`), blurring small heads together; dilation spreads the kernel gaps to widen the receptive field **while preserving $1/8$ map resolution** and parameter count.
- **Q53: How do head dot annotations become ground-truth density maps?**  
  *A:* `density_map.py` places `1.0` at each `(x, y)` head dot and blurs with a 2D Gaussian kernel—either fixed (`sigma=15.0`) or KNN geometry-adaptive (`sigma_i = clip(0.3 * mean_dist_3nn, 4, 25)`)—preserving total sum $\approx N$.
- **Q54: Why does integrating (summing) the predicted density map give people count?**  
  *A:* By construction, each person's Gaussian kernel integrates to `1.0` (**count conservation**), so summing every pixel across the 2D density grid recovers the total number of heads.
- **Q55: Why did `predict_image` output `8` on `Test/img_0001.jpg` when ground truth is `64`?**  
  *A:* Because `csrnet_checkpoint.pth` (`186.16 MB`) was only trained as a **calibration prototype** (`12` CPU epochs on `4` synthetic images -> `MAE 55.9`), NOT full GPU training on the `1,535`-image UCF-QNRF benchmark.
- **Q56: How would you make the CV engine production-grade?**  
  *A:* Download the full UCF-QNRF dataset, train CSRNet on GPU using MSE density loss + proper train/val/test evaluation, calibrate scaling, and fix the `CrowdVisionPage.tsx` field-name & double-prefix bugs.

### 11. Personalization (Q57–Q62)
- **Q57: What are the 6 preference dimensions inside `PersonalComfortProfile`?**  
  *A:* `overall_crowd_tolerance`, `personal_space_preference`, `noise_tolerance`, `queue_tolerance`, `preferred_environment`, and `preferred_visit_times`, plus `activity_tolerances`, `preference_sources`, and `unknown_fields`.
- **Q58: How can one user have different tolerances for a café vs a concert?**  
  *A:* `PersonalizedComfortEngine` checks `activity_type.lower() in user_profile.activity_tolerances` first (line 80) before falling back to `overall_crowd_tolerance`.
- **Q59: Walk through the `0–100` comfort scoring bands in `comfort_engine.py`.**  
  *A:* Forecasts bucket into `low (<500)`, `moderate (<1500)`, `high (<3500)`, `very_high (>=3500)`; visual counts bucket `<20 / <60 / <140 / >=140`. Matching a user's tolerance produces deterministic base scores from `25` (`peaceful_only` vs `high` -> `may_exceed_preference`) up to `95` (`likely_comfortable`), subtracting `20` (floored at `20`) if `personal_space_preference == NEEDS_LARGE_BUFFER` during dense crowds.
- **Q60: What happens when neither forecast, image count, nor recent observation is passed to `/comfort/assess`?**  
  *A:* `comfort_engine.py` (line 58) explicitly refuses to guess: it returns `status = insufficient_data`, `preference_match_score = 0`, and lists unavailable factors transparently.
- **Q61: What does `MockLLMProvider` actually do?**  
  *A:* It is a deterministic keyword parser (`conversation_manager.py`) mapping phrases like `"quiet"` or `"avoid waiting"` from `Q1–Q6` into structured `PersonalComfortProfile` enums offline without external API keys.
- **Q62: How does `QuieterTimeRecommender` combine ML and rules?**  
  *A:* It queries `FootfallPredictor` across horizons `[1, 2, 3, 4, 6, 8, 12]`, passes each prediction to `PersonalizedComfortEngine.assess_destination_comfort()`, and sorts windows by `(-match_score, forecasted_count)`.

### 12. FastAPI (Q63–Q67)
- **Q63: Trace what happens inside `create_application()` in `backend/app/main.py`.**  
  *A:* It initializes `FastAPI` with `lifespan` (runs SQLite auto-migration on dev startup and closes engines on shutdown), registers global exception handlers, adds `RequestIDMiddleware` and `CORSMiddleware`, mounts `/health`, `/ready`, `/`, and mounts 9 v1 routers under `/api/v1`.
- **Q64: Why separate Pydantic schemas (`backend/app/schemas/`) from SQLAlchemy ORM models (`models/`)?**  
  *A:* ORM models mirror database columns (including sensitive fields like `password_hash`), whereas Pydantic schemas define exact public API contracts and enforce request validation automatically.
- **Q65: What is the difference between `/health` and `/ready`?**  
  *A:* `/health` confirms the FastAPI process is alive (`liveness`); `/ready` calls `check_database_connectivity()` to execute `SELECT 1` and verify DB responsiveness (`readiness`, returning `503` if DB fails).
- **Q66: How does `RequestIDMiddleware` help debugging?**  
  *A:* It tags every incoming request/response with a unique `X-Request-ID` header so frontend network errors, error JSON envelopes, and backend logs correlate cleanly.
- **Q67: Why does `TestClient` behave differently inside restricted Windows sandboxes?**  
  *A:* Starlette's `TestClient` uses `anyio.from_thread.start_blocking_portal` with local socket pairs (`socketpair`), which restricted sandboxes can block; running `pytest` in normal local Python passed `105/105` on Dec 4.

### 13. REST APIs (Q68–Q72)
- **Q68: How many API routes exist and how are they grouped?**  
  *A:* 37 total routes (34 under `/api/v1/*` across 9 routers + `/`, `/health`, `/ready`).
- **Q69: Why return `422` vs `401` vs `403` vs `503`?**  
  *A:* `422` = invalid schema/fields (e.g., bad timestamp or empty `recent_counts`), `401` = missing/expired/invalid JWT, `403` = valid JWT accessing another user's resource (`verify_user_ownership()`), `503` = database unavailable on `/ready`.
- **Q70: What breaks if frontend and backend schemas drift?**  
  *A:* Even with healthy `200` backend tests, UI pages break—in CrowdSense, `CrowdVisionPage.tsx` reads `estimated_head_count` instead of `estimated_people_count`, and `HistoryPage` omits `visit_timestamp` triggering `422`.
- **Q71: Why use multipart `FormData` for `/vision/estimate` instead of JSON?**  
  *A:* Uploading raw binary image files (`multipart/form-data`) avoids inflating file size ~33% with Base64 encoding on upload and streams cleanly into `CrowdVisionService.estimate_from_bytes()`.
- **Q72: Why wrap errors in a standardized envelope (`middleware/error_handling.py`)?**  
  *A:* React `client.ts` and users always receive consistent structured `{error, message, request_id}` payloads rather than random HTML 500 tracebacks or leaked SQL internals.

### 14. Authentication & Security (Q73–Q79)
- **Q73: Explain why Argon2id (`time_cost=3, memory_cost=65536`) beats SHA-256 or plain bcrypt.**  
  *A:* Argon2id is memory-hard (`64 MB` per hash) and configurable across time & threads, defeating massively parallel GPU cracking farms while automatically embedding random 16-byte salts.
- **Q74: Why use both a `15m` Access JWT and a `7d` Refresh Token?**  
  *A:* Short-lived stateless access tokens minimize exposure if intercepted and avoid DB lookups on every read, while revocable refresh tokens keep users logged in across sessions safely.
- **Q75: How do you protect refresh tokens in the database and stop replay attacks?**  
  *A:* Raw refresh tokens are hashed with `SHA-256` (`hash_token()`) before saving to `refresh_tokens`. Each `/auth/refresh` rotates to a new token and links `replaced_by_jti`; reusing an already-revoked token detects theft and revokes **all** sessions for that user.
- **Q76: Is our JWT encrypted?**  
  *A:* **No—it is signed (`HS256`), not encrypted.** Anyone decoding base64url can read claims (`sub`, `email`, `role`), so we never store passwords or secrets inside tokens; tampering breaks HMAC signature verification.
- **Q77: What does `verify_user_ownership()` protect against?**  
  *A:* IDOR (Insecure Direct Object Reference)—User A guessing User B's UUID in URL paths gets `403 Forbidden` when `current_user.is_authenticated` is true.
- **Q78: What are the three concrete security gaps you plan to fix before production?**  
  *A:* `(1)` Reject default `JWT_SECRET_KEY` when `APP_ENV=production`, `(2)` switch non-auth protected endpoints from `get_current_active_user` (allows `dev_user` fallback) to `require_authenticated_user`, `(3)` implement real masking inside `SecurityRedactingFormatter` + rate limiting/headers.
- **Q79: Are tokens stored in `HttpOnly` cookies or `localStorage` right now?**  
  *A:* Currently `AuthContext.tsx` & `client.ts` store JWTs in `localStorage` (`crowdsense_access_token`), which makes dev CORS simple but exposes tokens to XSS—moving refresh tokens to `HttpOnly; Secure; SameSite` cookies is a key hardening upgrade.

### 15. Database (Q80–Q85)
- **Q80: List all 8 ORM tables and how they connect.**  
  *A:* `users` sits at the root with cascading (`all, delete-orphan`) foreign keys to `user_profiles` (`1:1`), `refresh_tokens`, `conversations` (-> `conversation_messages`), `visit_feedback`, `saved_destinations`, and `comfort_assessments` (`1:N`).
- **Q81: Why keep both SQLite and PostgreSQL support?**  
  *A:* SQLite (`crowdsense_dev.db`) enables zero-config local runs and fast isolated `pytest`, while PostgreSQL 16 is configured (`QueuePool`, `psycopg`, prod SQLite rejection in `config.py`) for real multi-user production concurrency.
- **Q82: How do SQLite foreign key cascades get enforced?**  
  *A:* SQLite disables foreign-key cascades by default! In `session.py` (line 63), an `@event.listens_for(engine, "connect")` hook executes `PRAGMA foreign_keys=ON` on every connection.
- **Q83: Why use `NullPool` for SQLite and `QueuePool` (`pool_size=5, pool_pre_ping=True`) for PostgreSQL?**  
  *A:* SQLite is single-file where pooling causes lock contention, whereas PostgreSQL benefits from persistent pooled TCP connections verified with `pool_pre_ping=True` before use.
- **Q84: Why hasn't PostgreSQL been marked "verified" in your reports?**  
  *A:* Because Docker Desktop isn't installed locally and port `5432` returned `PermissionError [WinError 10013]`, leaving `verify_postgresql_live.py` `BLOCKED`—I never claim DB parity until live Postgres tests actually pass.
- **Q85: Which endpoints currently still fail across server restarts and why?**  
  *A:* `onboarding`, `profiles`, and `feedback` endpoints still call singleton `InMemory*Repository` (`memory.py`) instead of injecting `get_db_session()` + `Postgres*Repository`, plus `PostgresProfileRepository:69` has a `QueueTolerance.MODERATE_WAIT` typo.

### 16. SQLAlchemy & Alembic (Q86–Q90)
- **Q86: Why use SQLAlchemy 2.0 `Mapped[...]` syntax?**  
  *A:* Declarative `Mapped` + `mapped_column` catches nullable/type mismatches statically while translating cleanly between SQLite and PostgreSQL (`Uuid(as_uuid=True)`).
- **Q87: What does Alembic do that `Base.metadata.create_all()` cannot?**  
  *A:* `create_all()` only creates missing tables—it cannot safely alter columns (`ADD COLUMN` / `ALTER TYPE`) on an existing populated database without dropping user data; Alembic (`001_initial_schema.py`) versions every schema migration step.
- **Q88: Why did we enable batch mode / `render_as_batch` for SQLite in Alembic?**  
  *A:* SQLite lacks full `ALTER TABLE` support, so batch migrations copy-and-swap tables cleanly to match PostgreSQL behavior.
- **Q89: How does `UserProfileModel` differ slightly from `PersonalComfortProfile` today?**  
  *A:* `PersonalComfortProfile` includes `optional_max_crowd_threshold: int | None`, which is not yet a column in `UserProfileModel` / `001_initial_schema.py` (needs migration `002`).
- **Q90: Explain `get_db_session()` transaction handling.**  
  *A:* A FastAPI generator dependency yields a `Session`, commits cleanly if the endpoint succeeds, rolls back immediately on any exception so partial writes never stick, and closes the session in `finally`.

### 17. React (Q91–Q96)
- **Q91: How are the 12 frontend pages organized?**  
  *A:* 3 public (`LandingPage`, `LoginPage`, `RegisterPage`) and 9 protected inside `DashboardLayout` (`PersonalizedDashboardPage`, `ConversationalOnboardingPage`, `DestinationExplorerPage`, `DestinationDetailPage`, `ComfortAssessmentPage`, `CrowdVisionPage`, `ProfileManagementPage`, `HistoryPage`, `SettingsPage`).
- **Q92: How does `ProtectedRoute` work alongside `AuthContext`?**  
  *A:* On mount `AuthProvider` verifies `crowdsense_access_token` via `authApi.getMe()`; `ProtectedRoute` blocks private screens until `isLoading` clears and redirects unauthenticated users to `/login`.
- **Q93: Explain the single-flight `401` refresh queue in `frontend/src/services/client.ts`.**  
  *A:* If 3 API calls hit `401` at once, `isRefreshing` ensures only **one** `POST /auth/refresh` runs while the other 2 wait inside `failedQueue[]`; once refreshed, `processQueue(null, newToken)` replays all 3 with the updated Bearer token.
- **Q94: Why use TanStack Query instead of plain `useEffect` + `fetch` everywhere?**  
  *A:* It handles caching, background refetching, deduplicated loading/error flags, and mutation invalidations cleanly instead of manually tracking loading booleans per component.
- **Q95: What is Mock Mode (`MockModeContext.tsx`) and why was it a double-edged sword?**  
  *A:* Mock Mode lets reviewers preview all UI screens without a backend, **but** building pages against `mockData.ts` masked 6 real DTO/enum mismatches when switching `VITE_ENABLE_MOCK_MODE=false`.
- **Q96: What synthetic shortcut in `ForecastChart.tsx` must be cleaned up?**  
  *A:* Lines 34–52 fabricate `T-3h`, `T-2h`, `T-1h` actual line values as `baseCount * 0.72 / 0.85 / 0.94` instead of plotting real historical readings, and `DestinationDetailPage` submits hardcoded `recent_counts`.

### 18. TypeScript (Q97–Q101)
- **Q97: Why use TypeScript with `strict` mode over plain JavaScript?**  
  *A:* Strict TypeScript catches missing props, null/undefined dereferences, and mismatched union types at compile time (`tsc --noEmit` -> 0 errors on `tsconfig.app.json`) before users hit browser crashes.
- **Q98: If TypeScript catches type bugs, how did 6 API contract mismatches still happen?**  
  *A:* TypeScript checks **internal** consistency against `frontend/src/types/*.ts`, not live backend runtime JSON! Because frontend types were written from `mockData.ts` instead of generated from `/openapi.json`, TS saw zero errors while runtime keys mismatched.
- **Q99: How would you prevent future frontend/backend schema drift automatically?**  
  *A:* Generate TypeScript interfaces directly from FastAPI's `/openapi.json` schema (`openapi-typescript`) or add Playwright contract integration tests running against real FastAPI.
- **Q100: Explain what `InternalAxiosRequestConfig & { _retry?: boolean }` does in `client.ts`.**  
  *A:* An intersection type safely extends Axios's config object with an optional `_retry` flag so a failing refresh never loops infinitely on `401`.
- **Q101: Why exclude `src/tests` from `tsconfig.app.json`?**  
  *A:* Production bundles (`vite build`) shouldn't ship Vitest globals or test mocks; `vitest.config.ts` compiles test suites separately.

### 19. Testing (Q102–Q107)
- **Q102: What automated test suites exist and what did they actually cover?**  
  *A:* Dec 4 full-tree baseline passed **105/105 `pytest`** (`24` in `tests/` for data/leakage/personalization/vision + `81` across `backend/tests/` using SQLite & mocked ML) and **11/11 `vitest`** (`Badge`, `Button`, `ComfortGauge`, `client.ts`).
- **Q103: What happened in `pytest tests/` during the Dec 5 audit before file recovery?**  
  *A:* `20/24` passed and `4` failed strictly because `.parquet`/`.joblib` had been deleted on disk (now recovered from `a6c735b`, pending re-run verification).
- **Q104: Why mock `FootfallPredictor` and `CrowdVisionPredictor` inside `backend/tests/conftest.py`?**  
  *A:* Loading a `186 MB` PyTorch CNN and running XGBoost for every HTTP route test makes CI slow and couples API behavior tests to weights; ML logic is tested separately in `tests/`.
- **Q105: What major testing gap remains in CrowdSense AI today?**  
  *A:* Zero React page-level tests, zero live Playwright browser E2E tests (`VITE_ENABLE_MOCK_MODE=false`), and **`BLOCKED`** live PostgreSQL 16 integration (`verify_postgresql_live.py`).
- **Q106: Why did Ruff and Oxlint both pass on full code?**  
  *A:* Ruff (`python -m ruff check src/ backend/ tests/`) enforces PEP 8/bugbear/security Python rules cleanly (`0` errors), and Oxlint passed frontend static analysis (`0` errors, `5` React hook/export warnings).
- **Q107: Never lie rule — how do you summarize testing honestly in an interview?**  
  *A:* Quote exact scope: *"105 backend/ML tests passed against SQLite + mocked predictors, 11 frontend component/client tests passed, and live PostgreSQL + Playwright E2E tests remain on my completion roadmap."*

### 20. Git & Deployment (Q108–Q113)
- **Q108: Why shouldn't `csrnet_checkpoint.pth` (`186.16 MB`), `crowdsense_dev.db`, or `.env` be pushed to GitHub?**  
  *A:* GitHub rejects individual files over **100 MB** (`186.16 MB` `.pth`), committing local `.db` causes constant binary conflicts/dirty history, and `.env` risks leaking secrets.
- **Q109: Explain how you safely recovered the 149 deleted files without overwriting `README.md`.**  
  *A:* Instead of destructive `git reset --hard` or `git restore .`, I verified branch `main`, `HEAD=a6c735b`, and `0` staged changes, cleared the stale 0-byte `.git/index.lock` from the `10:28` crash, and ran `git restore --source=a6c735b --worktree --pathspec-from-file=...` targeting strictly the `149` deleted paths.
- **Q110: What is the difference between `.env.example` and `.env`?**  
  *A:* `.env.example` is committed to Git with safe placeholders showing required variable names; `.env` holds actual local secrets/flags and stays gitignored.
- **Q111: Is CrowdSense deployed with Docker or GitHub Actions CI today?**  
  *A:* Not yet—only `docker-compose.yml` for a local PostgreSQL 16 service exists today. `backend/Dockerfile`, `frontend/Dockerfile`, `.github/workflows/ci.yml`, and live cloud hosting remain to be built.
- **Q112: Why does `.gitignore` need cleanup before pushing to GitHub?**  
  *A:* Lines `79–122` in the restored `.gitignore` duplicate earlier rules, `LICENSE` isn't created yet, and two remotes (`origin` vs `crowdsense-ai`) point to separate commit histories (`88f7c58` vs `f443deb` vs local `a6c735b`).
- **Q113: How would you share the `186 MB` CSRNet weights cleanly on GitHub?**  
  *A:* Keep it gitignored from source history and attach it as a **GitHub Release** asset (or Git LFS / download script) referenced in `README.md`.

### 21. Challenges (Q114–Q117)
- **Q114: What was the hardest technical challenge in the footfall data?**  
  *A:* Reconciling 3 years of raw municipal CSVs with noisy renamed column strings, leap-year row differences (`8,784` in 2024 vs `8,760`), zero-count 3 AM inflation in MAPE, and keeping lag/rolling windows leak-free across 41 corridors.
- **Q115: What challenge did building Mock Mode create in frontend integration?**  
  *A:* It decoupled UI speed from backend stability early on—allowing 12 pages to look finished while introducing 6 silent field/enum mismatches against real Pydantic schemas.
- **Q116: What local environment challenge blocked PostgreSQL verification?**  
  *A:* Developing on Windows without Docker Desktop or an installed PostgreSQL service blocked live `verify_postgresql_live.py`, which motivated building explicit dual-mode SQLite auto-migration (`APP_ENV=development`) + strict prod PostgreSQL enforcement (`APP_ENV=production`).
- **Q117: What hardware limitation shaped the CSRNet pipeline?**  
  *A:* Without a CUDA GPU and `4.55 GB` UCF-QNRF download locally, training ran on CPU across `4` calibration images—teaching me how to separate architectural correctness from true benchmark generalization.

### 22. Limitations (Q118–Q121)
- **Q118: List the top 4 honest technical limitations of CrowdSense AI today.**  
  *A:* `(1)` Historical `2023–2025` Dublin footfall (no live city sensor stream); `(2)` CSRNet weights are a `4`-image synthetic calibration prototype (`MAE 55.9`), not UCF-QNRF benchmarked; `(3)` `predict.py` currently serves only the `h1` XGBoost artifact across `3h–24h` requests; `(4)` 6 UI/API contract mismatches + 3 RAM-only routers + unverified live Postgres block live deployment today.
- **Q119: What real-world factors does the comfort engine admit it cannot observe?**  
  *A:* `comfort_engine.py` explicitly lists `"realtime_acoustic_decibels"` and `"physical_queue_length"` in `unavailable_factors` and clarifies the score is heuristic decision-support, not a clinical guarantee.
- **Q120: Why does `FootfallPredictor` treat street footfall carefully in its disclaimer?**  
  *A:* Street counters measure outdoor passersby (`pedestrians_per_hour`), NOT how many people are currently seated inside an indoor café!
- **Q121: Why are there 5 Oxlint warnings in the frontend?**  
  *A:* Minor React lint advisories (`set-state-in-effect` and `only-export-components`) flagged during `npm run lint` that didn't block compilation (`0` errors) and should be cleaned up alongside E2E tests.

### 23. Future Improvements (Q122–Q125)
- **Q122: What are your immediate Day-1–2 fixes before publishing to GitHub?**  
  *A:* Pin the 5 missing packages in `requirements.txt`, fix `QueueTolerance.UNKNOWN` fallback + wire `onboarding`/`profiles`/`feedback` to DB repos, fix all 6 frontend DTO mismatches + `ForecastChart` synthetic multipliers, serve separate `h3/h6/h12/h24` joblib models, clean `.gitignore`, add `LICENSE`, and verify all 12 screens live with `VITE_ENABLE_MOCK_MODE=false`.
- **Q123: How would you improve footfall forecasting accuracy next?**  
  *A:* Add corridor/location embeddings or target encoding, Dublin weather covariates (rain/temperature strongly drop outdoor walking!), Irish public holidays/events calendar, and LightGBM/CatBoost comparison.
- **Q124: How would you upgrade onboarding & feedback intelligence later?**  
  *A:* Plug an optional Gemini/OpenAI structured extractor behind the `ConversationManager` interface (retaining `MockLLMProvider` for offline/CI tests) and use `visit_feedback` data to calibrate personalized comfort thresholds over time.
- **Q125: How would you take CrowdSense from local dev to cloud production?**  
  *A:* Containerize FastAPI (`Dockerfile`) + Nginx React static build, provision managed PostgreSQL 16 (Neon/Supabase/RDS), run `alembic upgrade head` in CI/CD, enforce secret `JWT_SECRET_KEY`, add `slowapi` rate limiting & Playwright E2E in GitHub Actions.


---

## PART 15 — Scenario-Based & Cross-Questioning (42 Practical Scenarios)

> **Format for every scenario:** `(1) Problem -> (2) Why it happens -> (3) Current handling in CrowdSense AI -> (4) What to fix/improve -> (5) Natural student interview answer`.

1. **S1 — Footfall dataset contains missing values:** (1) Gaps (`NaN`) appear when sensors drop offline. (2) Power/network outages in municipal PYRO-Box sensors. (3) `footfall_features.py` drops rows where `FEATURE_COLUMNS + [target_col]` contain `NaN`; rolling features require `min_periods=3/12`. (4) Log per-channel outage ratios cleanly. *Answer:* *"Instead of blindly forward-filling multi-week outages, `create_chronological_splits` drops incomplete lag windows and requires minimum valid hours so corrupted flatlines don't train XGBoost."*
2. **S2 — Requested location has no historical records:** (1) Unknown corridor or empty `recent_counts`. (2) New street or unconfigured client input. (3) `FootfallPredictor.predict_next_hours()` raises `ValueError("recent_counts cannot be empty")` (`422` in FastAPI). (4) Add fuzzy street-alias matching / corridor fallback docs. *Answer:* *"We refuse to guess from thin air—passing empty history triggers an explicit validation error, and `/comfort/assess` returns `insufficient_data`."*
3. **S3 — Regression model predicts a negative crowd count:** (1) Raw tree residual sums output `< 0` (e.g., `-4.2` at 4 AM). (2) Unconstrained regression targets can dip slightly below zero. (3) `predict.py` clamps with `max(0.0, round(raw_pred, 1))` (and `ci_lower/upper` too). (4) Consider `reg:tweedie` or `count:poisson` objective in future experiments. *Answer:* *"Because negative pedestrian counts are physically impossible, `predict.py` clamps both point predictions and residual confidence intervals at zero."*
4. **S4 — 24-hour forecast is noticeably less accurate than 1h forecast:** (1) 24h MAE (`172.39`) > 1h MAE (`138.28`) — and currently runtime `predict.py` reuses the `h1` `.joblib`! (2) Longer horizons carry higher uncertainty, AND `train.py` discarded `h24` weights. (3) Empirical CI exists, **but** runtime still loads `h1`. (4) Serialize & serve `footfall_model_h{1,3,6,12,24}.joblib` + horizon-specific `q10/q90`. *Answer:* *"Longer horizons naturally lose precision, plus my audit caught that runtime only loads the 1h artifact right now; serving dedicated horizon models and quantiles fixes that."*
5. **S5 — User uploads a corrupt file or non-image (`.exe`/`.pdf` renamed `.jpg`):** (1) Crash or memory exhaustion if fed straight to PyTorch. (2) Malicious or accidental invalid upload. (3) `CrowdVisionService.estimate_from_bytes()` checks `len > 0`, `<= MAX_UPLOAD_SIZE_BYTES`, extension, MIME, and `PIL.Image.verify()` -> raises `InvalidImageException` (`400`/`422`). (4) Add magic-byte inspection + rate limiting. *Answer:* *"CrowdVisionService runs PIL `verify()` and size/MIME/dimension guards (`>=32x32`) before any tensor ever reaches PyTorch."*
6. **S6 — CSRNet predicts `8` people when actual crowd is `64`:** (1) Huge undercount on real/sample images (`Test/img_0001.jpg`). (2) `csrnet_checkpoint.pth` was trained only 12 CPU epochs on 4 synthetic calibration images. (3) API attaches explicit disclaimer & prototype disclosure. (4) Train CSRNet on GPU using full UCF-QNRF (`1,535` images). *Answer:* *"I disclose transparently that our checkpoint is a 4-image CPU calibration prototype (`MAE 55.9`), so counts aren't benchmark-calibrated yet until full UCF-QNRF GPU training runs."*
7. **S7 — Access token expires while user has dashboard open (`401`):** (1) Requests fail after `15m`. (2) Short `ACCESS_TOKEN_EXPIRE_MINUTES=15` limits theft risk. (3) Axios response interceptor in `client.ts` catches `401`, calls `POST /auth/refresh`, updates tokens, and replays the request automatically. (4) Add E2E browser test covering rotation. *Answer:* *"The user sees no interruption—Axios intercepts `401`, refreshes silently via `/auth/refresh`, updates `localStorage`, and retries the original call."*
8. **S8 — 4 dashboard API calls fire simultaneously right as the `15m` token expires:** (1) Naive interceptors trigger 4 parallel `/auth/refresh` calls, causing the 2nd call to hit a rotated/revoked token (**false replay alert!**). (2) Token rotation invalidates old refresh token on call #1. (3) `client.ts` locks `isRefreshing = true` and queues calls 2–4 inside `failedQueue[]` (`processQueue()`). (4) Already solved cleanly in `client.ts`! *Answer:* *"I implemented a single-flight queue (`isRefreshing` + `failedQueue[]`) in `client.ts` so only one `/auth/refresh` request executes and the queued calls wait cleanly for the new token."*
9. **S9 — Attacker replays a previously used refresh token:** (1) Stolen old refresh token submitted to `/auth/refresh`. (2) Token was already rotated & marked revoked in `refresh_tokens`. (3) Backend detects reuse and revokes **all** refresh tokens belonging to that user, forcing clean re-login. (4) Emit security audit log alert. *Answer:* *"Reusing any revoked SHA-256 refresh token triggers automatic family-wide revocation of all sessions for that user."*
10. **S10 — PostgreSQL server is unreachable or down:** (1) Production DB outage or bad `DATABASE_URL`. (2) Network failure / crashed container. (3) `/ready` returns HTTP `503` via `check_database_connectivity()`, SQL `OperationalError` maps to uniform `503`, and `config.py` refuses silent SQLite fallback if `APP_ENV=production`. (4) Ensure managed Postgres health alerts. *Answer:* *"In production mode SQLite fallback is strictly prohibited; `/ready` fails loudly with `503 Service Unavailable` instead of serving stale empty data."*
11. **S11 — User has no saved comfort profile yet (`GET /comfort/assess` or new user):** (1) Missing sensory preferences. (2) User skipped onboarding or live router reads empty RAM (`memory.py`). (3) Engine uses `CrowdTolerance.UNKNOWN` (maps to conservative `LOW_TOLERANCE` curve) in unit tests; live `/comfort` needs DB wiring fix. (4) Wire `PostgresProfileRepository` + fix `MODERATE_WAIT` typo. *Answer:* *"The domain engine handles `UNKNOWN` safely on conservative thresholds, though in the live server `profiles`/`onboarding` must be wired from RAM to SQLAlchemy."*
12. **S12 — Frontend sends wrong JSON field name or misses required field (`HistoryPage` / `CrowdVisionPage`):** (1) Backend rejects with `422` or UI displays `undefined`. (2) `frontend/src/types/*.ts` was built against `mockData.ts` rather than FastAPI Pydantic schemas. (3) Broken today in live mode (`VITE_ENABLE_MOCK_MODE=false`); Mock Mode masks it. (4) Fix the 6 DTO mismatches & auto-generate TS types from `/openapi.json`. *Answer:* *"Because FastAPI enforces Pydantic v2 validation, missing `visit_timestamp` returns HTTP `422` cleanly—finding and cataloging all 6 frontend DTO mismatches was a key result of my audit."*
13. **S13 — API returns HTTP `422 Unprocessable Entity`:** (1) Request body/params fail Pydantic rules (e.g., `horizon_hours=100` or invalid enum). (2) Client bug or tampered input. (3) Global handler formats readable field validation details with `X-Request-ID`. (4) Surface field error banners clearly in React forms. *Answer:* *"FastAPI catches bad types/ranges before business code runs and returns structured `422` error JSON tagged with the request ID."*
14. **S14 — Two users request comfort recommendations simultaneously:** (1) Concurrency / data cross-talk risk if mutable global state existed. (2) Async/multi-thread request handling. (3) `PersonalizedComfortEngine` is pure stateless functions, `ModelRegistry` read-only inference is shared cleanly, and DB routes allocate per-request sessions; **however**, `memory.py` shared dict + missing DB wiring on `onboarding`/`profiles` isn't multi-worker safe. (4) Replace `memory.py` singletons with PostgreSQL + per-request DB sessions. *Answer:* *"Stateless ML/rule scoring is concurrency-safe, and replacing the 3 remaining `memory.py` dict routers with DB sessions makes concurrent multi-worker requests completely safe."*
15. **S15 — User A guesses User B's `user_id` UUID in URL `/profiles/{user_id}`:** (1) Horizontal privilege escalation (IDOR). (2) Predictable or leaked IDs in paths. (3) `verify_user_ownership()` returns `403 Forbidden` when `current_user.is_authenticated` differs from path ID—provided route uses `require_authenticated_user`. (4) Switch private routes off `get_current_active_user` (`dev_user` fallback). *Answer:* *"Authentication passes, then `verify_user_ownership()` blocks cross-user reads with `403`, and I'm replacing the dev-fallback dependency so Bearer auth is mandatory on private routes."*
16. **S16 — High spike of incoming `/vision/estimate` traffic:** (1) Large PyTorch CPU calls saturate workers & RAM. (2) Each `512x512` forward pass + Matplotlib PNG takes CPU time. (3) Size capped at `MAX_UPLOAD_SIZE_BYTES` and `plt.close(fig)` prevents Matplotlib memory leaks. (4) Add `slowapi` rate limiting, ONNX/GPU batching, or async background queue. *Answer:* *"CrowdVisionService caps payload size and closes Matplotlib figures per call, and in production I would add `slowapi` rate limiting and offload CV to an async GPU worker queue."*
17. **S17 — Huge `4000x3000` photo uploaded on phone:** (1) Slow upload, huge tensor OOM. (2) High-res camera sensors. (3) `predict_image()` resizes bilinearly to `(512, 512)` before building PyTorch tensors, within `MAX_UPLOAD_SIZE_BYTES`. (4) Document optimal aspect/resolution handling. *Answer:* *"Size guard rejects oversized uploads upfront, then PIL bilinearly resizes valid photos to `512x512` so PyTorch memory stays bounded."*
18. **S18 — Corrupted `PostgresProfileRepository` `queue_tolerance` string in DB:** (1) Old/unexpected enum value read from DB row. (2) Manual DB edit or schema update. (3) `[BUG FOUND]` Line 69 raises `AttributeError: type object 'QueueTolerance' has no attribute 'MODERATE_WAIT'`. (4) Change fallback to `QueueTolerance.UNKNOWN`. *Answer:* *"My code audit caught an enum fallback typo (`MODERATE_WAIT` instead of `UNKNOWN`) in `profile_repository.py`, so fixing that stops crashes on unrecognized DB enum strings."*
19. **S19 — Server restarts right after user finishes onboarding & submits feedback:** (1) User data disappears! (2) `onboarding`, `profiles`, `feedback` currently read/write `memory.py` RAM dicts. (3) Broken for those 3 today (`/auth/*`, `/destinations/saved`, `/comfort/history` do persist to SQLite!). (4) Inject `get_db_session()` + `Postgres*Repository` into those routers. *Answer:* *"Auth, saved bookmarks, and comfort history persist in SQLite across restarts, whereas onboarding, profiles, and feedback still sit in `memory.py` today—wiring their Postgres repository adapters is Top Priority C3."*
20. **S20 — Developer deploys to production forgetting to swap `JWT_SECRET_KEY` or `DATABASE_URL`:** (1) Weak default JWT key allows forged tokens; SQLite fails under concurrency. (2) Leftover `.env.example` defaults. (3) `Settings` **does** raise `ValueError` for SQLite/default DB in `APP_ENV=production`, **but does NOT** yet reject the default `JWT_SECRET_KEY`. (4) Add validator rejecting default `JWT_SECRET_KEY` when `APP_ENV=production`. *Answer:* *"Our `config.py` validator blocks SQLite in production today, and I'm adding a matching startup check failing fast if the default `JWT_SECRET_KEY` hasn't been rotated."*
21. **S21 — Developer runs `pip install -r requirements.txt` on a fresh machine:** (1) `backend/app/main.py` crashes with `ModuleNotFoundError: No module named 'argon2'` / `'jwt'`. (2) 5 packages (`argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, `ruff`) are missing from `requirements.txt`. (3) Works only in existing dev Python env (`ALL PYTHON DEPS IMPORTABLE`). (4) Pin all 5 packages in `requirements.txt`. *Answer:* *"Checking reproducibility showed 5 backend libraries were installed locally but omitted from `requirements.txt`, which we fix cleanly before tagging a release."*
22. **S22 — Someone tries `git add -A && git push` right after disk corruption or `.db` run:** (1) Risks pushing `crowdsense_dev.db`, `.env`, or a `186.16 MB` `.pth` (rejected by GitHub >100 MB limit). (2) Unchecked working tree changes. (3) `.gitignore` excludes all three (though lines `79–122` duplicate rules). (4) Deduplicate `.gitignore`, inspect `git status --short` carefully, publish `.pth` via GitHub Releases. *Answer:* *"We keep large weights and runtime DBs out of Git via `.gitignore`, check `git status` before staging, and host heavy weights as GitHub Release assets."*
23. **S23 — DestinationDetailPage displays historical trend line + prediction:** (1) Needs genuine past hours leading up to target forecast. (2) React currently fabricates `T-3h..T-1h` as `0.72/0.85/0.94` ratios (`ForecastChart.tsx`) and hardcodes `recent_counts`. (3) Misleading mock chart trick in live mode today. (4) Serve actual historical hourly slice from `dublin_footfall_sample.csv` / backend endpoint. *Answer:* *"In the live UI today, `ForecastChart` renders synthetic ratios—replacing those with real Dublin sample window readings makes every plotted number 100% authentic."*
24. **S24 — Sensor returns valid `0` pedestrian count at 3:00 AM:** (1) MAPE divides by `0` (`inf`), skewing evaluation to `353%`. (2) Sparse nocturnal hours on quiet streets. (3) `train.py` computes **WAPE (`24.33%`)** alongside MAE/RMSE/sMAPE. (4) Rely on MAE + WAPE for reporting/monitoring. *Answer:* *"Because 3 AM counts hit zero frequently, standard MAPE explodes—tracking WAPE (`sum|error|/sum|actual|`) evaluates count accuracy without zero-division distortion."*
25. **S25 — User answers `"skip"` during onboarding Q2 (`Q2_PERSONAL_SPACE`):** (1) Incomplete preference field. (2) User prefers privacy or doesn't care. (3) `MockLLMProvider` detects `"skip"`, advances to Q3, keeps field `unknown`, adds to `unknown_fields`. (4) Already handled cleanly! *Answer:* *"Skipping stores `UNKNOWN` honestly in `unknown_fields` instead of fabricating defaults, and `PersonalizedComfortEngine` applies conservative fallback logic."*
26. **S26 — User prefers quiet cafés (`cafe: peaceful_only`) yet tolerates concerts (`concert: high_tolerance`):** (1) One global label gives bad recommendations across contexts. (2) Comfort depends on *activity*. (3) `PersonalComfortProfile.activity_tolerances` stores per-activity overrides; `comfort_engine.py:80` checks `activity_type` first. (4) Expose clearer per-activity editor in frontend Profile page. *Answer:* *"Activity-specific tolerance in `activity_tolerances` overrides the user's baseline tolerance cleanly during `/comfort/assess`."*
27. **S27 — CSRNet inference returns floating-point negative pixel patches (`-0.02`):** (1) Slight negative pixel noise in background regions. (2) Unconstrained `1x1` linear conv output has no ReLU. (3) `predict.py` clamps final sum `max(0, round(raw_count))`. (4) Optional ReLU output layer or pixel clamping before visualization. *Answer:* *"Since final density sums can drift slightly negative on empty images, `predict_image()` clamps the final people count cleanly to `>= 0`."*
28. **S28 — React throws uncaught runtime JS error (e.g., `corridor_type.replace` on `undefined`):** (1) White screen crash across whole app. (2) Field mismatch on `DestinationExplorerPage.tsx:133`. (3) Caught visually by `ErrorBoundary.tsx` fallback UI; underlying DTO bug still needs fix. (4) Align `destination.ts` / JSX to `sensor_channel_name`. *Answer:* *"`ErrorBoundary` prevents a blank white crash page, and aligning `DestinationExplorerPage` to the actual backend schema eliminates the root cause."*
29. **S29 — User requests a timestamp outside `2023–2025` (e.g., today's date in 2026+):** (1) Backend builds calendar features for requested date, **but** true live counts don't exist beyond `2025-12-31`. (2) Smart Dublin CSVs cover 2023–2025 only. (3) `predict_next_hours()` accepts arbitrary `recent_counts` passed by caller without checking real live telemetry; UI hardcodes `new Date()`. (4) Label demo clearly as historical replay (`2023–2025`) or sample windows. *Answer:* *"Our model learns seasonal and hourly behavior from 2023–2025; it predicts given `recent_counts` rather than pulling a live city stream, so I always clarify historical window boundaries."*
30. **S30 — Alembic migration runs against existing SQLite `crowdsense_dev.db` after adding `optional_max_crowd_threshold`:** (1) SQLite rejects direct `ALTER COLUMN` syntax. (2) Dialect constraints in SQLite. (3) `backend/alembic/env.py` configures batch mode (`render_as_batch=True`). (4) Generate migration `002` and test `upgrade head` on both SQLite & Postgres. *Answer:* *"Alembic uses `render_as_batch=True` for SQLite so new schema migrations stay safe and consistent with PostgreSQL."*
31. **S31 — Sensitive DB password or bearer header written to logs:** (1) Credential leak in stdout / log files. (2) Debug printing URLs or exception payloads. (3) `masked_database_url` / `sanitize_db_url()` mask `user:pass@` via regex, **but** `SecurityRedactingFormatter` in `logging.py` is currently a no-op stub (`pass`). (4) Implement regex token redaction in `SecurityRedactingFormatter`. *Answer:* *"Database URLs already mask passwords via regex before startup logging, and completing regex filtering inside `SecurityRedactingFormatter` prevents header/token leaks everywhere."*
32. **S32 — Interviewer asks how you'd improve XGBoost footfall accuracy (`138.28` -> lower MAE):** (1) Reducing error on spikes & per-street bias. (2) Current `FEATURE_COLUMNS` omits street identity and exogenous causes. (3) `train.py` already benchmarks candidates per horizon. (4) Add corridor target encoding / ID, Irish weather data (rainfall/temp), public holidays/events, and tune hyperparameters per horizon. *Answer:* *"Currently our 17 features omit `location_name` identity, weather, and public holidays—adding rainfall/holiday calendars and street embeddings would directly cut peak-day RMSE."*
33. **S33 — Interviewer asks how you'd scale the platform from 1 laptop to 10,000 daily users:** (1) Single Uvicorn + CPU CNN + SQLite blocks under heavy traffic. (2) Concurrency & model compute bottlenecks. (3) Modular stateless routers & `QueuePool` Postgres support already exist in architecture. (4) Swap to Postgres 16 cluster, run multi-worker Gunicorn/Uvicorn, serve frontend static assets via CDN/Nginx, cache popular `/forecast` responses in Redis, offload CSRNet to dedicated GPU worker queue. *Answer:* *"Because our FastAPI backend is layered and stateless once RAM dicts move to Postgres, we can scale horizontally behind a load balancer, cache forecasts in Redis, and isolate heavy PyTorch inference on GPU workers."*
34. **S34 — Interviewer asks how you would deploy CrowdSense cleanly:** (1) Reproducible multi-service hosting. (2) Today only local PG `docker-compose.yml` exists. (3) Missing Dockerfiles & CI/CD today. (4) Add multi-stage non-root `backend/Dockerfile` + Nginx `frontend/Dockerfile`, managed Postgres (Neon/RDS), GitHub Actions running `ruff`/`pytest`/`oxlint`/`tsc`/`vitest`/Playwright, deploy backend (Render/Railway/Fly) + frontend (Vercel/Netlify). *Answer:* *"I'd containerize FastAPI and static React builds separately, run `alembic upgrade head` against managed PostgreSQL, enforce prod `JWT_SECRET_KEY`, and gate merges with GitHub Actions CI."*
35. **S35 — Interviewer asks how you protect user privacy & PII:** (1) Emails, password hashes, location habits, visit feedback stored in DB. (2) Security compliance & least-privilege concerns. (3) Argon2id `64 MB` password hashing, SHA-256 refresh tokens, IDOR ownership checks, cascade delete (`ondelete="CASCADE"`). (4) Enforce `require_authenticated_user`, rotate prod secrets, move refresh tokens to `HttpOnly` cookies, add HTTPS TLS + rate limiting. *Answer:* *"Passwords use Argon2id, refresh tokens store SHA-256 hashes with replay revocation, user tables cascade cleanly on deletion, and adding mandatory auth dependencies + `HttpOnly` cookies closes the remaining gaps."*
36. **S36 — User disables cookies / XSS script attempts reading `localStorage`:** (1) `localStorage` tokens are readable by injected JS. (2) Current SPA (`AuthContext.tsx` / `client.ts`) keeps tokens in `localStorage`. (3) Works locally across ports, vulnerable if XSS ever slipped in. (4) Store refresh token in `HttpOnly; Secure; SameSite=Strict` cookie + short memory access token + CSP headers. *Answer:* *"Right now JWTs stay in `localStorage` for SPA simplicity; moving refresh tokens into `HttpOnly` cookies with strict CORS/CSP hardens against XSS."*
37. **S37 — Two Dublin sensors share noisy historical spikes during St. Patrick's Day:** (1) Outlier spikes inflate MSE/RMSE (`327.83`). (2) Rare holidays differ vastly from typical weekdays. (3) Empirical `q10/q90` intervals already widen slightly on heavy validation residuals, **but** no holiday calendar flag exists. (4) Add Irish bank-holiday binary feature (`is_public_holiday`) + quantile regression loss. *Answer:* *"Annual holiday spikes explain why RMSE is double MAE; adding an Irish holiday/event flag lets XGBoost anticipate spikes without distorting normal days."*
38. **S38 — Backend returns valid `data:image/png;base64,...` heatmap and UI renders broken `<img>` icon:** (1) Image tag shows broken icon in browser. (2) `CrowdVisionPage.tsx:227` prepends `data:image/png;base64,` around a string that **already** begins with `data:image/png;base64,` from `predict.py:107` (and reads wrong property name). (3) Known UI integration bug C2. (4) Bind `<img src={visionResult.density_heatmap} />` directly using backend field names. *Answer:* *"Both keys and prefix got misaligned during mock-first development—`predict.py` already includes the data-URI header, so removing the duplicate prefix and aligning property names fixes heatmap rendering immediately."*
39. **S39 — New team member clones repo and `pytest` hangs in Windows sandboxed terminal:** (1) API test process freezes inside `TestClient`. (2) `anyio.from_thread.start_blocking_portal` local socket IPC blocked in restricted Windows sandboxes (`conftest.py` tests). (3) Documented openly in `FINAL_TEST_RESULTS.md`; runs cleanly (`105/105`) in standard shell (`BypassSandbox`). (4) Run API tests in normal PowerShell/venv or async `httpx.AsyncClient(ASGITransport)`. *Answer:* *"`TestClient`'s AnyIO blocking portal hits restricted Windows sandbox socket permissions—running in a normal venv or switching API tests to `httpx.AsyncClient` avoids portal sockets completely."*
40. **S40 — User asks "Why did CrowdSense recommend visiting Grafton Street at 07:00 instead of 14:00?"** (1) Explaining AI transparency to non-technical users. (2) `QuieterTimeRecommender` evaluates multiple hours (`[1,2,3,4,6,8,12]`) and scores each. (3) Returns structured JSON with `forecasted_count`, `match_score`, `status`, and plain-English `reason` per window. (4) Wire UI cards cleanly to show comparison rows. *Answer:* *"Every suggestion pairs predicted pedestrian volume from XGBoost with a transparent match score and plain-English reason so users see *why* 7 AM beat 2 PM."*
41. **S41 — How do you prove no future leakage entered `footfall_features.py`?** (1) Interviewer skeptically challenges `R² = 0.86`. (2) High R² often triggers suspicion of subtle leakage. (3) `tests/test_features.py` explicitly tests shift invariants (`lag_1h` & shifted rolling mean ignore current row `t` spikes!), chronological `create_chronological_splits` guarantees `Test` (`Jul–Dec 2025`) never touches training or residual quantile fitting (`Val`). (4) Always keep unit leakage tests in CI. *Answer:* *"I prove it two ways: architectural causality (`grouped.shift(1)` strictly before `.rolling()`, chronological 2023-24 / H1-25 / H2-25 date splits) and automated unit tests verifying that modifying hour `t` never alters hour `t`'s own lag or rolling features."*
42. **S42 — Interviewer asks: "If only 64% is production-ready, why should I trust your engineering?"** (1) Assessing honesty, ownership, and judgment under scrutiny. (2) Junior candidates exaggerate prototypes; senior engineers measure reality accurately. (3) We ran an exhaustive code-and-execution audit, caught our own 6 DTO mismatches, 3 RAM routers, single-horizon `h1` save bug, and 4-image CV prototype status, and laid out exact fixes. (4) Complete `CRITICAL 1–5` & `HIGH 1–4` cleanly on `main`. *Answer:* *"Every line of data preprocessing, XGBoost causal benchmarking, Argon2/JWT rotation, and deterministic rules works as verified—and catching the exact integration, multi-horizon saving, and CV-training gaps through independent auditing proves I can verify systems rigorously instead of shipping broken demos."*

---

## PART 16 — Important Differences & Comparisons (23 Pairs)

| # | Comparison | Option A | Option B | Key Difference & CrowdSense Context |
|---:|---|---|---|---|
| 1 | **AI vs ML vs Deep Learning** | **AI:** Broad field (rules + search + ML) | **ML / DL:** Data-learned weights (`XGBoost`) / multi-layer neural nets (`CSRNet`) | CrowdSense uses **all three**: Rule-based AI (`comfort_engine`), tabular ML (`XGBoost`), and DL (`CSRNet`). |
| 2 | **Supervised vs Unsupervised** | **Supervised:** Labeled `(X -> y)` pairs | **Unsupervised:** Patterns without labels (clustering) | Both footfall (`pedestrian_count` labels) and CSRNet (`.mat` density maps) are **supervised**. |
| 3 | **Classification vs Regression** | **Classification:** Discrete class (`spam` / `ham`) | **Regression:** Continuous number (`138.28` people) | XGBoost & CSRNet perform **regression**; `comfort_engine` converts numbers into comfort categories. |
| 4 | **Random Forest vs XGBoost** | **RF:** Parallel independent trees (bagging) | **XGBoost:** Sequential error-correcting trees (boosting + regularization) | **XGBoost** wins tabular time-series accuracy on `1.05M` Dublin rows with fast CPU training. |
| 5 | **CNN vs Traditional ML** | **Traditional ML:** Manual tabular features (`lags`, `sin/cos`) | **CNN:** Learns spatial filters directly from raw 2D pixels | Tabular sensor time series fits **XGBoost**; raw crowd photos need **CNN (`CSRNet`)**. |
| 6 | **Object Detection vs Crowd Counting** | **Detection:** Boxes `[x,y,w,h]` around individuals | **Counting:** Continuous pixel density sums | Detection breaks under heavy occlusion/tiny heads; density counting handles dense crowds. |
| 7 | **YOLO vs CSRNet** | **YOLO:** Fast bounding-box detector | **CSRNet:** VGG-16 + dilated CNN density estimator | **CSRNet** preserves $1/8$ spatial map via `dilation=2` without NMS suppression on overlapping heads. |
| 8 | **Bounding Boxes vs Density Maps** | **Boxes:** Discrete rectangles per person | **Density Maps:** Continuous Gaussian heatmap summing to count $N$ | Density maps preserve spatial concentration (`heatmap`) + **count conservation**. |
| 9 | **Train vs Validation vs Test** | **Train (`2023-24`):** Fit parameters | **Val (`H1 2025`):** Select model & `q10/q90` / **Test (`H2 2025`):** Final unbiased score | Strictly chronological here so future periods never leak into model choices. |
| 10 | **Overfitting vs Underfitting** | **Overfitting:** Memorizes train noise (bad test) | **Underfitting:** Too simple (misses real patterns everywhere) | Controlled via `max_depth=6`, `subsample=0.8`, `colsample_bytree=0.8`, Validation selection. |
| 11 | **MAE vs RMSE** | **MAE:** Average error (`138.28`), all errors equal weight | **RMSE:** Root squared error (`327.83`), heavily penalizes large spikes | Both needed: MAE for everyday intuition; RMSE to expose holiday/event spike misses. |
| 12 | **JWT vs Session Auth** | **JWT:** Signed stateless token carrying claims (`15m`) | **Server Session:** Stateful server lookup per request | CrowdSense combines **stateless `15m` Access JWTs** + **DB-tracked `7d` Refresh tokens** (`refresh_tokens`). |
| 13 | **Authentication vs Authorization** | **AuthN:** *"Who are you?"* (`login`, JWT decode -> `401`) | **AuthZ:** *"Can you touch this?"* (`verify_user_ownership` -> `403`) | Checked in order: verify identity first, then verify owner UUID match. |
| 14 | **Hashing vs Encryption** | **Hashing:** One-way (`Argon2id`, `SHA-256`) — cannot unhash | **Encryption:** Two-way with decryption key (`AES`, `TLS`) | Passwords & stored refresh tokens are **hashed**, never encrypted or stored in plaintext. |
| 15 | **SQLite vs PostgreSQL** | **SQLite:** Single file (`crowdsense_dev.db`), zero setup | **PostgreSQL 16:** Server RDBMS, `QueuePool`, native UUID/JSONB | SQLite enables local dev/pytest; **PostgreSQL** is enforced for `APP_ENV=production` (live verification pending). |
| 16 | **SQL vs ORM** | **Raw SQL:** Database-specific query strings | **SQLAlchemy 2.0 ORM:** Python `Mapped` classes generating dialect SQL | ORM + repositories keep business code clean across SQLite and PostgreSQL without SQL duplication. |
| 17 | **FastAPI vs Flask** | **FastAPI:** Async-capable, Pydantic validation, auto `/docs` | **Flask (`legacy/`):** Minimalist WSGI, manual validation/docs | FastAPI replaced `legacy/app_flask.py` for typed contracts, DI (`Depends`), and Swagger UI. |
| 18 | **React vs Traditional HTML** | **React SPA:** Client-side state + virtual DOM updates | **Static HTML:** Full server reload per click | React renders interactive charts (`Recharts`), chat onboarding, and live auth states smoothly. |
| 19 | **JavaScript vs TypeScript** | **JS:** Dynamic types checked only at runtime | **TS (`strict`):** Compile-time static interfaces (`types/*.ts`) | TS prevents internal UI bugs—though runtime contract checks still require matching backend schemas. |
| 20 | **Unit vs Integration vs E2E** | **Unit:** 1 function (`105` pytest, `11` vitest) | **Integration:** DB/API modules together / **E2E:** Real browser -> DB | Unit coverage is strong; live Postgres integration & Playwright E2E remain missing. |
| 21 | **Rule-Based vs ML vs LLM** | **Rules:** Explicit `if/elif` (`comfort_engine`) | **ML (`XGBoost`):** Learned patterns / **LLM:** General NLP understanding | Rules give 100% explainability; ML predicts counts; `MockLLMProvider` uses rules today instead of a paid LLM. |
| 22 | **Docker vs Virtual Environment** | **Docker:** Full OS + DB + runtime container | **venv:** Isolated Python packages on host OS | `venv` manages local Python packages cleanly; Docker Compose was written for Postgres 16 (Docker absent locally). |
| 23 | **Git vs GitHub** | **Git:** Local version-control history (`a6c735b`, `main`) | **GitHub:** Remote cloud host (`origin`, `crowdsense-ai`) | Git saved all 149 deleted files locally in `a6c735b`; GitHub remotes still need clean alignment after fixes. |

---

## PART 17 — Project Challenges, Honest Limitations & Interview Credibility Rules

### 1. Real Challenges Encountered in Building CrowdSense AI
1. **Messy Real-World Open Data:** Reconciling 3 years of raw Dublin CSVs (`115–118` columns, broken-sensor labels, leap year 2024 row counts, nocturnal zeros breaking MAPE) into `1,052,064` leak-free hourly rows.
2. **Preventing Subtle Time-Series Leakage:** Designing strict `shift(1)` rolling windows and chronological `2023–24 / H1-25 / H2-25` splits backed by automated invariant tests.
3. **Zero-Config Local Portability Without Docker/Postgres:** Engineer-friendly SQLite fallback + auto-Alembic startup in `main.py` while strictly blocking SQLite in `APP_ENV=production`.
4. **Mock-First UI Drift:** Building `mockData.ts` let the 12-page frontend progress fast, **but** exposed 6 schema/enum mismatches when auditing against live FastAPI Pydantic schemas.
5. **Working-Tree Loss Recovery:** Auditing and safely restoring `149` deleted tracked files from `a6c735b` after `.git/index.lock` (`10:28`) without losing updated documentation (`README.md`).

### 2. What You Must NEVER Overclaim in Interviews (Strict Honesty Checklist)
- ❌ **Never say:** *"CrowdSense monitors Dublin streets in real time."*  
  ✅ **Say instead:** *"Our forecasting model is trained and evaluated chronologically on 3 years of historical Smart Dublin counters (2023–2025), taking recent historical hourly counts as input."*
- ❌ **Never say:** *"Our CSRNet achieves state-of-the-art UCF-QNRF benchmark accuracy."*  
  ✅ **Say instead:** *"I built the full PyTorch CSRNet + density map + FastAPI heatmap pipeline and validated it with a 12-epoch CPU calibration prototype on 4 images (`MAE ~55.9`); full 1,535-image UCF-QNRF GPU training is the next ML milestone."*
- ❌ **Never say:** *"All 5 forecast horizons (`1h–24h`) use separate production artifacts and live PostgreSQL is tested."*  
  ✅ **Say instead:** *"All 5 horizons are trained and benchmarked in `multi_horizon_metrics.json`, and I identified in code review that runtime `train.py`/`predict.py` currently save only the `1h` joblib model and that live PostgreSQL testing awaits a Docker/Postgres host."*
- ❌ **Never say:** *"A trained neural network or GPT powers onboarding and comfort scores."*  
  ✅ **Say instead:** *"Comfort scoring is deliberately deterministic and rule-based for full explainability, and onboarding runs locally via a keyword-based `MockLLMProvider` behind a clean adapter ready for a future LLM provider."*
