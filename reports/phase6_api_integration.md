# CrowdSense — Phase 6 API Integration & Client Architecture Report

**Author**: Senior Full-Stack Integration Engineer  
**Date**: November 2026  
**Component**: Axios Client, Token Rotation, Pydantic Schema Contracts & Endpoint Integration  
**Status**: 100% Implemented & Verified  

---

## 1. Centralized API Client Architecture

All network traffic flows through a single centralized Axios instance located at `frontend/src/services/client.ts`.

```mermaid
flowchart TD
    Req[Outgoing API Request] --> InterceptReq[Axios Request Interceptor]
    InterceptReq --> TokenCheck{JWT in Storage?}
    TokenCheck -->|Yes| AttachToken[Attach Authorization: Bearer Header]
    TokenCheck -->|No| SendRaw[Send Without Auth Header]
    AttachToken --> Dispatch[Dispatch HTTP Request to FastAPI]
    SendRaw --> Dispatch

    Dispatch --> Resp{HTTP Response Status}
    Resp -->|200 / 201 / 204| ReturnData[Resolve Promise Data]
    Resp -->|401 Unauthorized| RefreshCheck{Is Auth Endpoint or Retried?}
    RefreshCheck -->|Yes| Logout[Clear Tokens & Dispatch auth_logout]
    RefreshCheck -->|No| RefreshFlow[POST /auth/refresh with Refresh Token]

    RefreshFlow -->|Success| SaveNewTokens[Save Rotated Tokens & Retry Request]
    RefreshFlow -->|Failure| Logout
```

### Key Technical Implementations in `client.ts`
1. **Dynamic Base URL**: Reads `import.meta.env.VITE_API_BASE_URL` with fallback to `http://localhost:8000/api/v1`.
2. **Concurrent Request Queueing**: If multiple API requests trigger a 401 simultaneously while the access token is expiring, `client.ts` queues subsequent calls in a `failedQueue` array, executes a single `POST /auth/refresh` rotation, and replays all queued requests with the newly minted access token upon resolution.
3. **Session Cleansing**: If refresh token rotation fails (e.g. revoked or expired token), all credentials are automatically cleared from browser storage, and an `auth_logout` event is dispatched across all active components.

---

## 2. Integrated FastAPI Endpoints & Pydantic Schema Mapping

| API Router | Method & Endpoint | Request Schema | Response Schema | Auth Required |
| :--- | :--- | :--- | :--- | :---: |
| **Auth** | `POST /auth/register` | `UserRegisterRequest` | `TokenResponse` | No |
| **Auth** | `POST /auth/login` | `UserLoginRequest` | `TokenResponse` | No |
| **Auth** | `POST /auth/refresh` | `RefreshTokenRequest` | `TokenResponse` | No |
| **Auth** | `POST /auth/logout` | `RefreshTokenRequest` | `204 No Content` | Yes |
| **Auth** | `GET /auth/me` | None | `UserResponse` | Yes |
| **Auth** | `PATCH /auth/me` | `UserUpdateRequest` | `UserResponse` | Yes |
| **Auth** | `DELETE /auth/me` | None | `204 No Content` | Yes |
| **Destinations** | `GET /destinations` | None | `list[DestinationResponse]` | No |
| **Destinations** | `GET /destinations/search` | `q: string` (query) | `list[DestinationResponse]` | No |
| **Destinations** | `POST /destinations/saved` | `SavedDestinationCreate`| `SavedDestinationResponse` | Yes |
| **Destinations** | `GET /destinations/saved` | None | `list[SavedDestinationResponse]`| Yes |
| **Destinations** | `DELETE /destinations/saved/{id}`| `id: string` (path) | `204 No Content` | Yes |
| **Forecast** | `GET /forecast/locations` | None | `list[DestinationResponse]` | No |
| **Forecast** | `POST /forecast/predict` | `ForecastRequest` | `ForecastResponse` | No |
| **Forecast** | `GET /forecast/model-status`| None | `ForecastModelStatusResponse` | No |
| **Vision** | `POST /vision/estimate` | `multipart/form-data` | `VisionEstimateResponse` | No |
| **Vision** | `GET /vision/model-status` | None | `VisionModelStatusResponse` | No |
| **Comfort** | `POST /comfort/assess` | `ComfortAssessmentRequest`| `ComfortAssessmentResponse` | Optional |
| **Comfort** | `GET /comfort/history` | `limit, offset` (query) | `list[AssessmentRecordResponse]`| Yes |
| **Onboarding** | `POST /onboarding/start` | `OnboardingStartRequest` | `OnboardingStartResponse` | Optional |
| **Onboarding** | `POST /onboarding/chat` | `OnboardingChatRequest` | `OnboardingChatResponse` | Optional |
| **Onboarding** | `POST /onboarding/{id}/complete`| `id: string` (path) | `OnboardingCompleteResponse` | Optional |
| **Profiles** | `GET /profiles/{user_id}` | `user_id` (path) | `PersonalComfortProfile` | Yes |
| **Profiles** | `PUT /profiles/{user_id}` | `PersonalComfortProfile` | `PersonalComfortProfile` | Yes |
| **Profiles** | `PATCH /profiles/{user_id}` | `ProfilePatchRequest` | `PersonalComfortProfile` | Yes |
| **Profiles** | `GET /profiles/{user_id}/summary`| `user_id` (path) | `ProfileSummaryResponse` | Yes |
| **Feedback** | `POST /feedback/submit` | `FeedbackSubmitRequest` | `FeedbackSubmitResponse` | Yes |
| **Feedback** | `GET /feedback/history/{uid}` | `uid` (path) | `list[dict]` | Yes |
| **Health** | `GET /health` | None | `HealthResponse` | No |
| **Health** | `GET /ready` | None | `ReadinessResponse` | No |

---

## 3. Error Handling Envelope & User Feedback

All errors returned by the FastAPI backend follow the standardized error envelope defined in Phase 4:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Horizon '5h' is not supported. Must be one of [1, 3, 6, 12, 24].",
    "details": null
  }
}
```

The frontend Axios client parses `error.response?.data?.error?.message` or `error.response?.data?.detail` and maps them directly into user-friendly form error strings or toast alerts.

---

## 4. Development Mock Mode Isolation

Per project requirements, mock data is strictly isolated in `frontend/src/services/mockData.ts`:
- **Grafton Street, Henry Street, Temple Bar, Stephen's Green** are provided as baseline mock corridors.
- Mock mode is explicitly controlled via `VITE_ENABLE_MOCK_MODE=true` or runtime user toggle.
- When enabled, a persistent banner is displayed across every view.
- Real API calls and mock data never blend silently: services check `isMockModeEnabled()` and execute either the live network request or the simulated local handler.
