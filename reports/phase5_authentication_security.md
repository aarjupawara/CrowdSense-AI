# CrowdSense — Phase 5 Authentication & Security Report

**Document Date:** November 5, 2026  
**System:** CrowdSense — Your Personal Crowd Comfort Assistant  
**Auditor:** Technical Architect & Security Lead  
**Scope:** Password Hashing, JWT Tokens, Refresh Rotation, Cross-User Access Control  

---

## 1. Authentication Architecture Overview

Phase 5 introduces enterprise-grade user authentication and access control replacing transient headers with cryptographic tokens, Argon2id password hashing, and token rotation safeguards.

```mermaid
sequenceDiagram
    autonumber
    actor User as Client Application
    participant API as FastAPI Backend (/api/v1/auth)
    participant Sec as Security Engine (Argon2 / JWT)
    participant DB as PostgreSQL Database

    User->>API: POST /login (email, password)
    API->>DB: Query user by normalized email
    DB-->>API: UserModel (password_hash)
    API->>Sec: verify_password(plain, hash)
    Sec-->>API: Valid (Constant-time check)
    API->>Sec: Mint JWT Access Token (15m) & Refresh Token (7d)
    API->>DB: Persist SHA-256(refresh_token) with JTI in refresh_tokens
    API-->>User: 200 OK (access_token, refresh_token, user_info)

    Note over User, API: Authenticated API Requests
    User->>API: GET /api/v1/profiles/me (Bearer access_token)
    API->>Sec: decode_token(access_token) -> validates signature & exp
    API->>DB: Query user profile
    API-->>User: 200 OK (PersonalComfortProfile)

    Note over User, API: Token Rotation & Reuse Detection
    User->>API: POST /refresh (refresh_token)
    API->>DB: Validate JTI & Revoked status
    alt Token is Revoked (Attack Detected)
        API->>DB: Revoke ALL tokens for user
        API-->>User: 401 Unauthorized (Security Alert)
    else Token is Valid
        API->>DB: Mark old token revoked, persist new token hash
        API-->>User: 200 OK (new access_token, new refresh_token)
    end
```

---

## 2. Password Hashing & Policy

### A. Argon2id Configuration
CrowdSense employs **Argon2id**—the winner of the Password Hashing Competition—via the `argon2-cffi` library with memory-hard parameters configured to resist GPU and ASIC cracking:
- **Algorithm:** `argon2id` (v=19)
- **Time Cost (`t`):** 3 iterations
- **Memory Cost (`m`):** 65,536 KiB (64 MiB)
- **Parallelism (`p`):** 4 threads
- **Hash Length:** 32 bytes
- **Salt Length:** 16 bytes (cryptographically randomized per hash)

### B. Password Strength Validation
Enforced at registration time (`POST /api/v1/auth/register`):
1. **Minimum Length:** 8 characters.
2. **Alphabetical Character:** Must contain at least one uppercase or lowercase letter.
3. **Complexity:** Must contain at least one digit (`0-9`) or special character (`!@#$%^&*` etc.).
4. **Failure Response:** Rejections return descriptive validation messages without exposing user account existence.

---

## 3. JWT Token Lifecycle & Cryptographic Specifications

### A. Access Tokens
- **Algorithm:** HMAC-SHA256 (`HS256`).
- **Secret Key:** Loaded from `JWT_SECRET_KEY` (mandatory configuration; minimum 32 characters in production).
- **Lifetime:** 15 minutes (`ACCESS_TOKEN_EXPIRE_MINUTES = 15`).
- **Standard Claims Enforced:**
  - `sub`: User UUID string.
  - `email`: User registered email.
  - `role`: Role string (`user`, `admin`).
  - `type`: Strict token type check (`"access"`).
  - `jti`: Unique UUID v4 identifying the token.
  - `iat`: Epoch timestamp of issuance.
  - `exp`: Epoch timestamp of expiration.

### B. Refresh Tokens & Rotation
- **Lifetime:** 7 days (`REFRESH_TOKEN_EXPIRE_DAYS = 7`).
- **Storage Strategy:** **Never stored in plaintext.** The raw token string is returned exclusively to the client, while a deterministic SHA-256 hash (`hashlib.sha256`) is stored alongside the unique JWT `jti` in the `refresh_tokens` database table.
- **Rotation:** Every call to `POST /api/v1/auth/refresh` immediately revokes the presented refresh token, records the ID of the new replacement token (`replaced_by_token_id`), and mints a fresh access/refresh pair.
- **Reuse Detection & Session Invalidation:** If a refresh token whose `revoked_at` timestamp is already set is presented to `/refresh`, the backend detects a replay attack and immediately executes:
  ```python
  self.token_repo.revoke_all_for_user(user_id)
  ```
  All active sessions for the compromised user account are terminated immediately.

