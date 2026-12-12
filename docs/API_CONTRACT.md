# Passora — API Contract and Security

## 1. API Overview

Passora exposes REST APIs through FastAPI using JSON request and response bodies.

All business operations follow REQUIREMENTS.md. Persistence and transaction behaviour follow DATABASE.md.

API contracts must remain consistent between backend implementation, frontend integration, OpenAPI documentation, and automated tests.

## 2. API Conventions

| Aspect | Convention |
|---|---|
| Base path | /api |
| Data format | JSON |
| Content-Type | application/json |
| Authentication | Bearer JWT |
| Field naming | snake_case |
| Resource identifiers | UUID |
| Monetary values | Decimal strings |
| Timestamps | ISO 8601 UTC |
| Currency | INR |
| Success responses | Direct resource objects or collections |
| Error responses | Standardized error object |
| Documentation | OpenAPI and Swagger UI |

Example monetary representation:

    "ticket_price": "499.99"

Example timestamp:

    "starts_at": "2027-01-20T13:30:00Z"

Do not serialize monetary values as binary floating-point numbers.

Request schemas must reject unexpected fields where appropriate, particularly fields that could alter ownership, roles, prices, or inventory.

The exact response field names, supporting routes, and status-code mappings below are proposed implementation contracts. Confirm them before implementing the affected endpoints.

## 3. Endpoint Registry

### Mandatory Endpoints [P0]

| Method | Endpoint | Access | Success |
|---|---|---|---|
| POST | /api/auth/register | Public | 201 |
| POST | /api/auth/login | Public | 200 |
| POST | /api/events | ADMIN | 201 |
| GET | /api/events | Authenticated | 200 |
| GET | /api/events/search | Authenticated | 200 |
| PUT | /api/events/{id} | ADMIN | 200 |
| DELETE | /api/events/{id} | ADMIN | 204 |
| POST | /api/events/{id}/book | Authenticated | 201 |
| POST | /api/events/{id}/add-seats | ADMIN | 200 |
| GET | /api/bookings/me | Authenticated | 200 |
| POST | /api/bookings/{id}/cancel | Owner | 200 |

### Supporting Endpoints [P0]

| Method | Endpoint | Access | Success |
|---|---|---|---|
| GET | /api/auth/me | Authenticated | 200 |
| GET | /api/events/{id} | Authenticated | 200 |
| GET | /api/admin/events | ADMIN | 200 |
| PUT | /api/events/{id}/image | ADMIN | 200 |
| GET | /api/events/{id}/image-url | Authenticated | 200 |

### Enhancement Endpoints [P1]

| Method | Endpoint | Access | Success |
|---|---|---|---|
| GET | /api/public/events | Public | 200 |
| GET | /api/public/events/search | Public | 200 |
| GET | /api/public/events/{id} | Public | 200 |
| GET | /api/admin/metrics | ADMIN | 200 |
| GET | /api/health/live | Public | 200 |
| GET | /api/health/ready | Public | 200 |

Register static routes such as /events/search before dynamic routes such as /events/{id}.

Do not introduce public access to mandatory protected endpoints.

## 4. Shared Response Schemas

### 4.1 UserResponse

    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Amit",
      "email": "user@example.com",
      "role": "USER",
      "created_at": "2026-12-11T06:00:00Z"
    }

| Field | Type |
|---|---|
| id | UUID |
| name | string |
| email | string |
| role | USER or ADMIN |
| created_at | datetime |

Never expose password_hash or authentication secrets.

### 4.2 EventResponse

    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "event_code": "MUSIC-001",
      "name": "Winter Music Festival",
      "venue": "City Convention Centre",
      "category": "CONCERT",
      "starts_at": "2027-01-20T13:30:00Z",
      "ticket_price": "499.99",
      "total_capacity": 100,
      "available_seats": 80,
      "created_at": "2026-12-11T06:00:00Z"
    }

Event lifecycle is derived from starts_at and available_seats.

DEMO-001 additive response fields (present on event list, search, details,
admin list, create, and update responses): `description`, `image_url`,
`banner_url`, `image_alt`, `image_source`, `image_source_url`, and
`image_credit` are nullable strings; `is_demo` is a boolean (false for
existing/ordinary events). Existing required fields and booking responses
are unchanged. Admin create accepts these optional fields; admin update
changes them only when explicitly supplied, allowing legacy update clients
to preserve existing presentation metadata. Explicit null clears an optional
string. Image and banner URLs must use HTTPS `images.pexels.com/photos/`;
source-page URLs must use HTTPS `www.pexels.com/photo/`. The backend validates
lengths and trusted hosts; frontend content is rendered as text, not HTML.

