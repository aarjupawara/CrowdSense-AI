# CrowdSense — Phase 4 Initial Repository Inspection & Architecture Readiness Report

**Inspection Date:** November 5, 2026  
**Auditor / Architect:** Senior Machine Learning & Backend Systems Engineer  
**Objective:** Complete pre-implementation audit of existing Phase 1–3 subsystems, model artifacts, dependencies, and integration interfaces prior to constructing the FastAPI backend.

---

## 1. Actual Repository Structure

```text
crawd-predication/
├── artifacts/
│   ├── crowd_vision/
│   │   ├── crowd_vision_metadata.json          # Pilot calibration training metadata
│   │   └── csrnet_checkpoint.pth               # CSRNet PyTorch model weights (195 MB)
│   └── footfall/
│       ├── footfall_evaluation_metrics.json    # Multi-horizon test & validation metrics
│       ├── footfall_features.json              # Feature column list (15 features)
│       └── footfall_model.joblib               # Primary XGBoost trained model (729 KB)
├── data/
│   ├── interim/
│   │   └── crowd_images/sample_qnrf/           # Synthetic QNRF calibration suite (images + .mat)
│   ├── processed/
│   │   └── footfall/
│   │       ├── dublin_footfall_hourly.parquet  # 1,052,064 records (2023-01-01 to 2025-12-31)
│   │       └── dublin_footfall_sample.csv      # 5,000-row human inspectable sample
│   ├── raw/
│   │   └── footfall/
│   │       ├── dublin_counter_locations.csv    # 34 official sensor sites
│   │       ├── dublin_footfall_2023.csv        # 8,760 hours (SHA-256 verified)
│   │       ├── dublin_footfall_2024.csv        # 8,784 hours (SHA-256 verified)
│   │       └── dublin_footfall_2025.csv        # 8,760 hours (SHA-256 verified)
│   └── README.md                               # Provenance catalog & SHA-256 registry
├── legacy/                                     # Archived legacy prototype (commit 88f7c58)
├── reports/
│   ├── footfall/                               # EDA charts & residual distributions
│   ├── phase2_audit_report.md                  # Comprehensive Phase 2 Audit Report
│   ├── phase2_final_metrics.json               # Multi-horizon benchmark JSON
│   ├── phase3_audit_report.md                  # Comprehensive Phase 3 Audit Report
│   └── reproducibility_report.md               # Reproduction guide
├── src/
│   ├── common/
│   ├── data/
│   │   ├── crowd_vision/                       # Density map generator & QNRF ingestion
│   │   └── footfall/                           # Dublin open data ingestion & parser
│   ├── evaluation/
│   │   ├── crowd_counting_metrics.py           # MAE, RMSE, MAPE for crowd vision
│   │   └── regression_metrics.py               # MAE, RMSE, R2, WAPE, sMAPE for footfall
│   ├── features/
│   │   └── footfall_features.py                # Causal zero-leakage feature pipeline
│   ├── models/
│   │   ├── crowd_vision/
│   │   │   ├── csrnet.py                       # PyTorch CSRNet architecture
│   │   │   ├── predict.py                      # CrowdVisionPredictor inference service
│   │   │   └── train.py                        # CSRNet training pipeline
│   │   └── footfall/
│   │       ├── baselines.py                    # Persistence, Daily & Weekly Seasonal Naive
│   │       ├── predict.py                      # FootfallPredictor inference service
│   │       └── train.py                        # Multi-horizon direct training
│   └── personalization/
│       ├── comfort_engine.py                   # PersonalizedComfortEngine deterministic logic
│       ├── conversation_manager.py             # ConversationManager & MockLLMProvider
│       ├── feedback_schema.py                  # UserVisitFeedback Pydantic model
│       ├── profile_schema.py                   # PersonalComfortProfile & sensory enums
│       ├── question_strategy.py                # Adaptive onboarding question sequence
│       └── recommendations.py                  # QuieterTimeRecommender forward search
├── tests/
│   ├── test_data_ingestion.py                  # 6 passing tests
│   ├── test_ml_engines.py                      # 9 passing tests
│   └── test_personalization.py                 # 9 passing tests (24 total passing)
├── pyproject.toml
├── README.md
└── requirements.txt
```