---

## 4. Authorization & Cross-User Security Isolation

### A. Security Dependencies
- `get_current_user`: Extracts and decodes Bearer token from the `Authorization: Bearer <token>` header. Supports development/test headers (`X-User-ID`) in non-production environments for backward compatibility.
- `get_current_active_user`: Confirms the account is not deactivated (`is_active == True`).
- `require_authenticated_user`: Strictly enforces that an authenticated JWT Bearer token was validated.
- `verify_user_ownership(resource_owner_id, current_user)`: Compares resource owner ID with `current_user.id` and raises `HTTP 403 Forbidden` if they differ.

### B. Route Access Classification Matrix

| Endpoint | Method | Access Level | Policy / Protection |
|---|---|---|---|
| `/api/v1/health` | `GET` | Public | Unrestricted health probe |
| `/api/v1/ready` | `GET` | Public | Unrestricted model readiness probe |
| `/api/v1/destinations` | `GET` | Public | Verified Dublin corridor metadata |
| `/api/v1/destinations/search` | `GET` | Public | Corridor substring search |
| `/api/v1/forecast/locations` | `GET` | Public | Footfall counter metadata |
| `/api/v1/forecast/predict` | `POST` | Public | Multi-horizon ML forecast |
| `/api/v1/forecast/model-status`| `GET` | Public | XGBoost training metadata |
| `/api/v1/vision/predict` | `POST` | Public | Crowd vision estimation (rate limited) |
| `/api/v1/vision/model-status` | `GET` | Public | Prototype CSRNet evaluation metadata |
| `/api/v1/auth/register` | `POST` | Public | New account registration |
| `/api/v1/auth/login` | `POST` | Public | Credential verification & token minting |
| `/api/v1/auth/refresh` | `POST` | Public | Refresh token rotation |
| `/api/v1/auth/logout` | `POST` | Public | Refresh token revocation |
| `/api/v1/auth/me` | `GET` | Authenticated | Own user account profile |
| `/api/v1/auth/me` | `DELETE` | Authenticated | Account deletion (user-private data cascade) |
| `/api/v1/profiles/{id}` | `GET/PUT/PATCH` | Authenticated | User ownership verified; cross-user 403 |
| `/api/v1/profiles/{id}/summary`| `GET` | Authenticated | User ownership verified; cross-user 403 |
| `/api/v1/onboarding/start` | `POST` | Authenticated | Binds conversation to authenticated user |
| `/api/v1/onboarding/chat` | `POST` | Authenticated | Verifies conversation owner; cross-user 403 |
| `/api/v1/onboarding/{id}` | `GET` | Authenticated | Verifies conversation owner; cross-user 403 |
| `/api/v1/destinations/saved` | `POST/GET` | Authenticated | Isolated bookmarked locations per user |
| `/api/v1/destinations/saved/{id}`| `DELETE` | Authenticated | User ownership verified; cross-user 404/403 |
| `/api/v1/comfort/assess` | `POST` | Public/Auth | Scores crowd against profile; persists if authenticated |
| `/api/v1/comfort/history` | `GET` | Authenticated | Paginated history filtered to authenticated user |
| `/api/v1/feedback/submit` | `POST` | Authenticated | User feedback recorded under authenticated ID |
| `/api/v1/feedback/history/{id}`| `GET` | Authenticated | User ownership verified; cross-user 403 |

---

## 5. Security Safeguards & Limitations

1. **Password Logging Prevention:** Passwords are never logged or stored in error traces.
2. **Account Enumeration Protection:** Login failures return generic `"Invalid email or password."` messages.
3. **Data Cascades:** Deleting a user account deletes their profile, conversations, feedback, and refresh tokens via PostgreSQL foreign key `ON DELETE CASCADE`. It does NOT touch shared pedestrian sensor or Dublin corridor datasets.
4. **Planned Enhancements for Production:**
   - Asymmetric JWT signing (RS256 / EdDSA) for decentralized microservice verification.
   - Redis-backed distributed blacklisting for immediate access token revocation before 15m expiration.
   - Per-IP rate limiting on `/api/v1/auth/login` and `/api/v1/vision/predict`.