Private uploads add `has_uploaded_image`, a read-only boolean derived from the
internal `image_object_key`. The key itself must never appear in an event
response. Uploaded images are delivered only through short-lived signed URLs.

Do not expose internal persistence fields unnecessarily.

Admin responses may additionally include deleted_at if archived-event management is introduced.

### 4.3 BookingResponse

    {
      "id": "550e8400-e29b-41d4-a716-446655440002",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "event_id": "550e8400-e29b-41d4-a716-446655440001",
      "ticket_count": 2,
      "unit_price": "499.99",
      "total_price": "999.98",
      "status": "CONFIRMED",
      "booked_at": "2026-12-11T06:15:00Z",
      "cancelled_at": null,
      "event": {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "event_code": "MUSIC-001",
        "name": "Winter Music Festival",
        "venue": "City Convention Centre",
        "category": "CONCERT",
        "starts_at": "2027-01-20T13:30:00Z"
      }
    }

The nested event object provides sufficient information for booking history and confirmation displays.

The persisted booking quantity and response field are named ticket_count. The
mandatory booking request uses tickets, which maps to ticket_count after validation.

Historical booking prices must come from the booking record, not the current event price.

Historical event metadata follows the approved policy in REQUIREMENTS.md.

### 4.4 TokenResponse

    {
      "access_token": "<signed-jwt>",
      "token_type": "bearer",
      "expires_in": 1800,
      "user": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "Amit",
        "email": "user@example.com",
        "role": "USER",
        "created_at": "2026-12-11T06:00:00Z"
      }
    }

expires_in is expressed in seconds.

### 4.5 Collection Responses

Mandatory list endpoints return JSON arrays.

Example:

    [
      {
        "id": "<event-uuid>",
        "event_code": "MUSIC-001",
        "name": "Winter Music Festival",
        "venue": "City Convention Centre",
        "category": "CONCERT",
        "starts_at": "2027-01-20T13:30:00Z",
        "ticket_price": "499.99",
        "total_capacity": 100,
        "available_seats": 80,
        "created_at": "2026-12-11T06:00:00Z"
      }
    ]

An empty result returns:

    []

Do not return 404 for empty collections.

## 5. Authentication Endpoints

### 5.1 Register

    POST /api/auth/register

Access: Public.

Request:

    {
      "name": "Amit",
      "email": "user@example.com",
      "password": "<user-selected-password>"
    }

| Field | Required | Validation |
|---|---|---|
| name | Yes | Non-empty; approved length |
| email | Yes | Valid email; normalized |
| password | Yes | 15–128 characters |

Response: 201 Created, UserResponse.

Registration does not automatically issue an access token under the proposed contract.

The frontend redirects the user to login after successful registration.

Expected errors:

| Status | Error code |
|---|---|
| 409 | EMAIL_ALREADY_EXISTS |
| 422 | VALIDATION_ERROR |
| 429 | RATE_LIMIT_EXCEEDED [P1] |

Reject client-supplied role, password_hash, id, and created_at fields.

### 5.2 Login

    POST /api/auth/login

Access: Public.

Request:

    {
      "email": "user@example.com",
      "password": "<user-password>"
    }

Response: 200 OK, TokenResponse.

Expected errors:

| Status | Error code |
|---|---|
| 401 | INVALID_CREDENTIALS |
| 422 | VALIDATION_ERROR |
| 429 | RATE_LIMIT_EXCEEDED [P1] |

Use the same invalid-credentials response for nonexistent accounts and incorrect passwords.

Return authentication responses with Cache-Control: no-store.

### 5.3 Current User

    GET /api/auth/me

Access: Authenticated.

Request header:

    Authorization: Bearer <access_token>

Response: 200 OK, UserResponse.

Expected errors: standard authentication errors.

Resolve current user data from the database.

### 5.4 Logout

No backend logout endpoint is required.

The frontend clears its access token, authentication state, and user-sensitive query cache.

Server-side token revocation and refresh tokens are outside scope.

## 6. Event Endpoints

### 6.1 Create Event

    POST /api/events

Access: ADMIN.

Request:

    {
      "event_code": "MUSIC-001",
      "name": "Winter Music Festival",
      "venue": "City Convention Centre",
      "category": "CONCERT",
      "starts_at": "2027-01-20T13:30:00Z",
      "ticket_price": "499.99",
      "available_seats": 100
    }

All fields are required.

