# Passora — Requirements and Business Rules

## 1. Product Overview

Passora is a full-stack event ticket booking platform enabling customers to discover events, reserve tickets, view booking history, and cancel eligible reservations. Administrators manage events, pricing, scheduling, and ticket inventory.

The platform prioritizes secure access, transactional consistency, reliable booking operations, responsive user experiences, and maintainable engineering.

Passora handles ticket reservations and booking values, not actual payment processing.

## 2. Scope and Priorities

| Priority | Scope |
|---|---|
| P0 | Authentication, event management, discovery, booking, cancellation, inventory consistency, responsive frontend, testing, and local reproducibility |
| P1 | Public discovery, idempotency, pagination, admin metrics, rate limiting, visual polish, CI/CD, health checks, and live deployment |
| P2 | Extended performance testing, advanced observability, automated rollback, and optional refinements |

Complete P0 before expanding optional functionality. Defer enhancements only through explicit approval.

## 3. Roles and Permissions

| Capability | Guest | USER | ADMIN |
|---|---|---|---|
| Register and log in | Yes | Yes | Yes |
| Public event discovery [P1] | Yes | Yes | Yes |
| Protected event discovery | No | Yes | Yes |
| View event details | Public API only [P1] | Yes | Yes |
| Book tickets | No | Yes | Yes |
| View personal bookings | No | Yes | Yes |
| Cancel eligible personal bookings | No | Yes | Yes |
| Create, update, and delete events | No | No | Yes |
| Add seats and reduce capacity | No | No | Yes |
| Access admin dashboard | No | No | Yes |
| View another user's booking history | No | No | No |
| Cancel another user's booking | No | No | No |

Administrators inherit customer capabilities but cannot bypass booking ownership rules.

Public registration always creates USER accounts. ADMIN accounts are provisioned through a secure administrative CLI command.

## 4. Domain Entities

| Entity | Required information |
|---|---|
| User | UUID, name, normalized email, password hash, role, creation timestamp |
| Event | UUID, unique event code, name, venue, category, start timestamp, ticket price, total capacity, available seats, creation timestamp, deletion timestamp |
| Booking | UUID, user reference, event reference, ticket quantity, unit price snapshot, total price, booking timestamp, status, cancellation timestamp |
| Booking extension [P1] | Optional user-scoped idempotency key |

Supported event categories: CONCERT, CONFERENCE, SPORTS, THEATRE.

Supported roles: USER, ADMIN.

Supported booking statuses: CONFIRMED, CANCELLED.

All primary identifiers use UUIDv4. Detailed field types, constraints, relationships, and indexes belong in DATABASE.md.

## 5. Authentication Requirements [P0]

| ID | Requirement and acceptance criteria |
|---|---|
| AUTH-01 | Register using name, email, and password. Persist exactly one USER account for valid input. |
| AUTH-02 | Normalize email by trimming surrounding whitespace and converting to lowercase. Reject duplicate normalized emails. |
| AUTH-03 | Require passwords of 15–128 characters without arbitrary composition rules. Never trim or normalize passwords. |
| AUTH-04 | Hash passwords using Argon2id. Never persist or return plaintext passwords. |
| AUTH-05 | Authenticate valid credentials and issue a signed JWT access token with a 30-minute expiration. |
| AUTH-06 | Reject invalid credentials using a generic error that does not disclose account existence. |
| AUTH-07 | Protect all mandatory event and booking endpoints using bearer authentication. |
| AUTH-08 | Verify the authenticated account and its current role against persistent user data. |
| AUTH-09 | Reject unauthorized administrative operations and attempts to manipulate account privileges. |
| AUTH-10 | Provision administrators through a secure CLI command without hardcoded credentials. |
| AUTH-11 | Logout clears the in-memory token and user-specific frontend cache. |
| AUTH-12 | Expired tokens and page refreshes require reauthentication because tokens are not persisted in browser storage. |

Logout does not revoke an already-issued JWT on the server. Tokens remain valid until expiration unless the associated account becomes invalid.

Authentication mechanisms, token validation, and security configuration belong in API_CONTRACT.md.

## 6. Event Management [P0]

### EVT-01 — Create Event

Administrators create events using an event code, name, venue, category, future start time, ticket price, and initial available seats.

Rules:

- Generate the event UUID and creation timestamp on the backend.
- Trim event codes and normalize them to uppercase.
- Reject duplicate normalized event codes.
- Require a supported category and non-empty event name and venue.
- Require a timezone-aware start timestamp strictly later than the current time.
- Accept non-negative ticket prices, including free events.
- Accept non-negative integer initial capacity, including zero.
- Set total capacity and available seats to the supplied initial inventory.
- Reject invalid requests without creating partial records.

### EVT-02 — Event Discovery

Authenticated users can retrieve upcoming events.

An event qualifies when:

    deleted_at IS NULL
    starts_at > current_time

Include sold-out upcoming events. Exclude started and archived events.

Return an empty collection when no events qualify. Use deterministic ordering.

### EVT-03 — Search and Filtering

Support the following optional filters:

| Filter | Behaviour |
|---|---|
| Event name | Case-insensitive partial matching |
| Venue | Case-insensitive partial matching |
| Category | Match supported category |
| Minimum start time | Inclusive lower boundary |
| Maximum start time | Inclusive upper boundary |
| Minimum price | Inclusive lower boundary |
| Maximum price | Inclusive upper boundary |

Combine supplied filters using AND semantics. Reject inverted ranges and invalid filter values.

Search operates only on eligible upcoming events. Search without filters behaves consistently with normal discovery.

Treat search input as literal text rather than executable SQL patterns.

### EVT-04 — Event Details

Provide sufficient event information for customers to evaluate booking eligibility, including name, code, venue, category, start time, price, and availability.

Deleted events must not be accessible through normal customer discovery. Historical booking displays may reference archived events.

### EVT-05 — Update Event

Administrators may modify event code, name, venue, category, ticket price, start time, and capacity subject to the following restrictions:

- Preserve normalized event code uniqueness.
- Do not change the start time while confirmed bookings exist.
- Do not reschedule an event into the past or to the current time.
- Cancelled bookings do not prevent rescheduling.
- Price changes affect future bookings only.
- Capacity reductions must not invalidate confirmed bookings.
- Capacity increases use the dedicated add-seats operation.
- Archived events cannot be modified.
- Event identifiers and creation timestamps are immutable.
- Failed updates leave existing data unchanged.

Submitting an unchanged start timestamp does not constitute rescheduling.

### EVT-06 — Delete Event

Use soft deletion to preserve event identity and historical bookings.

| Event condition | Deletion permitted |
|---|---|
| Upcoming with no confirmed bookings | Yes |
| Upcoming with confirmed bookings | No |
| Started with confirmed bookings | Yes |
| Started without confirmed bookings | Yes |
| Already archived | No additional state change |

Archived events cannot accept bookings, receive additional seats, or undergo normal updates.

Archival must not automatically cancel reservations or restore inventory.

Event restoration is outside scope.

## 7. Event Lifecycle

Derive event state from existing fields instead of persisting a redundant lifecycle status.

Evaluate conditions in the following order:

| Condition | Derived state |
|---|---|
| deleted_at is not null | ARCHIVED |
| starts_at <= current_time | STARTED |
| available_seats = 0 | SOLD_OUT |
| Otherwise | AVAILABLE |

AVAILABLE and SOLD_OUT events appear in upcoming discovery.

STARTED includes historical events because no separate event end timestamp exists.

Booking the final available seats produces SOLD_OUT. Eligible cancellation or seat addition can restore availability before the event starts.

ARCHIVED is terminal within the current scope.

## 8. Inventory Rules [P0]

### INV-01 — Inventory Invariant

For every event:

    allocated_seats = SUM(confirmed booking quantities)

    total_capacity >= 0
    available_seats >= 0
    available_seats <= total_capacity

    available_seats = total_capacity - allocated_seats

If no confirmed bookings exist, allocated seats equal zero.

This invariant must hold after every committed inventory-changing operation.

### INV-02 — Inventory Operations

| Operation | Capacity change | Availability change |
|---|---:|---:|
| Create event with N seats | Initialize to N | Initialize to N |
| Book N tickets | None | -N |
| Cancel N tickets | None | +N |
| Add N seats | +N | +N |
| Reduce capacity by N | -N | -N |
| Change event price | None | None |
| Archive event | None | None |

### INV-03 — Add Seats

Only administrators may add seats.

The requested quantity must be a strict positive integer. Increase total capacity and available seats by the same quantity.

Existing bookings remain unchanged. Reject invalid additions, overflow, and operations against archived events.

### INV-04 — Reduce Capacity

A proposed capacity is valid only when:

    proposed_capacity >= allocated_seats

Calculate:

    new_available_seats = proposed_capacity - allocated_seats

