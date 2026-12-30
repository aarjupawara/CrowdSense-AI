# 01 — Project Overview

## 1. What Is CrowdSense?

**CrowdSense** (*"Know before you go. Go where you feel comfortable."*) is an AI-powered **personalized crowd-comfort intelligence platform**.  

Most crowd or foot-traffic tools only answer a generic numerical question: *"How many people are on this street right now?"* CrowdSense is built to answer a personal human decision question:

> *"Given the expected crowd conditions at this destination and **my individual sensory preferences**, will visiting this place right now feel comfortable for me — and if not, when is a calmer time to go?"*

Inside the repository (`README.md`, `backend/app/main.py`, `src/personalization/comfort_engine.py`, `frontend/src/`), CrowdSense combines:
1. **Real-world urban pedestrian forecasting** trained on Dublin City Council pedestrian counter data (2023–2025).
2. **Prototype computer vision crowd counting** using a PyTorch **CSRNet** neural network.
3. **Conversational preference discovery** that builds a structured `PersonalComfortProfile`.
4. **An explainable, deterministic comfort scoring engine** that produces personalized scores (`0–100`), human-readable reasons, and calmer alternative visiting windows.
5. **A full-stack web product** with a FastAPI REST backend, SQLAlchemy/Alembic persistence layer, JWT authentication, and a React 19 + TypeScript dashboard.

---

## 2. Why Was It Created & What Problem Does It Solve?

### The Real-World Problem
Two people standing on the exact same busy shopping street (for example, Grafton Street in Dublin at 1,450 pedestrians/hour) can have opposite experiences:
- A **sensory-sensitive or crowd-avoidant visitor** who needs personal physical space and quiet surroundings may experience stress, fatigue, or claustrophobia.
- An **energetic extrovert** visiting a lively market or nightlife quarter may find that same crowd vibrant and enjoyable.
- Even **the same person** wants different crowd levels depending on the **activity** (quiet morning coffee vs. lively evening market).

Generic "Busy / Not Busy" bars do not capture:
- Individual differences in crowd tolerance, physical buffer needs, acoustic noise tolerance, or queue patience.
- Activity-specific exceptions (quiet cafes vs. crowded concerts).
- Clear separation between **street footfall forecasts**, **single-photo visual estimates**, and **what factors are missing** (e.g., real-time indoor decibel levels or live indoor room occupancy).

### Why This Project Evolved Beyond Its Original Prototype
According to Git commit `47c53e3` and archived code in `legacy/`, the project started as a small student-style Flask + Random Forest classifier trained on a synthetic 1,000-row CSV (`legacy/data/context_crowd_comfort.csv`) with hardcoded ambient weather/temperature guesses. CrowdSense was architected to replace that synthetic demo with:
- Real public city sensor telemetry (Smart Dublin Open Data, CC-BY 4.0).
- Scientifically valid chronological time-series splitting (no future data leakage).
- Genuine multi-user accounts, persistent storage, and an interactive SaaS frontend.

---

## 3. Main Objectives & Project Concept

The platform concept separates **objective crowd measurement** from **subjective human comfort**, then merges them transparently:

1. **Objective Forecasting (Engine 1 — Footfall Forecasting):**  
   Forecast future hourly pedestrian flow at verified Dublin street corridors (`1h, 3h, 6h, 12h, 24h`) using past lag features and cyclical calendar patterns, paired with empirical confidence intervals (`q10` / `q90`).
2. **Visual Scene Estimation (Engine 2 — Crowd Vision, Prototype):**  
   Allow users to upload a crowd image to estimate visible head count and visualize density distribution as a heatmap overlay, while clearly disclosing `PROTOTYPE` calibration status.
3. **Personalization Layer (Engine 3 — Comfort Intelligence):**  
   Capture a user's personal comfort baseline via guided chat or profile sliders, store provenance (`explicit_answer` vs. `user_manual_edit`) and skipped `unknown_fields` honestly, and compute deterministic `0–100` comfort match scores and calmer-hour recommendations.
4. **Honest Boundaries & Scientific Transparency:**  
   Never pretend historical data (ending `2025-12-31`) is live telemetry; never pretend street line-crossing counts equal indoor cafe seating occupancy; never fabricate missing sensors like acoustic decibels or queue wait times.

---

## 4. Intended Audience

Evidence from `src/personalization/question_strategy.py`, `frontend/src/pages/public/LandingPage.tsx`, and `README.md` shows CrowdSense targets:
- **Sensory-sensitive individuals & neurodivergent visitors** who plan outings around predictable personal space, noise, and wait times.
- **Everyday urban visitors, shoppers, diners, and commuters** in Dublin corridors deciding between peak retail hours and calmer off-peak windows.
- **Technical portfolio reviewers / engineering evaluators** assessing an end-to-end ML + FastAPI + SQLAlchemy + React TypeScript system.

---

## 5. Major Functional & Technical Requirements

| Category | Requirement Evidence in Repository |
|---|---|
| **Real Data Forecasting** | Ingest official Smart Dublin hourly CSVs (`2023–2025`), avoid future leakage, beat persistence/seasonal naive baselines (`src/models/footfall/train.py`). |
| **Visual Density Pipeline** | Implement CSRNet architecture, Gaussian density map count conservation, and heatmap API response (`src/models/crowd_vision/`). |
| **Personalized Scoring** | Produce distinct comfort scores for distinct personas under identical crowd conditions (`tests/test_personalization.py:116`). |
| **Secure Multi-User Backend** | Provide modular FastAPI v1 API, Argon2id password hashing, JWT access/refresh rotation with replay detection, and cross-user `403` isolation (`backend/app/core/security.py`). |
| **Dual-Mode Database** | Zero-config SQLite (`crowdsense_dev.db`) in local development with auto-migrations; strict PostgreSQL 16 requirement in production (`backend/app/core/config.py`). |
| **Modern Web Frontend** | 12-route React + TypeScript + Tailwind SPA with route guards, Recharts forecasts, comfort gauge, image dropzone, and offline Mock Mode (`frontend/src/`). |

---

## 6. Expected Final Output

When fully integrated and running, the end product delivers:
1. A web application at `http://localhost:5173` backed by FastAPI at `http://localhost:8000/api/v1`.
2. Personalized user accounts where each user completes conversational onboarding once, adjusts sensory sliders anytime, bookmarks favorite Dublin corridors, checks comfort scores for planned visits, inspects 1–24h footfall forecasts, uploads crowd photos for prototype density heatmaps, and logs post-visit feedback.
3. Reproducible CLI pipelines (`src/`) that regenerate parquet datasets, EDA charts, multi-horizon model metrics, and model artifacts.
