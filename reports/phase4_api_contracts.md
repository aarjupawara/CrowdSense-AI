# CrowdSense — Phase 4 REST API Contracts & Schema Documentation

**API Version:** `v1`  
**Base URL:** `/api/v1`  
**Interactive Docs:** `/docs` (Swagger UI), `/redoc` (ReDoc), `/openapi.json` (OpenAPI 3.1)  

---

## 1. Global Standards & Conventions

### A. Unified Error Envelope
All error responses across the API follow a strict, predictable JSON envelope:

```json
{
  "error": {
    "code": "LOCATION_NOT_FOUND",
    "message": "Location 'Unknown Street' is not recognized or supported by CrowdSense.",
    "request_id": "4a7b3c2d-98e1-45f6-b123-c4567890abcd",
    "details": {
      "location_name": "Unknown Street"
    }
  }
}
```

#### Standard Error Codes & HTTP Mappings:
| Error Code | HTTP Status | Trigger Condition |
|---|---|---|
| `VALIDATION_ERROR` | `422 Unprocessable Content` | Payload structure fails Pydantic schema validation. |
| `UNSUPPORTED_HORIZON` | `422 Unprocessable Content` | Forecast horizon requested is outside `[1, 3, 6, 12, 24]`. |
| `INSUFFICIENT_DATA` | `422 Unprocessable Content` | Missing mandatory observations to compute prediction. |
| `INVALID_REQUEST` | `400 Bad Request` | Malformed timestamp, missing historical counts, or bad input. |
| `INVALID_IMAGE_FILE` | `400 Bad Request` | Uploaded file cannot be decoded as an image or is unsupported. |
| `LOCATION_NOT_FOUND` | `404 Not Found` | Requested street corridor is not in verified Dublin dataset. |
| `CONVERSATION_NOT_FOUND`| `404 Not Found` | Active onboarding session ID is invalid or expired. |
| `PROFILE_NOT_FOUND` | `404 Not Found` | User has not yet compiled or saved a comfort profile. |
| `RESOURCE_NOT_FOUND` | `404 Not Found` | Requested URL endpoint does not exist. |
| `FILE_TOO_LARGE` | `413 Content Too Large` | Uploaded image exceeds 10MB byte limit. |
| `MODEL_UNAVAILABLE` | `503 Service Unavailable` | Machine learning model checkpoint missing or failed. |
| `INTERNAL_SERVER_ERROR` | `500 Internal Server Error` | Unexpected unhandled server exception. |

---

## 2. System Health & Diagnostics

### `GET /health`
Returns basic process status.
```json
{
  "status": "healthy",
  "application": "CrowdSense Backend API",
  "version": "1.0.0",
  "environment": "development"
}
```

### `GET /ready`
Checks critical ML model artifacts and application initialization.
```json
{
  "application_ready": true,
  "overall_status": "healthy",
  "models": {
    "footfall_forecasting": {
      "model_name": "XGBoost Footfall Regressor",
      "model_version": "1.1.0-dublin-xgb-2025",
      "status": "ready",
      "horizons_supported": [1, 3, 6, 12, 24],
      "data_coverage_end": "2025-12-31T23:00:00"
    },
    "crowd_vision": {
      "model_name": "CSRNet Dilated CNN",
      "model_version": "1.0.0-eccv18-qnrf",
      "status": "ready",
      "evaluation_status": "prototype",
      "training_stage": "calibration_suite_only"
    }
  }
}
```

---

## 3. Footfall Forecasting API (`/api/v1/forecast`)

### `POST /api/v1/forecast/predict`
Generates a multi-horizon forward pedestrian footfall forecast.

#### Request Body
```json
{
  "location_name": "Grafton Street",
  "target_timestamp": "2025-10-15T15:00:00",
  "horizon_hours": 1,
  "recent_counts": [320.0, 410.0, 560.0, 680.0, 720.0]
}
```