The backend initializes total_capacity and available_seats from the supplied available_seats value.

Response: 201 Created, EventResponse.

Expected errors:

| Status | Error code |
|---|---|
| 409 | EVENT_CODE_ALREADY_EXISTS |
| 422 | VALIDATION_ERROR |
| 422 | INVALID_EVENT_START |

Standard authentication and authorization errors also apply.

### 6.2 List Upcoming Events

    GET /api/events

Access: Authenticated.

Response: 200 OK, EventResponse[].

Return eligible upcoming events according to EVT-02.

Sold-out events remain visible.

### 6.3 Search Events

    GET /api/events/search

Access: Authenticated.

All query parameters are optional.

| Parameter | Type | Purpose |
|---|---|---|
| name | string | Partial event-name match |
| venue | string | Partial venue match |
| category | enum | Category filter |
| date_from | datetime | Inclusive start-time lower bound |
| date_to | datetime | Inclusive start-time upper bound |
| min_price | decimal | Inclusive price lower bound |
| max_price | decimal | Inclusive price upper bound |

Example:

    GET /api/events/search?category=CONCERT&min_price=100&max_price=1000

Response: 200 OK, EventResponse[].

Expected errors:

| Status | Error code |
|---|---|
| 422 | VALIDATION_ERROR |
| 422 | INVALID_DATE_RANGE |
| 422 | INVALID_PRICE_RANGE |

Date parameters must contain timezone-aware timestamps.

The frontend converts user-selected local date ranges into appropriate UTC boundaries before submitting them.

Search matching and visibility rules follow EVT-03.

### 6.4 Event Details

    GET /api/events/{id}

Access: Authenticated.

Path parameter:

    id: UUID

Response: 200 OK, EventResponse.

Expected errors:

| Status | Error code |
|---|---|
| 404 | EVENT_NOT_FOUND |
| 422 | VALIDATION_ERROR |

Proposed visibility policy:

- Upcoming non-archived events are accessible.
- Started non-archived events may remain accessible to authenticated users.
- Archived events are not accessible through this endpoint.

Booking eligibility is evaluated independently from detail visibility.

### 6.5 Update Event

    PUT /api/events/{id}

Access: ADMIN.

Request:

    {
      "event_code": "MUSIC-001",
      "name": "Winter Music Festival",
      "venue": "Main Convention Centre",
      "category": "CONCERT",
      "starts_at": "2027-01-20T13:30:00Z",
      "ticket_price": "599.99",
      "total_capacity": 90
    }

All editable metadata fields are required.

total_capacity is optional. When omitted, capacity remains unchanged.

The client must not submit available_seats as an independently editable field.

Capacity increases use the add-seats endpoint.

Response: 200 OK, EventResponse.

Expected errors:

| Status | Error code |
|---|---|
| 404 | EVENT_NOT_FOUND |
| 409 | EVENT_CODE_ALREADY_EXISTS |
| 409 | EVENT_HAS_CONFIRMED_BOOKINGS |
| 409 | CAPACITY_BELOW_ALLOCATED_SEATS |
| 422 | CAPACITY_INCREASE_NOT_ALLOWED |
| 422 | INVALID_EVENT_START |
| 422 | VALIDATION_ERROR |

Apply the entire update atomically.

### 6.6 Delete Event

    DELETE /api/events/{id}

Access: ADMIN.

Request body: None.

Response: 204 No Content.

A successful 204 response must not contain a JSON body.

Expected errors:

| Status | Error code |
|---|---|
| 404 | EVENT_NOT_FOUND |
| 409 | EVENT_HAS_CONFIRMED_BOOKINGS |
| 422 | VALIDATION_ERROR |

Proposed repeated-deletion behaviour: return 404 for an already archived event without modifying persistent state.

Deletion is implemented as archival according to EVT-06.

### 6.7 Add Seats

    POST /api/events/{id}/add-seats

Access: ADMIN.

Request:

    {
      "seats": 50
    }

seats must be a strict positive integer.

Response: 200 OK, EventResponse containing updated inventory.

Expected errors:

| Status | Error code |
|---|---|
| 404 | EVENT_NOT_FOUND |
| 409 | EVENT_ALREADY_STARTED |
| 422 | CAPACITY_LIMIT_EXCEEDED |
| 422 | VALIDATION_ERROR |

EVENT_ALREADY_STARTED applies if the proposed restriction on historical inventory changes is approved.

### 6.8 Upload Event Image

    PUT /api/events/{id}/image

Access: ADMIN.

Headers:

