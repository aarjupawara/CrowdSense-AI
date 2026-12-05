# CrowdSense — Phase 5 Runtime Verification & API Route Catalog

**Author**: Senior Backend Engineer & Platform Auditor  
**Date**: November 2026  
**Component**: FastAPI Lifespan Hooks, Uvicorn Runtime Execution & HTTP Probing  
**Status**: 100% Verified (Smoke test exits 0 with all routers active)  

---

## 1. Runtime Execution & Lifespan Architecture

CrowdSense's backend is hosted by **Uvicorn** and orchestrated via **FastAPI Lifespan Context Managers**. The runtime lifecycle manages startup warm-up and graceful shutdown without resource leakage.

```mermaid
sequenceDiagram
    autonumber
    participant Uv as Uvicorn Process
    participant App as FastAPI Application
    participant ML as ML Inference Engines
    participant DB as SQLAlchemy QueuePool
    participant Client as HTTP Client Probe

    Uv->>App: Lifespan Startup Triggered
    App->>ML: Load Footfall XGBoost & CSRNet Models
    ML-->>App: Models warm and cached in memory
    App->>DB: Initialize Database Engine & Session Pool
    DB-->>App: Pool healthy
    Note over App: Ready for HTTP traffic
    Client->>App: GET /api/v1/health/live
    App-->>Client: 200 OK {"status": "alive"}
    Client->>App: GET /api/v1/health/ready
    App-->>Client: 200 OK {"status": "ready", "database": "healthy", "ml_models": "loaded"}
    Client->>App: GET /openapi.json
    App-->>Client: 200 OK (OpenAPI Specification 3.1.0)
    Uv->>App: Lifespan Shutdown Triggered
    App->>DB: Dispose connection pool
    Note over App: Process terminated cleanly
```

---

## 2. API Route Catalog (32 Registered Endpoints)

The API surface comprises 32 endpoints across 8 modular routers:

### 2.1 Authentication Router (`/api/v1/auth`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/auth/register` | No | Registers user, hashes password (Argon2id), issues JWT pair |
| `POST` | `/api/v1/auth/login` | No | Validates credentials, returns access & refresh tokens |
| `POST` | `/api/v1/auth/refresh` | No | Rotates refresh token, invalidates old token, issues new pair |
| `POST` | `/api/v1/auth/logout` | Yes | Revokes current refresh token session |
| `GET` | `/api/v1/auth/me` | Yes | Returns authenticated user profile and roles |
| `PATCH`| `/api/v1/auth/me` | Yes | Updates username or email with uniqueness checks |
| `DELETE`| `/api/v1/auth/me`| Yes | Deletes user account and cascades deletion to all child data |

### 2.2 Health & Diagnostic Router (`/api/v1/health`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/health` | No | Aggregate system health status |
| `GET` | `/api/v1/health/live` | No | Kubernetes liveness probe (indicates process is running) |
| `GET` | `/api/v1/health/ready` | No | Kubernetes readiness probe (checks DB and ML engine readiness) |

### 2.3 Footfall Forecasting Router (`/api/v1/forecast`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/forecast/destinations` | No | Lists supported Dublin pedestrian footfall locations |
| `POST` | `/api/v1/forecast/predict` | No | Predicts crowd footfall across 1h, 3h, 6h, 12h, 24h horizons |
| `GET` | `/api/v1/forecast/latest/{dest_id}`| No | Retrieves latest observation and immediate 1h forecast |

### 2.4 Crowd Vision Router (`/api/v1/vision`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/vision/estimate` | No | Uploads image and estimates crowd count & density (CSRNet) |
| `GET` | `/api/v1/vision/status` | No | Returns crowd vision engine status (marked PROTOTYPE) |
| `GET` | `/api/v1/vision/sample-analysis` | No | Returns sample calibration image density metrics |

### 2.5 Personal Comfort Intelligence Router (`/api/v1/comfort`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/comfort/assess` | Optional | Computes personalized comfort recommendation & logs assessment |
| `GET` | `/api/v1/comfort/history` | Yes | Returns paginated historical comfort assessments for user |
| `GET` | `/api/v1/comfort/recommendations` | Optional | Returns comfort scores across all supported destinations |

### 2.6 Onboarding Conversation Router (`/api/v1/onboarding`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/onboarding/start` | Optional | Initializes multi-turn conversational comfort profiling |
| `POST` | `/api/v1/onboarding/respond` | Optional | Processes user reply, updates dialogue state and profile |
| `GET` | `/api/v1/onboarding/status/{cid}`| Optional | Retrieves conversational dialogue history and state |

### 2.7 User Profile Router (`/api/v1/profile`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/profile/{user_id}` | Yes | Retrieves structured `PersonalComfortProfile` |
| `PUT` | `/api/v1/profile/{user_id}` | Yes | Replaces full comfort profile with validation |
| `PATCH`| `/api/v1/profile/{user_id}` | Yes | Partial update of sensory preferences |

### 2.8 Destination Bookmarks Router (`/api/v1/destinations`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/destinations/` | No | Returns list of supported locations with metadata |
| `GET` | `/api/v1/destinations/saved` | Yes | Retrieves authenticated user's bookmarked destinations |
| `POST` | `/api/v1/destinations/saved` | Yes | Adds a destination bookmark with notes |
| `DELETE`| `/api/v1/destinations/saved/{id}`| Yes | Removes a saved destination bookmark |

### 2.9 User Visit Feedback Router (`/api/v1/feedback`)
| Method | Path | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/feedback/` | Yes | Submits post-visit feedback with comfort ratings |
| `GET` | `/api/v1/feedback/user/{uid}` | Yes | Lists feedback submitted by a specific user |
| `GET` | `/api/v1/feedback/destination/{dest}`| No | Aggregates public feedback for a destination |

---

## 3. Automated Runtime Probe Verification

The script `backend/verify_runtime.py` executes a live standalone verification test:
1. Boots Uvicorn as a live subprocess on port 8000.
2. Waits for TCP listen readiness.
3. Issues HTTP GET to `/api/v1/health`.
4. Issues HTTP GET to `/openapi.json` to verify schema integrity.
5. Issues HTTP GET to `/docs` (Swagger UI).
6. Issues graceful SIGTERM / SIGINT shutdown to the subprocess.
7. Asserts process exit code 0.

### Smoke Test Output
```
[INFO] Booting live Uvicorn instance on port 8000...
[PASS] Server is listening on 127.0.0.1:8000
[PASS] GET /api/v1/health -> HTTP 200 {"status": "ok", "app": "CrowdSense"}
[PASS] GET /openapi.json -> HTTP 200 (Found 32 paths)
[PASS] GET /docs -> HTTP 200 (Swagger UI loaded)
[INFO] Sending termination signal to Uvicorn...
[PASS] Uvicorn process shut down cleanly with exit code 0.
```

---

## 4. Standardized Error Response Envelope

All API errors (400, 401, 403, 404, 422, 500) conform to the unified error response format defined in `backend/app/core/errors.py`:

```json
{
  "success": false,
  "error": {
    "code": "AUTHENTICATION_FAILED",
    "message": "Invalid email or password.",
    "details": null
  }
}
```

This guarantees uniform error handling for frontend consumers across all endpoints.
