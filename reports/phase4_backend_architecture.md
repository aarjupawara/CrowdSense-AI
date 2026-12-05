# CrowdSense — Phase 4 Backend Architecture Documentation

**Document Version:** 1.0  
**Phase:** 4 (FastAPI Backend Development & ML Service Integration)  
**Date:** November 5, 2026  
**Architect:** Senior Backend Architect & Machine Learning Engineer  

---

## 1. Architectural Philosophy

The **CrowdSense** backend bridges real-world predictive ML pipelines with a robust, enterprise-ready HTTP service. The design adheres strictly to the following architectural tenets:

1. **Clean Separation of Concerns:**
   - **API Layer (`backend/app/api/`):** Exclusively handles HTTP routing, request parsing, response serialization, and status codes.
   - **Business Logic Layer (`backend/app/services/`):** Encapsulates domain logic, coordination between multiple services, and business rules.
   - **Repository Layer (`backend/app/repositories/`):** Abstract data storage layer. In Phase 4, uses modular in-memory adapters; in Phase 5, these will be replaced with PostgreSQL/SQLAlchemy without altering API or service layers.
   - **ML Inference Layer (`src/models/`):** Pure numerical and tensor pipelines, isolated from web framework dependencies.
2. **Defensive Model Isolation:**
   - ML model artifacts are decoupled via a centralized `ModelRegistry`. Optional or heavy deep learning models (such as CSRNet) are lazily loaded and fault-isolated: a missing vision checkpoint flags the vision service as `unavailable` or `degraded` without crashing the core API.
3. **Strict Causal & Ethical Disclosure:**
   - Footfall forecasts disclose that predictions are based on historical open data ending December 31, 2025.
   - Computer vision counts explicitly disclose that the CSRNet model operates in `prototype` status and measures visible individuals in an image frame, rather than physical indoor venue occupancy or calibrated people/m².

---

## 2. Directory Structure

```text
backend/
├── .env.example                         # Environment configuration template
├── app/
│   ├── __init__.py
│   ├── main.py                          # FastAPI application factory & lifespan
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── api.py                   # Root v1 router aggregator
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           ├── health.py            # /health, /ready, /api/v1/system/status
│   │           ├── forecast.py          # /api/v1/forecast/predict, /locations, /model-status
│   │           ├── vision.py            # /api/v1/vision/estimate, /model-status
│   │           ├── onboarding.py        # /api/v1/onboarding/start, /chat, /complete
│   │           ├── profiles.py          # /api/v1/profiles/{user_id}, /summary
│   │           ├── comfort.py           # /api/v1/comfort/assess, /quieter-times
│   │           ├── feedback.py          # /api/v1/feedback/submit, /history/{user_id}
│   │           └── destinations.py      # /api/v1/destinations, /search, /{id}
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Pydantic-settings configuration
│   │   ├── logging.py                   # Structured redacting logging
│   │   ├── exceptions.py                # Domain exception hierarchy
│   │   └── security.py                  # Header security utilities & dev-auth
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── request_id.py                # Distributed tracing X-Request-ID
│   │   └── error_handling.py            # Standard error envelope handlers
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── interfaces.py                # Abstract storage contracts (Phase 5 ready)
│   │   └── memory.py                    # Ephemeral in-memory development adapters
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py                    # Health, readiness, and error models
│   │   ├── comfort.py                   # Comfort assessment models
│   │   ├── destination.py               # Destination metadata models
│   │   ├── feedback.py                  # User feedback submission models
│   │   ├── forecast.py                  # Footfall request/response models
│   │   ├── onboarding.py                # Conversational onboarding models
│   │   ├── profile.py                   # Profile update and summary models
│   │   ├── recommendations.py           # Quieter-times models
│   │   └── vision.py                    # Image estimation and status models
│   └── services/
│       ├── __init__.py
│       ├── comfort_service.py           # Bridges profiles to PersonalizedComfortEngine
│       ├── conversation_service.py      # Manages onboarding sessions & state
│       ├── crowd_vision_service.py      # Image validation & CSRNet predictor
│       ├── destination_service.py       # Dublin counter registry & query search
│       ├── feedback_service.py          # Feedback persistence & retrieval
│       ├── footfall_service.py          # Location validation & XGBoost predictor
│       ├── model_registry.py            # Centralized ML lifecycle management
│       ├── profile_service.py           # Profile persistence & provenance tracking
│       └── recommendation_service.py    # Forward horizon search & ranking
└── tests/
    ├── __init__.py
    ├── conftest.py                      # TestClient & mock fixtures
    ├── test_comfort_api.py              # Persona differentiation tests
    ├── test_destinations_api.py         # Dublin destination tests
    ├── test_error_handling.py           # Middleware & envelope tests
    ├── test_feedback_api.py             # User feedback submission tests
    ├── test_forecast_api.py             # Multi-horizon footfall tests
    ├── test_health.py                   # Health & readiness tests
    ├── test_onboarding_api.py           # Conversational onboarding tests
    ├── test_profile_api.py              # Profile CRUD tests
    ├── test_recommendations_api.py      # Quieter-times recommendation tests
    └── test_vision_api.py               # Image upload & CSRNet tests
```