| Header | Requirement |
|---|---|
| Content-Type | `image/jpeg`, `image/png`, or `image/webp` |
| X-Image-Alt | Required descriptive text, 1-300 characters after trimming |

Request body is the raw image, limited to 5 MB. The backend verifies the file
signature as well as the declared content type. JSON and multipart payloads are
not accepted.

Response: 200 OK, EventResponse with `has_uploaded_image: true`, updated
`image_alt`, cleared external image URLs, and `image_source: "Admin upload"`.

The object is stored under the private `events/{id}/` prefix. A replacement
keeps the existing image until the database commit succeeds, then removes the
previous object. Storage failures return 503 without exposing provider details.

Expected errors:

| Status | Error code |
|---|---|
| 401 | AUTHENTICATION_REQUIRED |
| 403 | FORBIDDEN |
| 404 | EVENT_NOT_FOUND |
| 422 | VALIDATION_ERROR |
| 503 | SERVICE_UNAVAILABLE |

### 6.9 Event Image URL

    GET /api/events/{id}/image-url

Access: Authenticated.

Response: 200 OK.

    {
      "url": "https://<private-storage-host>/uploads/events/<event-id>/<key>?<signature>"
    }

The URL is HTTPS-only, expires after 15 minutes, and must not be persisted or
shared outside the authenticated session. This endpoint returns 404 when the
event does not exist or has no uploaded image.

Expected errors:

| Status | Error code |
|---|---|
| 401 | AUTHENTICATION_REQUIRED |
| 404 | EVENT_NOT_FOUND |
| 503 | SERVICE_UNAVAILABLE |

## 7. Booking Endpoints

### 7.1 Create Booking

    POST /api/events/{id}/book

Access: Authenticated.

Request:

    {
      "tickets": 2
    }

The request must not accept client-supplied user_id, unit_price, total_price, status, or booking timestamp.

Response: 201 Created, BookingResponse.

Expected errors:

| Status | Error code |
|---|---|
| 404 | EVENT_NOT_FOUND |
| 409 | EVENT_ALREADY_STARTED |
| 409 | INSUFFICIENT_SEATS |
| 409 | IDEMPOTENCY_CONFLICT [P1] |
| 422 | BOOKING_VALUE_LIMIT_EXCEEDED |
| 422 | VALIDATION_ERROR |

Example inventory conflict:

    {
      "error": {
        "code": "INSUFFICIENT_SEATS",
        "message": "The requested number of tickets is unavailable.",
        "details": {
          "requested_tickets": 4,
          "available_seats": 2
        }
      }
    }

The returned availability represents the state observed during request processing. It may change before another request is submitted.

### 7.2 Idempotency [P1]

Optional request header:

    Idempotency-Key: <uuid>

| Request condition | Response |
|---|---|
| New successful booking | 201 Created |
| Matching successful replay | 200 OK |
| Key reused for different request | 409 Conflict |
| Invalid key format | 422 Unprocessable Content |
| No key | Independent booking |

A matching replay returns the existing BookingResponse without repeating inventory deductions.

The frontend generates one UUID per booking intent and reuses it when retrying that same intent.

Generate a new key when the user intentionally creates a separate booking.

Do not automatically retry booking mutations without idempotency protection.

### 7.3 Personal Booking History

    GET /api/bookings/me

Access: Authenticated.

Response: 200 OK, BookingResponse[].

Return all personal confirmed and cancelled bookings, including bookings associated with archived events.

The authenticated principal determines ownership.

Do not accept a user_id query parameter to select another user's history.

### 7.4 Cancel Booking

    POST /api/bookings/{id}/cancel

Access: Booking owner.

Request body: None.

Response: 200 OK, updated BookingResponse.

Example changed fields:

    {
      "status": "CANCELLED",
      "cancelled_at": "2026-12-11T07:00:00Z"
    }

The actual response contains the complete BookingResponse.

Expected errors:

| Status | Error code |
|---|---|
| 404 | BOOKING_NOT_FOUND |
| 403 | BOOKING_OWNERSHIP_REQUIRED |
| 409 | BOOKING_ALREADY_CANCELLED |
| 409 | EVENT_ALREADY_STARTED |
| 422 | VALIDATION_ERROR |

Administrators cannot cancel bookings belonging to other users.

The proposed 403 ownership response is explicit but reveals that the booking exists. Returning 404 instead is an alternative privacy policy requiring confirmation.

## 8. Administrative Supporting APIs

### 8.1 Admin Event Listing

    GET /api/admin/events

Access: ADMIN.

