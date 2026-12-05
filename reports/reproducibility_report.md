# CrowdSense — Technical Reproducibility & Audit Verification Guide

**Document Version:** 1.0  
**Audit Date:** November 4, 2026  
**Auditor:** CrowdSense Senior AI & Software Engineering Team  

This document provides the exact hardware specifications, software dependencies, cryptographic checksums, random seeds, and step-by-step terminal instructions required to independently reproduce every metric, model checkpoint, and validation artifact in CrowdSense.

---

## 1. System & Environment Specifications

- **Operating System:** Windows 11 Home / Pro (x86_64)
- **Python Version:** Python 3.12.4
- **Hardware Profile:**
  - CPU: Intel Core i5 / i7 / Ryzen (Host workstation)
  - System Memory: 8.0 GB RAM
  - GPU / CUDA Acceleration: `False` (CPU-only execution environment)
- **Primary Dependencies (`requirements.txt`):**
  - `pydantic` >= 2.10.0 (Installed: `2.14.2`)
  - `xgboost` >= 2.0.0 (Installed: `3.4.1`)
  - `torch` >= 2.0.0 (Installed: `2.6.0+cpu`)
  - `torchvision` >= 0.15.0 (Installed: `0.21.0+cpu`)
  - `scikit-learn` >= 1.4.0 (Installed: `1.6.1`)
  - `pandas` >= 2.2.0 (Installed: `2.2.3`)
  - `numpy` >= 1.26.0 (Installed: `2.2.3`)
  - `scipy` >= 1.12.0 (Installed: `1.15.2`)
  - `pillow` >= 10.0.0 (Installed: `11.1.0`)
  - `pytest` >= 8.0.0 (Installed: `9.2.0`)
  - `ruff` >= 0.8.0 (Installed: `0.15.5`)

---

## 2. Dataset Cryptographic Checksums (SHA-256)

All datasets must match the following SHA-256 checksums before running training or feature extraction:

| Dataset File | File Path | Size (Bytes) | SHA-256 Checksum |
|---|---|---|---|
| Dublin Counter Metadata | `data/raw/footfall/dublin_counter_locations.csv` | 4,021 | `4bdf7a848070896b0a2dc00d8216e00de7e7a3b3e5ccb260942162c401acbe08` |
| Dublin Counts 2023 | `data/raw/footfall/dublin_footfall_2023.csv` | 3,152,396 | `55c93c30ce1b69c320cc9813d4aba89d067d00862b05073cab29f3ea6388d969` |
| Dublin Counts 2024 | `data/raw/footfall/dublin_footfall_2024.csv` | 2,930,924 | `4d1eb3e0055e1211b6c5b584eb5fba4799681cc7f200dde12ae74834e3b055f8` |
| Dublin Counts 2025 | `data/raw/footfall/dublin_footfall_2025.csv` | 2,624,121 | `e6238b27f6470e2fd6000d9dc030633845ae168ee06ed63246ab5d1fd6e32ad1` |
| Dublin Normalized Parquet | `data/processed/footfall/dublin_footfall_hourly.parquet` | 3,292,845 | `dae4e18e10eacd521816ba06da4cb2e214b83a2f6294eef64165f831ea944b17` |

---

## 3. Fixed Random Seeds & Split Boundaries

- **Global Random Seed:** `42` (configured across `train_test_split`, `XGBRegressor(random_state=42)`, `HistGradientBoostingRegressor(random_state=42)`).
- **Chronological Split Boundaries:**
  - **Train Period:** `2023-01-01 00:00:00` to `2024-12-31 23:00:00` (454,703 clean observations)
  - **Validation Period:** `2025-01-01 00:00:00` to `2025-06-30 23:00:00` (99,214 clean observations)
  - **Held-Out Test Period:** `2025-07-01 00:00:00` to `2025-12-31 23:00:00` (85,989 clean observations)

---

## 4. Step-by-Step Reproduction Instructions

### Step 1: Ingest and Normalize Dublin Footfall Data
Executes automated download from Smart Dublin, cryptographic validation, column filtering (excluding directional channels), and Parquet conversion:
```powershell
python -m src.data.footfall.ingest_dublin
```
*Expected Output:* Generates `data/processed/footfall/dublin_footfall_hourly.parquet` with **1,052,064 records** across 41 locations.

---

### Step 2: Train Multi-Horizon Footfall Forecasting Models
Computes zero-leakage causal features, trains multi-horizon XGBoost models ($h=1, 3, 6, 12, 24$), computes empirical residual quantiles, evaluates against seasonal baselines, and generates evaluation plots:
```powershell
python -m src.models.footfall.train
```
*Expected Output Artifacts:*
- Model Checkpoint: `artifacts/footfall/footfall_model.joblib`
- Features Manifest: `artifacts/footfall/footfall_features.json`
- Metrics Data: `artifacts/footfall/footfall_evaluation_metrics.json`
- Diagnostic Plots: `reports/footfall/forecast_actual_vs_pred.png`, `reports/footfall/forecast_residuals.png`

---

### Step 3: Run Pilot Crowd Vision Training
Validates PyTorch CSRNet training pipeline, continuous 2D Gaussian density generation, and count conservation:
```powershell
python -m src.models.crowd_vision.train
```
*Expected Output Artifacts:*
- Model Checkpoint: `artifacts/crowd_vision/csrnet_checkpoint.pth`
- Metadata: `artifacts/crowd_vision/crowd_vision_metadata.json`

---

### Step 4: Run Code Quality & Lint Checks
Verifies that all Python modules strictly adhere to PEP 8, modern type annotations, import ordering, and no unused variables:
```powershell
python -m ruff check src/ tests/
```
*Expected Output:* `All checks passed!`

---

### Step 5: Execute Complete Test Suite
Runs all 24 unit and integration tests across data ingestion, machine learning engines, and personalization modules:
```powershell
python -m pytest tests/ -v
```
*Expected Output:*
```text
====================== 24 passed, 1 warning in ~14s =======================
```
- `tests/test_data_ingestion.py`: 6 passed
- `tests/test_ml_engines.py`: 9 passed
- `tests/test_personalization.py`: 9 passed