Example: An event with capacity 100 and 30 allocated seats may be reduced to 30, leaving zero available seats. Reducing it to 29 must be rejected.

Clients cannot independently overwrite available seats.

## 9. Booking Requirements [P0]

### BOOK-01 — Booking Eligibility

A booking is permitted only when:

- The request is authenticated.
- The event exists and is not archived.
- The event start time is strictly later than the current time.
- Ticket quantity is a strict integer greater than or equal to one.
- Requested quantity does not exceed current available seats.

Reject zero, negative, fractional, boolean, missing, and string-valued ticket quantities.

Revalidate eligibility against protected current database state before modifying inventory.

### BOOK-02 — Successful Booking

A successful operation must:

1. Create a unique booking associated with the authenticated user and requested event.
2. Store the requested ticket quantity.
3. Capture the current event ticket price.
4. Calculate and persist the total booking price.
5. Set status to CONFIRMED and record the booking timestamp.
6. Deduct the booked quantity from available seats.
7. Commit the booking and inventory deduction atomically.

Example: Booking two tickets priced at INR 500 from ten available seats produces a confirmed booking worth INR 1,000 and leaves eight available seats.

### BOOK-03 — Independent Bookings

Users may create multiple independent bookings for the same event.

Each booking has its own identifier, quantity, price snapshot, timestamp, and lifecycle.

Cancelling one booking must not modify another booking.

### BOOK-04 — Failed Booking

Invalid requests, insufficient inventory, unavailable events, and transaction failures must not create booking records or modify inventory.

Do not persist FAILED or PENDING booking states.

## 10. Booking History and Cancellation [P0]

### CANCEL-01 — Personal Booking History

Return only bookings belonging to the authenticated user.

Include confirmed and cancelled bookings, historical prices, associated event information, quantity, timestamps, and status.

Historical bookings remain accessible after event archival.

### CANCEL-02 — Cancellation Eligibility

Cancellation is permitted only when:

    booking exists
    booking.user_id = authenticated_user.id
    booking.status = CONFIRMED
    event.starts_at > current_time

Administrators cannot bypass ownership restrictions.

Cancellation at the exact event start time or afterward is prohibited.

### CANCEL-03 — Successful Cancellation

Atomically:

- Change booking status from CONFIRMED to CANCELLED.
- Record the cancellation timestamp.
- Restore the original booked ticket quantity to event availability.

Preserve total capacity, booking ownership, ticket quantity, and historical prices.

### CANCEL-04 — Invalid Cancellation

Reject unauthorized, repeated, nonexistent, or late cancellation requests without modifying booking status or inventory.

Partial cancellation and booking reactivation are not supported.

### CANCEL-05 — Booking Lifecycle

    Creation -> CONFIRMED -> CANCELLED

CANCELLED is terminal.

For frontend presentation:

| Condition | Classification |
|---|---|
| CANCELLED | Cancelled |
| CONFIRMED and event starts in future | Upcoming |
| CONFIRMED and event has started | Past |

Cancelled classification takes precedence over event timing.

Past bookings remain confirmed and continue to represent allocated historical inventory.

## 11. Monetary and Time Rules

### MONEY-01 — Monetary Integrity

- Use INR as the sole currency.
- Use Decimal arithmetic and NUMERIC(12,2) persistence.
- Accept finite, non-negative values with no unsupported fractional precision.
- Maximum representable monetary value: 9,999,999,999.99.
- Reject monetary overflow rather than silently rounding or truncating.
- Calculate booking total as unit price multiplied by ticket quantity.
- Determine authoritative booking prices on the backend.
- Preserve unit and total price snapshots after event price changes or cancellation.

Example:

    unit_price = 499.99
    ticket_count = 3
    total_price = 1499.97

Cancellation does not represent a financial refund.

### TIME-01 — Time Integrity

- Store timezone-aware timestamps in UTC.
- Require timezone-aware event scheduling input.
- Display timestamps in the user's local timezone.
- Use the backend clock for authoritative comparisons.
- Use an injectable clock for deterministic testing.
- Evaluate time-sensitive mutation eligibility after acquiring relevant database locks.

An operation waiting for a lock until after event start must be rejected if it is no longer eligible.

## 12. Concurrency and Transactional Consistency [P0]

All operations affecting event inventory, pricing, scheduling, or archival must coordinate through the same event-level locking strategy.