Return all non-archived events, including upcoming, sold-out, and started events.

Response: 200 OK, EventResponse[].

Support the relevant search parameters from Section 6.3 where practical.

Optional proposed query parameter:

    lifecycle=AVAILABLE|SOLD_OUT|STARTED

Archived events are excluded from normal management listings.

Archive restoration is not supported.

### 8.2 Admin Metrics [P1]

    GET /api/admin/metrics

Access: ADMIN.

Proposed response:

    {
      "active_events": 20,
      "upcoming_events": 15,
      "sold_out_events": 3,
      "confirmed_bookings": 120,
      "cancelled_bookings": 10,
      "confirmed_tickets": 240,
      "upcoming_available_seats": 560,
      "confirmed_booking_value": "119997.60"
    }

Metric definitions:

| Metric | Meaning |
|---|---|
| active_events | All non-archived events |
| upcoming_events | Non-archived events that have not started |
| sold_out_events | Upcoming events with zero available seats |
| confirmed_bookings | All confirmed booking records |
| cancelled_bookings | All cancelled booking records |
| confirmed_tickets | Sum of confirmed booking quantities |
| upcoming_available_seats | Sum of availability across upcoming events |
| confirmed_booking_value | Sum of historical totals for confirmed bookings |

confirmed_booking_value represents reservation value, not collected revenue.

Compute metrics through database aggregation.

Do not expose customer identities or individual booking details.

## 9. Public Discovery APIs [P1]

| Endpoint | Behaviour |
|---|---|
| GET /api/public/events | Upcoming public event collection |
| GET /api/public/events/search | Public search using supported filters |
| GET /api/public/events/{id} | Public details for an eligible upcoming event |

Use the same discovery services and validation rules as protected discovery.

Do not duplicate business logic between public and protected routes.

Public responses may reuse EventResponse because it contains no private user information.

Public event details exclude archived and started events.

Public routes never permit booking, cancellation, or administrative mutations.

## 10. Pagination [P1]

Preserve the JSON array response format of mandatory collection endpoints.

Proposed pagination approach:

    GET /api/events?page=1&page_size=20

| Parameter | Proposed constraint |
|---|---|
| page | Integer >= 1 |
| page_size | Integer between 1 and 100 |
| Default page | 1 |
| Default page size when pagination requested | 20 |

When pagination is explicitly requested, return metadata through response headers:

    X-Total-Count: 125
    X-Page: 1
    X-Page-Size: 20
    X-Total-Pages: 7

Without pagination parameters, mandatory endpoints retain their original list behaviour.

New supporting endpoints may adopt pagination by default after approval.

Expose pagination headers through CORS configuration when required.

Apply deterministic ordering before pagination.

Do not silently change existing array responses into envelope objects.

## 11. Health Endpoints [P1]

### Liveness

    GET /api/health/live

Response: 200 OK.

    {
      "status": "ok"
    }

Liveness verifies that the application process can respond.

It must not depend on database availability.

### Readiness

    GET /api/health/ready

Healthy response: 200 OK.

    {
      "status": "ready"
    }

Unhealthy response: 503 Service Unavailable.

    {
      "error": {
        "code": "SERVICE_NOT_READY",
        "message": "The service is temporarily unavailable."
      }
    }

Readiness verifies required database connectivity using a bounded lightweight query.

Do not expose database URLs, infrastructure topology, credentials, or raw exceptions.

## 12. Standard Error Contract

All API errors use the following structure:

    {
      "error": {
        "code": "VALIDATION_ERROR",
        "message": "Request validation failed.",
        "details": {
          "fields": [
            {
              "field": "tickets",
              "message": "Must be a positive integer."
            }
          ]
        }
      }
    }

| Field | Requirement |
|---|---|
| error.code | Required stable machine-readable identifier |
| error.message | Required safe human-readable message |
| error.details | Optional structured information |

Validation field paths may use dotted notation for nested fields.

Do not include raw submitted passwords, tokens, or sensitive input values in validation errors.

Frontend behaviour should depend on error.code rather than parsing human-readable messages.

Normalize FastAPI request-validation errors into this contract.

### HTTP Status Conventions

| Status | Meaning |
|---|---|
| 200 | Successful retrieval or operation |
| 201 | Resource created |
| 204 | Successful operation without response body |
| 400 | Malformed or unsupported request when applicable |
| 401 | Authentication missing or invalid |
| 403 | Authenticated but insufficient permission |
| 404 | Resource or endpoint unavailable |
| 405 | HTTP method not allowed |
| 409 | Conflict with current persistent state |
| 415 | Unsupported media type, if enforced |
| 422 | Request validation or invalid operation parameters |
| 429 | Rate limit exceeded |
| 500 | Unexpected internal failure |
| 503 | Temporary infrastructure or transaction failure |

