# CrowdSense AI — Final GitHub Readiness Audit

**Audit Date:** 2026-12-05  
**Repository Workspace:** `c:\Users\AARJU\OneDrive\Desktop\Projects\Crawd Predication`  
**Local HEAD Commit:** `a6c735b` (`"Implement CrowdSense AI full-stack platform and Phase A improvements"`)  
**GitHub Readiness Verdict:** `NEEDS WORK` (Safe regarding leaked secrets, **NOT SAFE** to push blindly right now due to `149` missing working-tree files, outdated remote branches, missing `LICENSE`, duplicate `.gitignore` entries, and incomplete `requirements.txt`)

---

## 1. Executive Summary

CrowdSense AI does **not** contain real API keys, tokens, passwords, or `.env` secrets tracked in Git. However, publishing or pushing the repository in its exact current state is **NOT RECOMMENDED** until critical repository hygiene, missing-file, dependency, and documentation alignment items are resolved.

Key blockers before a clean GitHub push:
1. **149 files tracked in commit `a6c735b` are currently missing/deleted (` D`) from the working directory**, making the live workspace unrunnable and dangerous to stage carelessly (`git add -A` would commit deletions of `backend/`, `frontend/`, `.gitignore`, `.env.example`, `docker-compose.yml`, and `artifacts/footfall/`).
2. **Remote branches are out of sync:** `origin/main` (`88f7c58`) and `crowdsense-ai/main` (`f443deb`) trail local `HEAD` (`a6c735b`), and two separate GitHub remotes exist (`origin` and `crowdsense-ai`).
3. **Model & environment reproducibility gaps:** `requirements.txt` omits required backend runtime/tooling packages (`argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, `ruff`), and no `LICENSE` file exists in the repository root.
4. **Repository hygiene issues:** `.gitignore` in `a6c735b` has duplicated ignore blocks (lines 79–122), `PROJECT_COMPLETE_DOCUMENTATION/` is untracked from an earlier session, and legacy pickle history exists in commit `47c53e3` (`saved_models/comfort_model_improved.pkl`, 8,026,134 bytes).

---

## 2. Detailed GitHub Publishing Checks

| # | Check Area | Status | Evidence & Findings |
| :--- | :--- | :--- | :--- |
| 1 | **Secrets & Credentials Scan** | `PASS` | `git grep` across tracked files shows zero real API keys or secrets. Only placeholder/dev values appear (`change_me`, `crowdsense_dev_super_secret_jwt_key_2026_change_in_production`, blank `LLM_API_KEY`). |
| 2 | **`.env` & Local Config Safety** | `PARTIAL` | `.env*` is ignored by `.gitignore` in `a6c735b`, and `frontend/.env` (`75` bytes) is untracked/ignored. However, root `.gitignore` and `.env.example` are currently deleted (` D`) on disk vs `HEAD`. |
| 3 | **Large Files (>50 MB / >100 MB GitHub Limit)** | `NEEDS WORK` | `artifacts/crowd_vision/csrnet_checkpoint.pth` is **186.16 MB** (`195,203,707` bytes), exceeding GitHub's 100 MB hard per-file limit. It is ignored in `a6c735b`'s `.gitignore`, so it is NOT in `HEAD`, but users cloning from GitHub will lack CV weights unless provided via Releases/LFS/download script. |
| 4 | **Medium Binary / Data Artifacts in Git** | `NEEDS WORK` | Committed in `a6c735b`: `data/processed/footfall/dublin_footfall_hourly.parquet` (`3.14 MB` / `3,292,845` bytes) and `artifacts/footfall/footfall_model.joblib` (`0.70 MB` / `729,776` bytes). Both are deleted on disk right now (` D`). Note `.gitignore` pattern `data/processed/*.parquet` does **not** match `data/processed/footfall/*.parquet`. |
| 5 | **`.gitignore` Completeness & Cleanliness** | `NEEDS WORK` | In `a6c735b`, `.gitignore` (`122` lines) properly excludes `crowdsense_dev.db` (`152 KB` on disk), `.env*`, `data/raw/`, `data/interim/`, `frontend/node_modules/`, `frontend/dist/`, `*.pkl`, `*.log`, `__pycache__/`, and `artifacts/crowd_vision/csrnet_checkpoint.pth`. However, lines `79–122` duplicate earlier rules, and `.gitignore` itself is deleted on disk. |
| 6 | **Working Tree vs `HEAD` Consistency** | `FAIL` | `149` files from commit `a6c735b` are deleted on disk (` D`), breaking `backend/`, `frontend/`, `docker-compose.yml`, and `artifacts/footfall/`. Staging/committing now would destroy the project on remote. |
| 7 | **Remote Repository Alignment** | `NEEDS WORK` | Two remotes exist: `origin` (`https://github.com/aarjupawara/crowd-prediction-system.git` at `88f7c58`) and `crowdsense-ai` (`https://github.com/aarjupawara/CrowdSense-AI.git` at `f443deb`), plus four `backup-*` branches at `88f7c58`. Decide the canonical public repo before pushing. |
| 8 | **Dependency Manifest (`requirements.txt` & `frontend/package.json`)** | `NEEDS WORK` | `requirements.txt` (lines 1–37) is missing `argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, and `ruff`. Fresh `pip install -r requirements.txt` will fail backend startup/tests unless fixed. `frontend/package.json` is currently missing on disk (` D` vs `a6c735b`). |
| 9 | **`README.md` Accuracy** | `PASS` | Root `README.md` was updated on Dec 5 with 16 accurate sections, documented limitations (single-horizon `h1` joblib artifact, mock-mode defaults, blocked Postgres integration, uncalibrated CSRNet sample), and reproducible setup instructions. |
| 10 | **`LICENSE` & Attribution** | `FAIL` | No `LICENSE` file exists in the repository root (`Test-Path LICENSE` = `False`). Dublin Smart City datasets require CC-BY 4.0 attribution (already noted in `README.md`), and the codebase needs an explicit license (e.g., MIT). |

---

## 3. Large Files & Artifact Inventory (Disk & Git)

### A. Files > 1 MB Currently on Disk
| File Path | Size | Git Status vs `a6c735b` | GitHub Action |
| :--- | :--- | :--- | :--- |
| `artifacts/crowd_vision/csrnet_checkpoint.pth` | **186.16 MB** (`195,203,707` B) | Ignored by `.gitignore` | **NEVER push directly to Git** (>100 MB hard limit). Use GitHub Releases, Git LFS, or document download/training command. |
| `legacy/models/comfort_model_improved.pkl` | `7.65 MB` | Ignored by `*.pkl` | Keep ignored. (Note: `47c53e3` in historical commits had `saved_models/comfort_model_improved.pkl` at `8,026,134` bytes.) |
| `data/raw/footfall/dublin_footfall_2023.csv` | `3.01 MB` | Ignored by `data/raw/` | Keep ignored; document download/ingestion step. |
| `data/raw/footfall/dublin_footfall_2024.csv` | `2.8 MB` | Ignored by `data/raw/` | Keep ignored. |
| `data/raw/footfall/dublin_footfall_2025.csv` | `2.5 MB` | Ignored by `data/raw/` | Keep ignored. |
| `frontend/dist/assets/index-CBDB8SrC.js` | `1.04 MB` | Ignored by `frontend/dist/` | Keep ignored build output. |

### B. Tracked Artifacts in `a6c735b` (Deleted on Disk ` D`)
| File Path | Size in `a6c735b` | Recommendation |
| :--- | :--- | :--- |
| `data/processed/footfall/dublin_footfall_hourly.parquet` | `3.14 MB` (`3,292,845` B) | Restore from `HEAD`. Either keep committed (`< 5 MB`, enables tests/training out of the box) or ignore `data/processed/footfall/*.parquet` and require running `python -m src.data.footfall.ingest_dublin`. |
| `artifacts/footfall/footfall_model.joblib` | `0.70 MB` (`729,776` B) | Restore from `HEAD`. Safe size to commit so forecasting endpoints and `pytest tests/` pass out of the box without retraining first. |
| `legacy/data/context_crowd_comfort.csv` | `139.7 KB` | Keep or archive cleanly in `legacy/`. |

### C. Local Runtime Files That Must Stay Ignored
- `crowdsense_dev.db` (`152 KB` SQLite database on disk)
- `frontend/.env` (`75` bytes)
- `frontend/node_modules/`, `frontend/dist/`
- `.pytest_cache/`, `.ruff_cache/`, `__pycache__/`

---

## 4. Exact File & Repo Hygiene Issues to Fix Before Pushing

1. **Do NOT commit current deletions:** Run `git restore .` (only after user approval) to recover all 149 files tracked in `a6c735b`.
2. **Clean up `.gitignore`:** Deduplicate lines 79–122 once restored, keep `.env*`, `*.db`, `*.pkl`, `artifacts/crowd_vision/csrnet_checkpoint.pth`, `frontend/dist/`, `frontend/node_modules/`, `data/raw/`, `data/interim/`, and clarify rule `data/processed/footfall/*.parquet` if opting not to track parquet files.
3. **Sync `requirements.txt`:** Add `argon2-cffi`, `PyJWT`, `psycopg`, `aiosqlite`, and `ruff` so `pip install -r requirements.txt` supports full backend + SQLite/Postgres + linting without missing packages.
4. **Resolve runtime integration bugs (`C1`–`C5` in `FINAL_REMAINING_TASKS.md`):** Ensure `backend` + `frontend` work in live mode (`VITE_ENABLE_MOCK_MODE=false`), all `pytest` and Vitest suites pass, and `frontend/` builds cleanly.
5. **Add `LICENSE` file:** Add standard MIT (or chosen open-source) `LICENSE` alongside existing CC-BY 4.0 attribution for Smart Dublin footfall data.
6. **Clean up untracked clutter / branches:**
   - Decide whether `PROJECT_COMPLETE_DOCUMENTATION/` and `reports/` belong on `main` or a `docs/` folder.
   - Verify whether `legacy/` should remain for historical context or be clearly labeled.
   - Standardize on one GitHub remote (`crowdsense-ai` vs `origin`) before pushing.

---

## 5. Safe GitHub Publishing Checklist

Complete these steps **in order** before executing `git push`:

- [ ] **1. Restore workspace:** Recover the `149` missing files from `HEAD` (`a6c735b`) and verify `git status` shows no accidental deletions.
- [ ] **2. Fix dependencies & code:** Update `requirements.txt`, fix the `6` frontend/backend contract mismatches, wire `onboarding`/`profiles`/`feedback` routers to DB repositories, and fix `PostgresProfileRepository` `MODERATE_WAIT` typo.
- [ ] **3. Run full test & lint gates after fixes:**
  - `python -m ruff check src/ tests/ backend/`
  - `python -m pytest tests/ backend/tests -v`
  - `npm --prefix frontend test -- --run`
  - `npm --prefix frontend run build`
- [ ] **4. Deduplicate `.gitignore` & verify ignored files:** Confirm `crowdsense_dev.db`, `frontend/.env`, `artifacts/crowd_vision/csrnet_checkpoint.pth`, `data/raw/`, `data/interim/`, `node_modules/`, and `frontend/dist/` do **not** show in `git status --short`.
- [ ] **5. Verify no file > 50 MB is staged:** Check staged objects before commit (`csrnet_checkpoint.pth` is `186.16 MB` and MUST stay untracked/ignored or be uploaded as a Release asset).
- [ ] **6. Add `LICENSE`:** Create root `LICENSE` file.
- [ ] **7. Verify zero secrets:** Run `git diff --cached` and inspect all `.env.example` placeholders.
- [ ] **8. Commit & push cleanly:** Push to the chosen GitHub remote (`crowdsense-ai` or `origin`) only after all gates pass.