| Competing operations | Required outcome |
|---|---|
| Booking vs booking | Never oversell available inventory |
| Cancellation vs cancellation | Restore tickets at most once |
| Booking vs cancellation | Preserve correct final inventory |
| Booking vs seat addition | Evaluate current serialized inventory |
| Booking vs capacity reduction | Never invalidate confirmed reservations |
| Booking vs archival | Never create bookings against archived events |
| Booking vs rescheduling | Preserve confirmed-booking scheduling restrictions |
| Booking vs price update | Capture the price applicable during the protected booking operation |
| Duplicate event creation | Persist at most one normalized event code |
| Duplicate registration | Persist at most one normalized email |

Acquire event locks before booking locks when both are required.

Revalidate business rules using current protected state. Roll back the entire transaction on failure.

Do not assume which concurrent request wins unless ordering is explicitly controlled.

Exact locking, isolation, transaction boundaries, and rollback implementation belong in DATABASE.md.

## 13. Approved Enhancements [P1]

### EXT-01 — Booking Idempotency

Support an optional UUID idempotency key identifying one booking intent.

Uniqueness scope:

    user_id + idempotency_key

Request identity:

    event_id + ticket_count

| Situation | Behaviour |
|---|---|
| New key and valid request | Create booking |
| Existing key, same event and quantity | Return existing booking identity |
| Existing key, different event or quantity | Reject conflict |
| No key supplied | Create independent booking |
| Failed transaction | Key remains available for retry |

Concurrent duplicate requests must produce at most one successful booking effect.

Cross-event key conflicts must roll back unsuccessful inventory changes before resolving the existing booking.

Replaying a successful request must not create another reservation or reactivate a cancelled booking.

### EXT-02 — Public Discovery

Provide separate public read-only endpoints for upcoming events, search, and event details.

Do not weaken authentication on mandatory protected endpoints.

Guests attempting to book must authenticate first.

### EXT-03 — Pagination

Support bounded server-side pagination for growing event and management listings.

Preserve filtering, deterministic ordering, and compatibility with existing mandatory list contracts.

### EXT-04 — Admin Metrics

Provide database-backed event, booking, and inventory summary metrics.

Do not derive authoritative totals from incomplete paginated results.

### EXT-05 — Authentication Abuse Protection

Apply basic configurable rate limiting to registration and login.

Document limitations of single-instance rate limiting.

## 14. Validation Boundaries

Approved constraints:

| Field | Constraint |
|---|---|
| Email | Valid, normalized, unique |
| Password | 15–128 characters |
| Event code | Non-empty, normalized uppercase, unique |
| Name and venue | Non-empty after trimming |
| Category | Supported enumeration |
| Event start | Timezone-aware; future on creation or rescheduling |
| Ticket price | Non-negative; NUMERIC(12,2) compatible |
| Initial capacity | Non-negative integer |
| Ticket quantity | Strict positive integer within availability |
| Added seats | Strict positive integer without overflow |
| Reduced capacity | Non-negative integer, not below allocated seats |
| Idempotency key [P1] | Valid UUID |

Reject invalid input rather than silently coercing, truncating, or correcting it.

### Proposed Defaults Requiring Confirmation

The following boundaries are recommended but not yet approved:

| Item | Proposed default |
|---|---|
| User name length | 1–100 characters |
| Email length | Maximum 254 characters |
| Event code length | 1–32 characters |
| Event code characters | Letters, digits, hyphens, underscores |
| Event name length | 1–150 characters |
| Venue length | 1–200 characters |
| Search text length | Maximum 150 characters |
| Maximum event capacity | 1,000,000 tickets (approved 2026-12-11) |
| Archived event codes | Remain permanently reserved |
| Started event inventory changes | Reject |
| Rescheduling started events | Allow only without confirmed bookings |
| Historical event metadata | Reference current event metadata; snapshot prices only |
| Event sorting | Start time ascending, UUID tie-breaker |
| Booking sorting | Booking timestamp descending, UUID tie-breaker |
| Idempotency replay representation | Return current persisted booking status |
| Blank optional text filters | Treat as absent |

Confirm these defaults before implementing affected schemas and business logic. Record approved changes here and in the architectural decision log where applicable.

## 15. Mandatory API Surface

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| POST | /api/events | ADMIN |
| GET | /api/events | Authenticated |
| GET | /api/events/search | Authenticated |
| PUT | /api/events/:id | ADMIN |
| DELETE | /api/events/:id | ADMIN |
| POST | /api/events/:id/book | Authenticated |
| POST | /api/events/:id/add-seats | ADMIN |
| GET | /api/bookings/me | Authenticated |
| POST | /api/bookings/:id/cancel | Booking owner |

