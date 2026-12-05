# CrowdSense — Master Project Deployment Readiness Report

**Auditor:** Senior Cloud & DevOps Architect, Full-Stack QA Lead  
**Date:** November 2026  
**Project:** CrowdSense — Your Personal Crowd Comfort Assistant  
**Status:** **ASSESSED & ROADMAPPED FOR PHASE 7**

---

## 1. Executive Deployment Readiness Assessment

The CrowdSense software architecture is well-structured and modular, but the repository currently lacks the DevOps infrastructure (Dockerfiles, cloud manifests, storage buckets, and CI/CD pipelines) required for public cloud deployment.

### Readiness Rating: **35% (Pre-Deployment Phase)**
- **Code Readiness:** **95%** (FastAPI backend, React 19 frontend, and ML models are built and functional).
- **Configuration Readiness:** **60%** (Environment variables and Pydantic settings are defined, but production `.env` files are missing).
- **Containerization Readiness:** **20%** (`docker-compose.yml` defines only a dev database; application Dockerfiles are missing).
- **Infrastructure & Hosting Readiness:** **10%** (No cloud accounts, database instances, or domains currently provisioned).
- **CI/CD Automation Readiness:** **0%** (No GitHub Actions or automated deployment pipelines exist).

---

## 2. Infrastructure Requirements Matrix

| Layer | Recommended Cloud Provider | Technical Requirements | Purpose in CrowdSense |
|---|---|---|---|
| **Frontend SPA** | **Vercel** / **Cloudflare Pages** | Node.js 20+, SPA rewrite rules (`/*` $\to$ `/index.html`), SSL/TLS | Hosts minified React 19 + Vite bundle; global CDN caching. |
| **Backend REST API** | **Render** / **Railway** / **Fly.io** | Python 3.12, 1 vCPU, 2 GB RAM (for ML memory), Uvicorn/Gunicorn | Hosts FastAPI application, ML inference pipelines, and JWT auth. |
| **Relational Database** | **Neon** / **Supabase** / **AWS RDS** | PostgreSQL 16, Connection Pooling (PgBouncer), SSL enforced | Persistent storage for users, profiles, conversations, feedback. |
| **ML Artifact Storage** | **AWS S3** / **Cloudflare R2** | Public/Presigned URL access, 250 MB storage | Hosts 195 MB `csrnet_checkpoint.pth` and `footfall_model.joblib`. |
| **Temporary Uploads** | **Local Ephemeral** / **S3 Bucket** | 10 MB per upload, 1-hour lifecycle purge | Staging uploaded user crowd images for CSRNet head counting. |
| **DNS & Security** | **Cloudflare** | Custom domain, automated HTTPS/TLS, DDoS mitigation | Provides branded custom domain (e.g. `crowdsense.ai`). |

---

## 3. Containerization Audit & Missing Artifacts

### 3.1 Current Status: `docker-compose.yml`
The current `docker-compose.yml` contains only a development database:
```yaml
services:
  db:
    image: postgres:16-alpine
    container_name: crowdsense_postgres
    ports:
      - "127.0.0.1:5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
```
**Deficiency:** It lacks definitions for the `backend` and `frontend` services and cannot be used for unified containerized deployment.

### 3.2 Missing Production Container Files:

#### 1. `backend/Dockerfile` (Required for Phase E)
```dockerfile
# Multi-stage production build for FastAPI backend
FROM python:3.12-slim AS builder
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.12-slim AS runner
WORKDIR /app
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
COPY --from=builder /root/.local /home/appuser/.local
ENV PATH=/home/appuser/.local/bin:$PATH
COPY --chown=appuser:appuser backend/ ./backend/
COPY --chown=appuser:appuser src/ ./src/
COPY --chown=appuser:appuser artifacts/ ./artifacts/
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD curl -f http://localhost:8000/health || exit 1
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. `frontend/Dockerfile` (Required for Phase E)
```dockerfile
# Multi-stage production build for React 19 Vite SPA
FROM node:24-alpine AS builder
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM nginx:alpine AS runner
COPY --from=builder /app/dist /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### 3. `frontend/nginx.conf` (Required for SPA client-side routing)
```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 4. Production Environment Configuration Checklist

### 4.1 Backend Environment Variables (`.env.production`)
- `ENVIRONMENT=production`
- `DEBUG=False`
- `APP_PORT=8000`
- `APP_HOST=0.0.0.0`
- `SECRET_KEY=<32-byte-cryptographically-secure-random-token>`
- `JWT_SECRET_KEY=<64-byte-cryptographically-secure-random-token>`
- `DATABASE_URL=postgresql+psycopg://<user>:<password>@<db-host>:5432/<dbname>?sslmode=require`
- `CORS_ORIGINS=["https://crowdsense.app","https://www.crowdsense.app"]`
- `LOG_LEVEL=INFO`
- `LLM_PROVIDER=gemini` (or `mock` for deterministic test mode)
- `LLM_API_KEY=<secure-cloud-key>`

### 4.2 Frontend Environment Variables (`frontend/.env.production`)
- `VITE_API_BASE_URL=https://api.crowdsense.app/api/v1`
- `VITE_ENABLE_MOCK_MODE=false`

---

## 5. Security & Compliance Deployment Gates

1. **HTTPS / TLS Enforcement:**
   - Both API and Frontend must serve traffic exclusively over HTTPS with HTTP/2 enabled.
   - SSL certificates auto-provisioned via Cloudflare or Let's Encrypt.
2. **CORS Hardening:**
   - Production backend must restrict `CORS_ORIGINS` strictly to the verified frontend domain; wildcard `*` must remain forbidden.
3. **Database SSL:**
   - The production PostgreSQL connection string must enforce `sslmode=require`.
4. **Non-Root Execution:**
   - Application containers must run under an unprivileged user (`appuser` UID 1000).
5. **Secrets Management:**
   - Zero credentials in repository code or Docker images. Injected at runtime via cloud secret managers (e.g. Render Environment Secrets, Vercel Environment Variables).
6. **Cascading Right to Erasure (GDPR):**
   - Verified `DELETE /api/v1/auth/me` cascades through all user-linked database records.

---

## 6. Pre-Deployment Verification Checklist

- [ ] **Database Migration Execution:** Run `alembic upgrade head` against the target production database.
- [ ] **ML Checkpoint Verification:** Verify `artifacts/footfall/footfall_model.joblib` and `artifacts/crowd_vision/csrnet_checkpoint.pth` are bundled or downloaded on container start.
- [ ] **Health Endpoint Probe:** Verify `GET /health` returns HTTP 200 `{"status": "healthy"}`.
- [ ] **Readiness Gate Probe:** Verify `GET /ready` returns HTTP 200 with both model flags initialized.
- [ ] **End-to-End Auth Test:** Execute a test registration, login, and profile creation on the live deployed URL.
- [ ] **Mock Mode Guard:** Verify that `VITE_ENABLE_MOCK_MODE=false` in the production frontend bundle.

---

## 7. Recommended Deployment Topology

```mermaid
flowchart TD
    Client["Browser / Mobile Client"]
    Cloudflare["Cloudflare CDN & Edge DNS (crowdsense.app)"]
    Vercel["Frontend: Vercel / Nginx (React 19 SPA)"]
    API["Backend: Render / Railway (FastAPI + ML)"]
    DB[("Database: Neon / AWS RDS (PostgreSQL 16)")]
    Bucket[("Storage: AWS S3 / Cloudflare R2 (ML Weights)")]

    Client -->|HTTPS / WSS| Cloudflare
    Cloudflare -->|Static HTML/JS/CSS| Vercel
    Cloudflare -->|API Requests (/api/v1/*)| API
    API -->|SQL over TLS (Port 5432)| DB
    API -->|Fetch Weights (Startup)| Bucket
```