---

## 2. Existing Application Modules & Interfaces

### A. Engine 1 — Footfall Forecasting
- **Module:** `src.models.footfall.predict.FootfallPredictor`
- **Model Checkpoint:** `artifacts/footfall/footfall_model.joblib`
- **Method Signature:**
  ```python
  predict_next_hours(
      location_name: str,
      current_timestamp: str | pd.Timestamp,
      recent_counts: list[float],
      horizon_hours: int = 1
  ) -> dict[str, Any]
  ```
- **Return Contract:**
  - `location_name`: str
  - `base_timestamp`: str (ISO 8601)
  - `forecast_timestamp`: str (ISO 8601)
  - `horizon_hours`: int
  - `forecasted_pedestrians`: float
  - `confidence_interval_low`: float
  - `confidence_interval_high`: float
  - `uncertainty_method`: "empirical_residual_quantiles_q10_q90"
  - `model_type`: "XGBoost"
  - `model_version`: "1.1.0-dublin-xgb-2025"
  - `unit`: "pedestrians_per_hour"
  - `disclaimer`: str

### B. Engine 2 — Crowd Vision
- **Module:** `src.models.crowd_vision.predict.CrowdVisionPredictor`
- **Model Checkpoint:** `artifacts/crowd_vision/csrnet_checkpoint.pth`
- **Method Signature:**
  ```python
  predict_image(
      image_input: str | Path | Image.Image | bytes,
      target_size: tuple = (512, 512),
      generate_heatmap: bool = True
  ) -> dict[str, Any]
  ```
- **Return Contract:**
  - `estimated_people_count`: int
  - `density_heatmap_base64`: str (Base64 PNG URI)
  - `original_dimensions`: dict (`width`, `height`)
  - `input_resolution`: list (`[512, 512]`)
  - `model_architecture`: "CSRNet-DilatedCNN"
  - `model_version`: "1.0.0-eccv18-qnrf"
  - `disclaimer`: str
- **Audit Mandate:** Engine 2 must expose `evaluation_status: "prototype"`.

### C. Personalization Subsystem
- **Profile Schema:** `src.personalization.profile_schema.PersonalComfortProfile`
  - Strongly typed Pydantic model with enums: `CrowdTolerance`, `PersonalSpacePreference`, `NoiseTolerance`, `QueueTolerance`, `PreferenceSource`.
- **Dialogue Manager:** `src.personalization.conversation_manager.ConversationManager`
  - Manages turn-by-turn dialogue, question progression, and skip commands.
  - Natural language extraction powered by `MockLLMProvider`.
- **Comfort Assessment Engine:** `src.personalization.comfort_engine.PersonalizedComfortEngine`
  - Deterministic evaluation formula mapping footfall and visual density to `preference_match_score` (0–100) and `ComfortAssessmentStatus`.
  - Enforces honest missing-data handling (returns `INSUFFICIENT_DATA` if observations are absent).
- **Quieter-Time Recommender:** `src.personalization.recommendations.QuieterTimeRecommender`
  - Searches forward horizons ($t+1, t+2, t+3, t+4, t+6, t+8, t+12$) to rank lower-crowd periods.
- **Feedback Schema:** `src.personalization.feedback_schema.UserVisitFeedback`
  - Captures retrospective subjective comfort and queue duration.

---

## 3. Dependencies & Runtime Environment

- **Python Version:** 3.12.4 (Windows 64-bit)
- **Installed Packages:**
  - `fastapi` 0.162.0 (Verified)
  - `uvicorn` 0.54.0 (Verified)
  - `pydantic` 2.14.2 & `pydantic-settings` 2.16.2 (Verified)
  - `python-multipart` 0.0.33 (Verified)
  - `httpx` 0.28.1 (Verified)
  - `torch` 2.6.0+cpu & `torchvision` 0.21.0+cpu (Verified)
  - `xgboost` 3.4.1 (Verified)
  - `scikit-learn` 1.6.1 (Verified)
  - `pandas` 2.2.3 & `numpy` 2.2.3 (Verified)
  - `pytest` 9.2.0 & `ruff` 0.15.5 (Verified)