---

## 3. Core Subsystem Workflows

### A. Footfall Forecasting Pipeline
```mermaid
sequenceDiagram
    autonumber
    actor Client as Frontend / User
    participant Router as /api/v1/forecast
    participant Service as FootfallService
    participant DestService as DestinationService
    participant Reg as ModelRegistry
    participant Predictor as FootfallPredictor (XGBoost)

    Client->>Router: POST /predict (location, target_timestamp, horizon, recent_counts)
    Router->>Service: predict(...)
    Service->>Service: Validate horizon in [1, 3, 6, 12, 24]
    Service->>DestService: is_supported_location(name)
    DestService-->>Service: Valid (mapped to Dublin sensor)
    Service->>Reg: footfall_predictor
    Reg-->>Service: FootfallPredictor instance
    Service->>Predictor: predict_next_hours(location, base_dt, recent_counts, horizon)
    Predictor-->>Service: Forecast count + empirical residual quantiles (q10, q90)
    Service-->>Router: ForecastResponse (with freshness & limitations)
    Router-->>Client: HTTP 200 OK
```

### B. Crowd Vision Ingestion Pipeline
```mermaid
sequenceDiagram
    autonumber
    actor Client as User / Camera Stream
    participant Router as /api/v1/vision
    participant Service as CrowdVisionService
    participant Reg as ModelRegistry
    participant CSRNet as CrowdVisionPredictor (PyTorch)

    Client->>Router: POST /estimate (multipart/form-data image)
    Router->>Service: estimate_from_bytes(bytes, filename, content_type)
    Service->>Service: Validate byte length <= 10MB
    Service->>Service: Validate extension & MIME type
    Service->>Service: PIL Image.open() & verify()
    Service->>Reg: vision_predictor
    Reg-->>Service: CSRNet Predictor instance
    Service->>CSRNet: predict_image(pil_img, target_size=(512,512))
    CSRNet-->>Service: Estimated count + Base64 density heatmap
    Service-->>Router: VisionEstimateResponse (evaluation_status="prototype")
    Router-->>Client: HTTP 200 OK
```

### C. Personalized Comfort Decision Engine Pipeline
```mermaid
sequenceDiagram
    autonumber
    actor Client as User
    participant Router as /api/v1/comfort
    participant Service as ComfortAssessmentService
    participant ProfileService as ProfileService
    participant Engine as PersonalizedComfortEngine (Deterministic)

    Client->>Router: POST /assess (user_id, destination_name, footfall_forecast)
    Router->>Service: assess(...)
    Service->>ProfileService: get_profile(user_id)
    ProfileService-->>Service: PersonalComfortProfile
    Service->>Engine: assess_destination_comfort(profile, destination, forecast)
    Engine->>Engine: Normalize crowd density against capacity benchmark
    Engine->>Engine: Compute weighted user sensory tolerance score
    Engine->>Engine: Calculate deterministic preference match score (0-100)
    Engine-->>Service: Assessment dict (status, score, explainable reasons, data gaps)
    Service-->>Router: ComfortAssessmentResponse
    Router-->>Client: HTTP 200 OK
```

---

## 4. Phase 5 PostgreSQL Integration Path

To replace the Phase 4 in-memory development repositories with persistent PostgreSQL storage in Phase 5, developers will:
1. Define SQLAlchemy 2.0 ORM models in `backend/app/database/models/` corresponding to:
   - `UserProfileModel` (maps to `PersonalComfortProfile`)
   - `ConversationSessionModel` (maps to `ConversationManager` dialogue state)
   - `UserVisitFeedbackModel` (maps to `UserVisitFeedback`)
2. Implement `PostgresProfileRepository(IProfileRepository)`, `PostgresConversationRepository(IConversationRepository)`, and `PostgresFeedbackRepository(IFeedbackRepository)` in `backend/app/repositories/postgres.py`.
3. Swap the repository injection bindings in `backend/app/services/` dependency factories.
4. **Zero changes are required to the API route handlers, Pydantic schemas, or ML prediction services.**