#### Successful Response (`200 OK`)
```json
{
  "location_name": "Grafton Street",
  "sensor_channel_name": "Grafton Street/CompuB",
  "requested_timestamp": "2025-10-15T15:00:00",
  "base_observation_timestamp": "2025-10-15T14:00:00",
  "horizon_hours": 1,
  "forecasted_pedestrians": 745.2,
  "confidence_interval_low": 496.8,
  "confidence_interval_high": 977.4,
  "uncertainty_method": "empirical_residual_quantiles_q10_q90",
  "measurement_unit": "pedestrians_per_hour",
  "model_name": "XGBoost",
  "model_version": "1.1.0-dublin-xgb-2025",
  "generated_at": "2026-11-05T10:20:00.000Z",
  "source_period_start": "2023-01-01T00:00:00",
  "source_period_end": "2025-12-31T23:00:00",
  "latest_available_observation": "2025-12-31T23:00:00",
  "data_freshness": "historical_archive_2023_2025",
  "status": "forecast_generated",
  "limitations": "Forecast predicts pedestrian street flow through counter corridor; does not measure physical indoor venue occupancy or live instantaneous density. Dataset ends on 2025-12-31."
}
```

---

## 4. Crowd Vision API (`/api/v1/vision`)

### `POST /api/v1/vision/estimate`
Accepts `multipart/form-data` with an image file and estimates visible head count with density overlay.

#### Form Data Parameters
- `file`: Binary image file (JPEG, PNG, WebP $\le$ 10MB)
- `generate_heatmap`: boolean (default: `true`)

#### Successful Response (`200 OK`)
```json
{
  "estimated_people_count": 84,
  "measurement_type": "visible_people_in_image",
  "density_heatmap": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "original_dimensions": {
    "width": 1024,
    "height": 768
  },
  "input_resolution": [512, 512],
  "model_name": "CSRNet Dilated CNN",
  "model_version": "1.0.0-eccv18-qnrf",
  "generated_at": "2026-11-05T10:20:00.000Z",
  "inference_latency_ms": 115.4,
  "engine_status": "ready",
  "evaluation_status": "prototype",
  "limitations": "PILOT PROTOTYPE ONLY: CSRNet model weights were trained on a synthetic calibration suite. Output reflects visible people within the uploaded image camera frame, not calibrated people/m², indoor venue occupancy, or physical queue lengths."
}
```

---

## 5. Conversational Onboarding API (`/api/v1/onboarding`)

### `POST /api/v1/onboarding/start`
Starts a dialogue session to discover user comfort preferences.
```json
// Request
{
  "user_id": "user_123",
  "language_preference": "en"
}

// Response (200 OK)
{
  "conversation_id": "b3e21c84-18df-4ef2-9f32-7a26f8d38101",
  "user_id": "user_123",
  "assistant_message": "Welcome to CrowdSense! When planning a visit to shopping streets or public places, what level of crowd activity feels most comfortable to you?",
  "suggested_options": [
    "Quiet and peaceful with very few people",
    "Moderate activity with gentle movement",
    "Lively and bustling with lots of people",
    "Skip this question"
  ],
  "question_id": "Q1_GENERAL_TOLERANCE",
  "target_field": "overall_crowd_tolerance",
  "is_finished": false,
  "current_progress": "0 / 5",
  "unknown_fields": [],
  "next_action": "respond_to_question"
}
```

### `POST /api/v1/onboarding/chat`
Submits user natural language input or option choice.
```json
// Request
{
  "conversation_id": "b3e21c84-18df-4ef2-9f32-7a26f8d38101",
  "user_text": "I get overwhelmed in crowds, I strictly prefer quiet spaces."
}

// Response (200 OK)
{
  "conversation_id": "b3e21c84-18df-4ef2-9f32-7a26f8d38101",
  "assistant_message": "Understood. How important is personal walking buffer and space around you?",
  "suggested_options": [
    "Crucial: I need at least 1-2 metres of open space",
    "Moderate: standard elbow room is fine",
    "I don't mind close contact or narrow corridors",
    "Skip this question"
  ],
  "question_id": "Q2_PERSONAL_SPACE",
  "target_field": "personal_space_preference",
  "is_finished": false,
  "current_progress": "1 / 5",
  "unknown_fields": [],
  "next_action": "respond_to_question"
}
```

---

## 6. Personal Comfort Assessment API (`/api/v1/comfort`)

### `POST /api/v1/comfort/assess`
Evaluates destination crowd conditions against individual user tolerances.