### Shared Error Codes

| Code | Status | Meaning |
|---|---|---|
| AUTHENTICATION_REQUIRED | 401 | Missing bearer credentials |
| INVALID_TOKEN | 401 | Malformed, invalid, or unsupported token |
| TOKEN_EXPIRED | 401 | Token expiration exceeded |
| INVALID_CREDENTIALS | 401 | Login unsuccessful |
| FORBIDDEN | 403 | Insufficient role permissions |
| VALIDATION_ERROR | 422 | Invalid request fields |
| NOT_FOUND | 404 | Unknown endpoint or generic resource |
| METHOD_NOT_ALLOWED | 405 | Unsupported HTTP method |
| RATE_LIMIT_EXCEEDED | 429 | Request limit exceeded |
| TRANSACTION_CONFLICT | 503 | Retryable database contention |
| SERVICE_UNAVAILABLE | 503 | Temporary infrastructure failure |
| INTERNAL_ERROR | 500 | Unexpected server failure |

Endpoint-specific codes are defined alongside their respective endpoints.

For authenticated-resource 401 responses, include:

    WWW-Authenticate: Bearer

Preserve required framework-generated headers when normalizing HTTP errors.

Unexpected errors must not disclose stack traces, SQL statements, filesystem paths, or internal implementation details.

## 13. Request Validation

Use Pydantic request schemas and explicit domain validation.

| Input category | Enforcement |
|---|---|
| UUID | Valid UUID representation |
| Required strings | Non-empty after permitted normalization |
| Password | Exact supplied value; no trimming |
| Ticket quantities | Strict integers |
| Capacity | Strict integer within approved limits |
| Money | Finite Decimal within approved precision |
| Timestamps | Timezone-aware ISO 8601 |
| Role and category | Supported enumeration |
| Search ranges | Lower bound <= upper bound |
| Unknown mutation fields | Reject |

Monetary request values should use decimal strings under the proposed contract.

Reject unsupported fractional precision before persistence because PostgreSQL NUMERIC may round values during storage.

Query parameters are transmitted as strings by HTTP. Parse them explicitly into their expected types.

Strict integer requirements for JSON bodies must reject booleans, numeric strings, and fractional values.

Field-level validation belongs in schemas. State-dependent validation belongs in services.

## 14. JWT Authentication

### Token Configuration

| Property | Value |
|---|---|
| Token type | Access token |
| Algorithm | HS256 |
| Lifetime | 30 minutes |
| Transport | Authorization bearer header |
| Signing secret | Environment-managed |
| Refresh token | Not supported |
| Server-side revocation | Not supported |

Proposed JWT claims:

    {
      "sub": "<user-uuid>",
      "iat": 1796968800,
      "exp": 1796970600,
      "iss": "passora",
      "aud": "passora-api"
    }

Required validation:

- Verify token signature.
- Explicitly allow only HS256.
- Require valid subject and expiration claims.
- Reject expired tokens.
- Validate issuer and audience if adopted.
- Validate the subject as a user UUID.
- Resolve the corresponding current user from the database.

Do not trust an algorithm selected by an unverified token header.

Do not use JWT contents as a substitute for current database authorization.

Avoid embedding passwords, password hashes, or unnecessary personal information in tokens.

Use a cryptographically random signing secret with at least 256 bits of entropy.

Reject missing, placeholder, or invalid production signing secrets during startup.

## 15. Authorization Architecture

Use centralized authentication and authorization dependencies.

Conceptual dependency interfaces:

    get_current_principal()
    require_admin()

Protected routers receive an authenticated principal rather than trusting identity fields supplied by clients.

Authorization layers:

    JWT validation
        -> Current user resolution
        -> Role authorization
        -> Resource ownership validation
        -> Business operation

Role restrictions are enforced before administrative service execution.

Booking ownership is enforced inside the relevant service and revalidated during protected mutation operations.

Frontend route guards improve usability but provide no independent security guarantee.

Do not expose endpoints for changing roles through public registration or customer operations.

## 16. Password Security

Use Argon2id for password hashing.

Requirements:

- Generate a unique salt through the hashing library.
- Store the encoded Argon2id hash.
- Verify passwords through the library's verification function.
- Never encrypt passwords for reversible storage.
- Never log passwords or hashes.
- Use a generic invalid-credentials response.
- Consider dummy-hash verification for nonexistent accounts to reduce timing differences.
- Rehash valid passwords when approved hashing parameters change.

Proposed minimum Argon2id configuration:

| Parameter | Value |
|---|---|
| Memory cost | 19 MiB |
| Time cost | 2 iterations |
| Parallelism | 1 |

Benchmark hashing parameters against the actual deployment environment.

Prefer stronger practical settings when resource capacity permits.

The proposed implementation library is argon2-cffi.

Password hashing should not occur while holding event inventory locks.

## 17. Frontend Authentication Security

Store the access token in React Context-backed in-memory state.

Do not persist tokens in:

- localStorage
- sessionStorage
- IndexedDB
- URLs
- Browser-accessible persistent cookies

Attach tokens through the centralized API client.

On protected-request authentication failure:

    1. Clear authentication state.
    2. Clear user-sensitive query cache.
    3. Cancel or ignore outstanding user-specific requests.
    4. Redirect to login.
    5. Display an appropriate session-expiration message.

A login failure must not trigger an infinite redirect or authentication-reset loop.

Page refresh intentionally clears authentication state.

Use safe internal redirect destinations after successful login. Do not allow arbitrary external redirect URLs.

In-memory storage reduces persistent token exposure but does not eliminate XSS risk.

Avoid rendering untrusted HTML and unnecessary use of dangerouslySetInnerHTML.

## 18. CORS Configuration

Use explicit environment-configured frontend origins.

Example development origin:

    http://localhost:5173

Production origins must match the verified deployed frontend URL.

Proposed configuration:

| Setting | Value |
|---|---|
| allow_origins | Explicit configured origins |
| allow_credentials | False |
| allow_methods | GET, POST, PUT, DELETE, OPTIONS |
| allow_headers | Authorization, Content-Type, Idempotency-Key |
| expose_headers | Pagination headers and request identifier when enabled |

Bearer authentication does not require credentialed cookie requests.

Do not use wildcard production origins.

CORS is a browser access-control mechanism, not a replacement for authentication or authorization.

Ensure CORS headers are present on applicable error responses.

## 19. Rate Limiting [P1]

Apply configurable rate limiting to authentication endpoints.

Proposed initial limits:

| Endpoint | Limit |
|---|---|
| Registration | 5 attempts per 15 minutes per client IP |
| Login | 10 attempts per 5 minutes per client IP |
| Login identity | 5 failed attempts per 5 minutes per normalized email and client IP |

Return:

    HTTP 429 Too Many Requests
    Retry-After: <seconds>

    {
      "error": {
        "code": "RATE_LIMIT_EXCEEDED",
        "message": "Too many requests. Please try again later."
      }
    }

Implementation constraints:

- Use bounded in-memory storage for the initial single-instance deployment.
- Expire obsolete rate-limit records.
- Avoid logging raw authentication credentials.
- Do not disclose account existence through rate-limit responses.
- Trust forwarded client IP headers only from configured trusted proxies.
- Do not introduce permanent account lockouts.

In-memory rate limiting resets on process restart and does not coordinate across workers or application instances.

Document this limitation. Distributed rate limiting is outside the initial scope.

## 20. API Security and Operational Controls

### Transport and Headers

- Require HTTPS in deployed environments.
- Use Cache-Control: no-store for authentication responses and sensitive personal responses.
- Configure X-Content-Type-Options: nosniff where appropriate.
- Configure frontend security headers according to the deployment environment.
- Enable HSTS only after confirming correct HTTPS configuration.

### Input and Resource Protection

- Use parameterized database queries.
- Reject mass-assignment attempts.
- Enforce approved request field limits.
- Bound request-body sizes through the application or deployment infrastructure.
- Do not accept arbitrary file uploads or executable content.
- Avoid unnecessary sensitive response fields.

### Logging

Log operational information such as:

    request_id
    HTTP method
    route template
    status code
    duration_ms
    sanitized error code

Never log:

    passwords
    password hashes
    bearer tokens
    Authorization headers
    JWT signing secrets
    database credentials
    unrestricted request bodies

Request identifiers may be returned through:

    X-Request-ID: <uuid>

Validate or replace untrusted incoming request identifiers.

### Configuration

Required backend environment settings include:

    DATABASE_URL
    JWT_SECRET
    JWT_ALGORITHM
    ACCESS_TOKEN_EXPIRE_MINUTES
    CORS_ALLOWED_ORIGINS
    APP_ENV

