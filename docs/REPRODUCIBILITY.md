# CrowdSense AI — Reproducibility & Backup Restoration Guide

---

## 1. Prerequisites
- **Git (`>= 2.30`)** + **Git LFS (`>= 3.0`, verified with `git-lfs/3.6.1`)**
- **Python `3.12+`** (verified with Python `3.12.4`)
- **Node.js `20+` & npm `10+`** (verified with Node `v24.12.0`, npm `11.6.2`)
- *(Optional for production Postgres testing)* Docker Desktop or PostgreSQL `16`

---

## 2. Full Restoration From GitHub Backup

If local datasets, models, or the repository folder were removed to free disk space, restore everything cleanly from GitHub (`https://github.com/aarjupawara/CrowdSense-AI.git`):

```powershell
# 1. Install Git LFS hooks once on the machine
git lfs install

# 2. Clone the repository (automatically pulls tracked Git + Git LFS datasets & models)
git clone https://github.com/aarjupawara/CrowdSense-AI.git
cd CrowdSense-AI

# 3. Verify LFS binary objects (models & Parquet) are full files, not 130-byte pointers
git lfs pull
git lfs ls-files
```

Verify file integrity against `BACKUP_MANIFEST.csv`:
```powershell
python -c "import csv, hashlib, pathlib; bad=[r['relative_path'] for r in csv.DictReader(open('BACKUP_MANIFEST.csv')) if hashlib.sha256(pathlib.Path(r['relative_path']).read_bytes()).hexdigest()!=r['sha256_checksum']]; print('MISMATCHES:', len(bad), bad[:10])"
```

---

## 3. Environment Setup

### Python Virtual Environment & Dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install core ML, backend, auth, DB drivers & pytest runtime dependencies
python -m pip install -r requirements.txt

# Install development/lint tools (ruff)
python -m pip install -r requirements-dev.txt
```

### Frontend Dependencies
```powershell
npm --prefix frontend install
```

### Environment Variables
```powershell
Copy-Item .env.example .env
Copy-Item frontend/.env.example frontend/.env
```
- **Local Development Mode (`APP_ENV=development`):** Automatically uses `sqlite:///./crowdsense_dev.db` and runs Alembic `upgrade head` on startup (`backend/app/main.py`).
- **Production Mode (`APP_ENV=production`):** Requires an explicit non-SQLite `DATABASE_URL` (`postgresql+psycopg://...`) and must replace `JWT_SECRET_KEY`.

---

## 4. Reproducing Data Processing, Training & Verification

```powershell
# 1. Re-generate processed Parquet from raw 2023-2025 Dublin CSVs
python -m src.data.footfall.ingest_dublin

# 2. Re-run EDA charts & metrics JSONs
python -m src.data.footfall.footfall_eda

# 3. Re-train XGBoost footfall models & evaluation metrics (CPU, ~1-2 min)
python -m src.models.footfall.train

# 4. Run CSRNet calibration prototype training on sample_qnrf (CPU, ~2 min)
python -m src.models.crowd_vision.train

# 5. Run automated tests & linters
python -m pytest tests/ -v
python -m pytest backend/tests/ -v
python -m ruff check src/ backend/ tests/
npm --prefix frontend test -- --run
npm --prefix frontend run lint
npm --prefix frontend run build
```

---

## 5. Starting the Full Stack Locally

```powershell
# Terminal 1 — FastAPI Backend (http://127.0.0.1:8000)
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — React + Vite Frontend (http://localhost:5173)
npm --prefix frontend run dev
```

*(Note on current runtime behavior: `VITE_ENABLE_MOCK_MODE=false` hits the real backend where 6 DTO/enum mismatches remain documented in [FINAL_REMAINING_TASKS.md](../reports/FINAL_REMAINING_TASKS.md); set `VITE_ENABLE_MOCK_MODE=true` in `frontend/.env` strictly for offline UI walkthroughs.)*
