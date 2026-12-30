# CrowdSense — Master Project Documentation Index

**Project Name:** CrowdSense (*"Know before you go. Go where you feel comfortable."*)  
**Documentation Audit Date:** December 5, 2026  
**Audited Git Commit Baseline:** `a6c735b` (`main`) + Live Workspace State (December 5, 2026)  
**Purpose:** Complete zero-to-current technical encyclopedia, code audit, architecture guide, and developer handover knowledge base.

> [!WARNING]
> **Critical Workspace Alert (December 5, 2026):**  
> At `10:26:54 +0530` on December 5, 2026, all 269 project source files were committed to local Git commit `a6c735b`. Shortly afterward (`~10:28`), **149 of those tracked files were deleted from the working directory on disk** (from `.env.example` alphabetically through `frontend/src/pages/profile/ProfileManagementPage.tsx`). Because `a6c735b` exists locally in `.git`, no source code was permanently lost, and this audit documents **both** the complete system preserved in `a6c735b` and the exact live working-tree status on disk. See [`13_BUGS_AND_MISSING_FEATURES.md`](./13_BUGS_AND_MISSING_FEATURES.md) and [`14_TESTING_AND_VERIFICATION.md`](./14_TESTING_AND_VERIFICATION.md) before running commands.

---

## How to Navigate This Documentation

If you are **new to CrowdSense**, read **01 -> 02 -> 05 -> 07 -> 11**.  
If you are a **developer taking over the codebase**, read **03 -> 06 -> 09 -> 10 -> 13 -> 16 -> 17**.  
If you are an **AI agent resuming work**, start with [`17_COMPLETE_PROJECT_KNOWLEDGE_BASE.md`](./17_COMPLETE_PROJECT_KNOWLEDGE_BASE.md) and [`13_BUGS_AND_MISSING_FEATURES.md`](./13_BUGS_AND_MISSING_FEATURES.md).

---

## Complete Document Directory

| # | Document | Covers Phases | What You Will Learn |
|---|---|---|---|
| **00** | [`MASTER_INDEX.md`](./MASTER_INDEX.md) | Index | Navigation map and reading order across all 17 engineering documents. |
| **01** | [`01_PROJECT_OVERVIEW.md`](./01_PROJECT_OVERVIEW.md) | Phase 2 | Vision, core problem solved, target users, major requirements, and expected final product. |
| **02** | [`02_PROJECT_ORIGIN_AND_HISTORY.md`](./02_PROJECT_ORIGIN_AND_HISTORY.md) | Phases 1 & 10 | Full evolution from the July 2026 synthetic Flask/RandomForest prototype (`legacy/`) through Phases 1–6 and Phase A, separating Git-verified history from report logs. |
| **03** | [`03_COMPLETE_FILE_STRUCTURE.md`](./03_COMPLETE_FILE_STRUCTURE.md) | Phase 1 | Every directory and file across root, `src/`, `backend/`, `frontend/`, `data/`, `artifacts/`, `legacy/`, `tests/`, and `reports/`, including disk vs. commit `a6c735b` status. |
| **04** | [`04_TECHNOLOGY_STACK.md`](./04_TECHNOLOGY_STACK.md) | Phase 3 | Every language, framework, ML library, database, auth tool, and frontend library — what it does, why it was chosen, and where it lives. |
| **05** | [`05_SYSTEM_ARCHITECTURE.md`](./05_SYSTEM_ARCHITECTURE.md) | Phase 4 | Full-stack architecture, layers, ML engines, security boundaries, and Mermaid diagrams (system, flow, data, ERD, feature interaction). |
| **06** | [`06_FILE_BY_FILE_EXPLANATION.md`](./06_FILE_BY_FILE_EXPLANATION.md) | Phase 5 | Detailed file-by-file breakdown of `src/`, `backend/`, `frontend/`, `legacy/`, configs, and tests with classes, inputs/outputs, and completion status. |
| **07** | [`07_FEATURES_AND_IMPLEMENTATION.md`](./07_FEATURES_AND_IMPLEMENTATION.md) | Phase 6 | Deep investigation of every user and AI feature: internal logic, files involved, APIs, inputs/outputs, and honest status. |
| **08** | [`08_COMPLETE_EXECUTION_WORKFLOW.md`](./08_COMPLETE_EXECUTION_WORKFLOW.md) | Phase 7 | Exact runtime trace from startup, migrations, login, JWT refresh, onboarding, forecasting, vision upload, and comfort scoring. |
| **09** | [`09_DATABASE_DOCUMENTATION.md`](./09_DATABASE_DOCUMENTATION.md) | Phase 8 (DB) | SQLite/PostgreSQL dual-mode engine, all 8 SQLAlchemy ORM models, relationships, Alembic migration, repository adapters, and CRUD audit. |
| **10** | [`10_API_DOCUMENTATION.md`](./10_API_DOCUMENTATION.md) | Phase 8 (API) | All 37 registered FastAPI routes (34 under `/api/v1` + 3 root), HTTP methods, schemas, middleware, error envelopes, and auth behavior. |
| **11** | [`11_COMMANDS_AND_SETUP_GUIDE.md`](./11_COMMANDS_AND_SETUP_GUIDE.md) | Phase 9 | Exact commands to restore the working tree, install dependencies, configure `.env`, run backend/frontend/PostgreSQL, test, build, and debug. |
| **12** | [`12_COMPLETED_WORK.md`](./12_COMPLETED_WORK.md) | Phase 10 | Structured ledger of all verified completed engineering work across ML, Personalization, Backend, Database, Auth, Frontend, and Local Runtime. |
| **13** | [`13_BUGS_AND_MISSING_FEATURES.md`](./13_BUGS_AND_MISSING_FEATURES.md) | Phase 11 | Severity-ranked technical audit: working-tree file loss, 6 live frontend↔backend contract mismatches, 3 endpoints still using RAM repos, dependency gaps, and CSRNet/LLM status. |
| **14** | [`14_TESTING_AND_VERIFICATION.md`](./14_TESTING_AND_VERIFICATION.md) | Phase 12 | Exact observed test results (Dec 4 full pass vs. Dec 5 current disk results), linter/typecheck results, and uncovered test areas. |
| **15** | [`15_FINAL_PROJECT_RESULTS.md`](./15_FINAL_PROJECT_RESULTS.md) | Phase 13 | Evidence-based status classification (`COMPLETED`, `PARTIALLY COMPLETED`, `NOT IMPLEMENTED`, `BROKEN`, `NEEDS VERIFICATION`, `PLANNED`) and realistic completion assessment. |
| **16** | [`16_FUTURE_ROADMAP.md`](./16_FUTURE_ROADMAP.md) | Phase 14 | Step-by-step prioritized plan to restore disk state, fix integration bugs, wire live DB repos, deploy to cloud PostgreSQL, and publish safely to GitHub. |
| **17** | [`17_COMPLETE_PROJECT_KNOWLEDGE_BASE.md`](./17_COMPLETE_PROJECT_KNOWLEDGE_BASE.md) | Phase 15 | Self-contained onboarding bible for any future human developer or AI assistant to continue work without re-auditing the repository. |