JWT_SECRET and ACCESS_TOKEN_EXPIRE_MINUTES are the approved canonical setting names.

Optional settings may include:

    JWT_ISSUER
    JWT_AUDIENCE
    LOG_LEVEL
    RATE_LIMIT_ENABLED
    DATABASE_LOCK_TIMEOUT_MS

Use validated settings and environment-specific configuration.

The approved algorithm and token lifetime must not be silently changed through environment configuration.

## 21. API Documentation

Use FastAPI-generated OpenAPI documentation.

Development endpoints:

    /docs
    /redoc
    /openapi.json

Document:

- Endpoint purpose.
- Authentication requirements.
- Request schemas.
- Response schemas.
- Supported filters.
- Expected status codes.
- Error examples.
- Idempotency behaviour where applicable.

Configure the OpenAPI bearer authentication scheme for interactive testing.

OpenAPI definitions must match actual runtime behaviour.

The proposed production policy is to disable interactive documentation or restrict its access while retaining an appropriate API specification.

Do not expose internal administrative CLI operations as public HTTP endpoints.

## 22. Frontend Integration Contract

The frontend API client must correctly handle:

| Response | Client behaviour |
|---|---|
| 200 or 201 | Parse expected response schema |
| 204 | Complete successfully without JSON parsing |
| 401 on protected request | Clear session and redirect to login |
| 403 | Display permission error |
| 404 | Display resource-unavailable state |
| 409 | Display conflict and refresh relevant data |
| 422 | Display field or operation validation errors |
| 429 | Respect Retry-After and display rate-limit feedback |
| 500 or 503 | Display recoverable service error |
| Network failure | Display connectivity error |

Do not automatically retry unsafe mutations.

Read-only query retries must be bounded and must not repeatedly retry authentication, authorization, or validation failures.

When a booking request has an ambiguous network failure, do not assume that no booking was created. Use the same idempotency key when available or refresh booking history before initiating another reservation.

Do not display booking success until a successful backend response confirms the operation.

## 23. Contract Verification

Every implemented endpoint must have automated verification covering applicable cases:

- Successful request and response schema.
- Required field validation.
- Invalid field types and values.
- Missing or invalid authentication.
- Insufficient role permissions.
- Resource ownership.
- Missing resources.
- Business-state conflicts.
- Persistence side effects.
- Rollback on failed mutations.
- Sensitive-field exclusion.
- Standardized error responses.

Additional security verification includes:

- Expired JWT rejection.
- Invalid signature rejection.
- Unsupported algorithm rejection.
- Registration privilege-escalation attempts.
- Unauthorized administrative operations.
- Cross-user booking access attempts.
- CORS behaviour.
- Rate-limit behaviour when enabled.

Detailed test scenarios belong in TESTING.md.

## 24. Proposed Defaults Requiring Confirmation

| Item | Proposed decision |
|---|---|
| Registration response | UserResponse; separate login required |
| Login response | JWT, expiration, token type, and user object |
| Supporting endpoints | Registry in Section 3 |
| Monetary input | Decimal strings |
| Response field names | Schemas in Section 4 |
| Event update | Full editable metadata; optional total_capacity |
| Started event detail | Accessible to authenticated users |
| Repeated archival | 404 without additional mutation |
| Unauthorized booking cancellation | 403; alternatively 404 for privacy |
| Idempotency replay | 200 with existing booking representation |
| Pagination | Explicit parameters and response headers |
| Admin metrics | Definitions in Section 8.2 |
| JWT issuer and audience | passora and passora-api |
| JWT library | PyJWT |
| Password library | argon2-cffi |
| Argon2id parameters | Section 16; benchmark before release |
| Rate limits | Section 19 |
| Production Swagger UI | Disabled or access-restricted |
| Request body limit | Determine from actual deployment needs |
| Error mappings | Endpoint-specific codes and Section 12 |

Confirm these decisions before implementing their corresponding contracts.

Record approved changes in this document and update affected frontend types and tests.

## 25. API Acceptance Criteria

The API layer is complete when:

- Every mandatory endpoint is implemented and documented.
- Request and response schemas match the approved contract.
- Authentication, authorization, and ownership restrictions are enforced.
- Errors follow a consistent and safe response structure.
- Invalid mutations leave persistent state unchanged.
- Frontend integration uses actual backend responses.
- Automated API and security tests pass.
- OpenAPI documentation reflects implemented behaviour.
- No credentials or sensitive internal information are exposed.
- Optional endpoints are either verified or explicitly marked as deferred.