#### Request Body
```json
{
  "user_id": "persona_peaceful",
  "destination_name": "Grafton Street",
  "footfall_forecast": {
    "location_name": "Grafton Street",
    "forecasted_pedestrians": 2450.0,
    "confidence_interval_low": 2100.0,
    "confidence_interval_high": 2800.0,
    "unit": "pedestrians_per_hour"
  }
}
```

#### Successful Response (`200 OK`)
```json
{
  "user_id": "persona_peaceful",
  "destination_name": "Grafton Street",
  "activity_type": null,
  "assessment_status": "may_exceed_preference",
  "preference_match_score": 20,
  "reasons": [
    "Expected crowd intensity significantly exceeds your preference for quiet, peaceful spaces.",
    "Physical walking space may be constrained; personal buffer may be limited."
  ],
  "factors_considered": [
    "overall_crowd_tolerance",
    "footfall_forecast",
    "personal_space_preference"
  ],
  "unavailable_factors": [
    "realtime_acoustic_decibels",
    "physical_queue_length"
  ],
  "crowd_metrics_used": {
    "footfall_forecast": 2450.0,
    "footfall_intensity": "high",
    "visible_people_estimate": null,
    "visual_density_level": "unknown"
  },
  "data_freshness": "historical_verified",
  "model_versions": {
    "engine_1_footfall": "1.1.0-dublin-xgb-2025",
    "engine_2_vision": "1.0.0-eccv18-qnrf (prototype)"
  },
  "assessment_timestamp": "2026-11-05T10:20:00.000Z",
  "disclaimer": "Preference match score is a heuristic decision-support indicator, not a clinical comfort probability."
}
```

---

## 7. Quieter-Time Recommendations API (`/api/v1/comfort/quieter-times`)

### `POST /api/v1/comfort/quieter-times`
Searches forward forecast horizons to identify calmer alternative visiting windows.

#### Request Body
```json
{
  "user_id": "persona_peaceful",
  "location_name": "Grafton Street",
  "current_time": "2025-10-15T12:00:00",
  "recent_counts": [600.0, 750.0, 850.0, 920.0, 950.0]
}
```

#### Successful Response (`200 OK`)
```json
{
  "user_id": "persona_peaceful",
  "location_name": "Grafton Street/CompuB",
  "requested_location": "Grafton Street",
  "alternatives_available": true,
  "best_recommended_time": {
    "horizon_hours": 12,
    "target_timestamp": "2025-10-16T00:00:00",
    "forecasted_count": 85.0,
    "match_score": 95,
    "status": "likely_comfortable",
    "reason": "Expected footfall is light and tranquil, well-matched with your peaceful preference."
  },
  "all_evaluated_windows": [
    {
      "horizon_hours": 12,
      "target_timestamp": "2025-10-16T00:00:00",
      "forecasted_count": 85.0,
      "match_score": 95,
      "status": "likely_comfortable"
    },
    {
      "horizon_hours": 24,
      "target_timestamp": "2025-10-16T12:00:00",
      "forecasted_count": 520.0,
      "match_score": 55,
      "status": "moderately_crowded"
    }
  ],
  "data_freshness": "historical_archive_verified",
  "model_version": "1.1.0-dublin-xgb-2025",
  "limitations": "Recommendations are based on forecasted street-level pedestrian trends. Local real-time events, construction, or weather changes may impact conditions."
}
```

---

## 8. Feedback API (`/api/v1/feedback`)

### `POST /api/v1/feedback/submit`
Stores post-visit feedback.
```json
// Request
{
  "user_id": "user_123",
  "destination_name": "Grafton Street",
  "visit_timestamp": "2025-10-15T16:00:00Z",
  "expected_assessment_status": "likely_comfortable",
  "reported_experience": "just_right",
  "free_text_comment": "Pleasant and manageable walking buffer.",
  "consent_for_model_tuning": true
}

// Response (200 OK)
{
  "feedback_id": "89b7cf68-98e3-4d43-a621-e239f1c7d23a",
  "status": "received",
  "message": "Thank you for your feedback! Your report helps improve CrowdSense comfort recommendations.",
  "submitted_at": "2026-11-05T10:20:00.000Z"
}
```

### `GET /api/v1/feedback/history/{user_id}`
Retrieves all historical submissions for that user ID.