---

## 4. Integration Risks & Mitigation Strategies

| Integration Risk | Nature of Risk | Architectural Mitigation in Phase 4 |
|---|---|---|
| **Heavy Model Memory on Startup** | Loading PyTorch CSRNet and XGBoost synchronously during API startup could delay boot time or fail on memory-constrained systems. | Implement a centralized `ModelRegistry` service with lazy loading and availability checks. A missing CSRNet model marks the vision service as `unavailable` or `degraded` without crashing the FastAPI application. |
| **Data Freshness vs Live Claims** | Dublin footfall data currently ends on Dec 31, 2025. Stale historical data could be mistaken for live real-time conditions. | The Forecast API response explicitly exposes `data_freshness`, `latest_available_observation`, and a disclaimer distinguishing model forecasts from live feeds. |
| **CSRNet Experimental Claims** | Client applications might treat CSRNet head counts as verified real-world venue density. | The Vision API response strictly includes `evaluation_status: "prototype"`, `measurement_type: "visible_people_in_image"`, and explicit limitations disclaiming calibrated people/m² or venue occupancy. |
| **State Persistence Across Restarts** | PostgreSQL database integration is scheduled for Phase 5. In-memory storage in Phase 4 will reset upon server restart. | Implement clean repository interfaces (`IConversationRepository`, `IProfileRepository`, `IFeedbackRepository`) with clearly documented in-memory implementations (`InMemory...Repository`) that can be swapped for SQLAlchemy/PostgreSQL in Phase 5 without touching API routes. |
| **Arbitrary User Horizon Requests** | Clients requesting unsupported horizons (e.g. 5 hours or 48 hours). | Strict Pydantic validators on `horizon_hours` limiting values to `[1, 3, 6, 12, 24]`. Return HTTP 422 with actionable error messages. |
| **Unvalidated Image Payloads** | Malicious or oversized image uploads causing server memory exhaustion. | Use `python-multipart`, enforce a strict 10MB file limit, validate MIME types and file extensions, and verify actual image decoding via PIL in a safe context before passing to CSRNet. |

---

## 5. Missing Components Required for Phase 4

1. **`backend/` Directory Structure:** Complete FastAPI application with modular routers under `/api/v1`.
2. **Core System Infrastructure:**
   - `core/config.py` using `pydantic-settings` to load from `.env`.
   - `core/logging.py` for structured, security-conscious JSON/console logging.
   - `core/exceptions.py` & `middleware/error_handling.py` for standardized error envelopes.
   - `middleware/request_id.py` for distributed tracing and error correlation.
3. **Pydantic API Schemas:** Unified request and response schemas separating network contracts from internal domain models.
4. **Service Layer Adapters:** Clean bridge services interfacing with `FootfallPredictor`, `CrowdVisionPredictor`, `ConversationManager`, and `PersonalizedComfortEngine`.
5. **Destination Metadata Service:** Exposing supported Dublin pedestrian counter locations from `dublin_counter_locations.csv` with coordinate data.
6. **Backend Automated Tests:** High-coverage tests using `httpx.AsyncClient` / `TestClient` verifying every endpoint, edge case, and error path.

---

## 6. Pre-Implementation Verification Checklist

- [x] All 24 existing unit tests pass.
- [x] Ruff lint checks pass without errors.
- [x] Model checkpoints exist at verified paths (`artifacts/`).
- [x] Dublin counter metadata is available and valid (34 sites).
- [x] Dependencies (`fastapi`, `uvicorn`, `pydantic-settings`, `python-multipart`, `httpx`) installed and operational.
- [x] Architectural separation between API routes, business services, and ML inference confirmed.

**Verdict:** The repository is fully inspected and verified. Proceeding to construct the Phase 4 backend architecture.
