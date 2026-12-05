# CrowdSense — Phase 5 API Updates & Route Inventory

**Document Date:** November 5, 2026  
**Backend:** FastAPI 0.162.0, Pydantic v2  
**Specification:** OpenAPI 3.1.0  
**Registered Endpoints:** **32 Distinct API Routes**  

---

## 1. Complete API Route Inventory

| Route | HTTP Method | Access Level | Description |
|---|---|---|---|
| `/health` | `GET` | Public | Direct liveness probe |
| `/ready` | `GET` | Public | Readiness probe inspecting ML model memory |
| `/` | `GET` | Public | Root metadata summary and service catalog |
| `/docs` | `GET` | Public | Interactive Swagger UI |
| `/redoc` | `GET` | Public | Interactive ReDoc UI |
| `/openapi.json` | `GET` | Public | Complete OpenAPI 3.1 specification schema |
| `/api/v1/health` | `GET` | Public | Versioned health status |
| `/api/v1/health/system` | `GET` | Public | Resource metrics (CPU, RAM, Uptime) |
| `/api/v1/auth/register` | `POST` | Public | Register new account with Argon2 hashing |
| `/api/v1/auth/login` | `POST` | Public | Authenticate user credentials & issue JWTs |
| `/api/v1/auth/refresh` | `POST` | Public | Rotate refresh token and issue new bundle |
| `/api/v1/auth/logout` | `POST` | Public | Invalidate refresh token |
| `/api/v1/auth/me` | `GET` | Authenticated | Retrieve authenticated user profile |
| `/api/v1/auth/me` | `DELETE` | Authenticated | Delete user account & personal data |
| `/api/v1/destinations` | `GET` | Public | List verified Dublin corridors |
| `/api/v1/destinations/search` | `GET` | Public | Substring filter on corridor names |
| `/api/v1/destinations/saved` | `POST` | Authenticated | Bookmark destination to account |
| `/api/v1/destinations/saved` | `GET` | Authenticated | List user's bookmarked destinations |
| `/api/v1/destinations/saved/{id}`| `DELETE` | Authenticated | Remove bookmark by ID |
| `/api/v1/destinations/{id}` | `GET` | Public | Coordinates and sensor channel details |
| `/api/v1/forecast/locations` | `GET` | Public | Supported sensor locations |
| `/api/v1/forecast/predict` | `POST` | Public | Multi-horizon footfall forecast |
| `/api/v1/forecast/model-status`| `GET` | Public | Model checkpoint and training metadata |
| `/api/v1/vision/predict` | `POST` | Public | Crowd density and heatmap inference |
| `/api/v1/vision/model-status` | `GET` | Public | Vision engine prototype evaluation status |
| `/api/v1/onboarding/start` | `POST` | Authenticated | Start multi-turn onboarding dialogue |
| `/api/v1/onboarding/chat` | `POST` | Authenticated | Submit response and advance question |
| `/api/v1/onboarding/{id}` | `GET` | Authenticated | Inspect active onboarding session |
| `/api/v1/onboarding/{id}/complete`| `POST` | Authenticated | Finalize dialogue and save profile |
| `/api/v1/profiles/{id}` | `GET/PUT/PATCH` | Authenticated | CRUD comfort preferences with provenance |
| `/api/v1/profiles/{id}/summary`| `GET` | Authenticated | Natural language comfort summary |
| `/api/v1/comfort/assess` | `POST` | Public/Auth | Compute personalized comfort score |
| `/api/v1/comfort/history` | `GET` | Authenticated | Paginated history of comfort assessments |
| `/api/v1/comfort/quieter-times`| `POST` | Public | Ranked low-density visiting alternatives |
| `/api/v1/feedback/submit` | `POST` | Authenticated | Submit post-visit perception feedback |
| `/api/v1/feedback/history/{id}`| `GET` | Authenticated | Retrieve prior submitted feedback reports |

---

## 2. Sample Request and Response Payloads for New Phase 5 Endpoints

### A. Register Account (`POST /api/v1/auth/register`)
**Request:**
```json
{
  "email": "sarah.walker@example.com",
  "password": "SecurePassword2026!",
  "username": "sarah_w"
}
```
**Response (`201 Created`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "user": {
    "id": "7f8b9e6a-3c2d-4e5f-a1b2-c3d4e5f6a7b8",
    "email": "sarah.walker@example.com",
    "username": "sarah_w",
    "role": "user",
    "is_active": true,
    "created_at": "2026-11-05T12:00:00Z"
  }
}
```

### B. Bookmark Destination (`POST /api/v1/destinations/saved`)
**Headers:**
`Authorization: Bearer <access_token>`  
**Request:**
```json
{
  "destination_reference": "Grafton Street"
}
```
**Response (`201 Created`):**
```json
{
  "id": "e4b2d1c0-9a8f-4e3b-b2c1-d0e9f8a7b6c5",
  "user_id": "7f8b9e6a-3c2d-4e5f-a1b2-c3d4e5f6a7b8",
  "destination_reference": "Grafton Street",
  "created_at": "2026-11-05T12:05:00Z"
}
```

### C. Retrieve Historical Comfort Assessments (`GET /api/v1/comfort/history?limit=10&offset=0`)
**Headers:**
`Authorization: Bearer <access_token>`  
**Response (`200 OK`):**
```json
[
  {
    "id": "9a1b2c3d-4e5f-6a7b-8c9d-0e1f2a3b4c5d",
    "user_id": "7f8b9e6a-3c2d-4e5f-a1b2-c3d4e5f6a7b8",
    "destination_reference": "Grafton Street",
    "activity_type": "shopping",
    "planned_time": "2026-11-05T14:00:00Z",
    "assessment_status": "likely_comfortable",
    "preference_match_score": 88.0,
    "reasons": [
      "Expected pedestrian density is comfortably below your threshold for shopping."
    ],
    "factors_considered": ["hourly_footfall_volume", "activity_type"],
    "unavailable_factors": ["realtime_acoustic_decibels"],
    "evidence_metadata": {
      "forecasted_pedestrians": 412.0
    },
    "model_versions": {
      "footfall": "1.1.0-dublin-xgb-2025"
    },
    "created_at": "2026-11-05T12:10:00Z"
  }
]
```