Booking requests must support:

    {"tickets": 2}

Seat addition requests must support:

    {"seats": 50}

Supporting endpoints may be introduced for event details, current user information, administrative listings, public discovery, metrics, and health checks.

API_CONTRACT.md defines exact request schemas, response schemas, status codes, error codes, and security requirements.

## 16. Frontend Requirements

| ID | Capability | Acceptance criteria |
|---|---|---|
| UI-01 | Authentication | Registration, login, logout, protected navigation, and session-expiration handling |
| UI-02 | Discovery | Upcoming event cards, search, filters, availability indicators, and empty states |
| UI-03 | Event details | Event information, ticket selection, price summary, and booking action |
| UI-04 | Booking confirmation | Successful reservation details and unique booking reference |
| UI-05 | My Bookings | Upcoming, past, and cancelled booking classifications |
| UI-06 | Cancellation | Eligibility-based controls, confirmation dialog, and refreshed inventory |
| UI-07 | Administration | Event listing, creation, editing, deletion, and seat management |
| UI-08 | Feedback | Loading, validation, success, conflict, and error states |
| UI-09 | Responsiveness | Mobile, tablet, and desktop usability |
| UI-10 | Accessibility | Semantic HTML, labels, keyboard navigation, focus visibility, and sufficient contrast |

Disable booking actions for sold-out or started events. Prevent accidental repeated submissions while requests are pending.

Refresh affected event and booking data after successful mutations.

Use real backend APIs. Frontend validation and route protection supplement, but never replace, backend enforcement.

Detailed page layouts, components, visual identity, and state management belong in FRONTEND.md.

## 17. Non-Functional Requirements

| Area | Requirement |
|---|---|
| Persistence | PostgreSQL-backed users, events, and bookings with versioned migrations |
| Security | Secure password hashing, expiring tokens, RBAC, ownership checks, strict validation, environment-managed secrets, and explicit CORS |
| Reliability | Atomic transactions, database constraints, concurrency protection, and meaningful failure handling |
| Maintainability | Modular architecture, SOLID principles, clear responsibilities, type annotations, and consistent coding standards |
| Performance | Appropriate indexes, efficient database access, bounded pagination where applicable, and avoidance of unnecessary queries |
| Accessibility | Target WCAG 2.2 AA fundamentals without claiming unverified compliance |
| Reproducibility | Locked dependencies, documented configuration, isolated test environment, and repeatable local setup |
| Testability | Genuine TDD, unit tests, integration tests, concurrency tests, frontend interaction tests, and manual critical journey verification [P0]; automated E2E journeys [P1] |
| Observability [P1] | Structured logs, request identifiers, liveness and readiness checks |
| Deployment [P1] | Validated CI/CD pipeline, HTTPS, controlled migrations, and documented rollback |

Do not claim unmeasured performance, scalability, security certification, or accessibility compliance.

Implementation standards and verification targets belong in ENGINEERING.md and TESTING.md.

## 18. Scope Exclusions

Do not implement without explicit approval:

- Payment gateways, refunds, taxes, discounts, or multi-currency pricing.
- Individual seat selection, seating maps, QR codes, or barcode tickets.
- Email, SMS, push notifications, or waiting lists.
- Password recovery, email verification, social login, or refresh-token infrastructure.
- Profile editing, organizer accounts, or multi-tenant management.
- Ticket resale, ownership transfer, or partial cancellation.
- Reviews, ratings, recommendations, or external marketplace integrations.
- User-uploaded images, dark mode, or advanced analytics.
- Microservices, distributed messaging, or unnecessary infrastructure.

## 19. Acceptance and Traceability

Each requirement ID must map to an implementation task in PLAN.md and relevant verification scenarios in TESTING.md.

The product is release-ready when:

- All P0 requirements are implemented and verified.
- Customer and administrator workflows operate end-to-end.
- Authentication, authorization, and ownership restrictions are enforced.
- Concurrent operations preserve inventory and booking consistency.
- Historical booking records and prices remain accurate.
- Automated tests and applicable quality checks pass.
- Test code, fixtures, and configuration are committed to Git.
- Local setup succeeds from a fresh repository clone.
- Documentation reflects actual implementation and verification results.
- Deferred enhancements and known limitations are recorded.
- Human release approval is obtained.

Do not mark a requirement complete solely because corresponding code exists.

Any requirement change must identify its affected IDs, business impact, implementation consequences, and required test changes before approval.
