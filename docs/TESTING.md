# Passora — Testing and Quality Assurance

## 1. Testing Objectives

Testing must establish confidence in business correctness, security, persistence, concurrency, frontend behaviour, and system integration.

Primary objectives:

- Develop business functionality through genuine Test-Driven Development.
- Prevent inventory inconsistencies and unauthorized operations.
- Verify successful workflows and meaningful failure conditions.
- Detect regressions during incremental development.
- Maintain deterministic, reproducible automated tests.
- Preserve verifiable development history and actual test results.

Tests are permanent engineering assets and must receive the same quality attention as production code.

REQUIREMENTS.md defines expected behaviour. API_CONTRACT.md defines HTTP contracts. DATABASE.md defines persistence and concurrency mechanisms.

## 2. Testing Stack

| Tool | Responsibility |
|---|---|
| Pytest | Backend test execution |
| HTTPX | HTTP API integration testing |
| pytest-cov | Backend coverage measurement |
| PostgreSQL | Real persistence and concurrency verification |
| Vitest | Frontend test execution |
| React Testing Library | Component and interaction testing |
| MSW | Controlled API responses during frontend testing |
| Playwright | End-to-end browser verification |
| GitHub Actions | Automated quality gates [P1] |

Use approved dependencies and locked versions.

Do not introduce additional testing frameworks without a demonstrated requirement.

## 3. Test-Driven Development

### 3.1 Red-Green-Refactor

Apply TDD to backend business functionality and other behaviour-driven implementation where practical.

RED:

1. Select one defined behaviour from the assigned task.
2. Write a test expressing the expected outcome.
3. Execute the test.
4. Confirm that it fails because the required behaviour is missing or incorrect.
5. Preserve the failing test through an authorized RED commit.

GREEN:

1. Implement the smallest correct solution.
2. Execute the previously failing test.
3. Confirm that it passes.
4. Run relevant regression tests.
5. Preserve the implementation through an authorized GREEN commit.

REFACTOR:

1. Identify meaningful structural improvements.
2. Improve naming, responsibilities, duplication, or dependency boundaries.
3. Preserve externally observable behaviour.
4. Rerun relevant tests.
5. Create a separate commit only when actual refactoring occurred.

Repeat this cycle for subsequent behaviours.

A syntax error, missing dependency, broken fixture, or unavailable database does not establish a meaningful RED milestone.

### 3.2 Example Development Sequence

Behaviour: Reject a booking when requested tickets exceed available inventory.

    RED:
    Write a test requesting six tickets from an event
    with five available seats.

    Expected:
    - Request rejected.
    - No booking created.
    - Available seats remain five.

    GREEN:
    Implement inventory validation and verify the test passes.

    REFACTOR:
    Improve validation structure if necessary.

Illustrative commit history:

    test(booking): define insufficient inventory behaviour
    feat(booking): reject reservations exceeding inventory
    refactor(booking): simplify inventory validation

Each AI-assisted commit must follow the attribution policy in AGENTS.md and ENGINEERING.md.

### 3.3 Commit Granularity

Commit meaningful behavioural milestones rather than individual helper functions.

One behaviour may require changes across schemas, repositories, services, routers, and tests.

Keep related implementation changes together.

Do not:

- Write tests after implementation and represent them as test-first.
- Manufacture failing commits retrospectively.
- Delete valid tests to obtain passing results.
- Change expected behaviour without approval.
- Create unnecessary refactoring commits.
- Merge failing functionality into main.

Configuration, documentation, and infrastructure tasks require appropriate verification rather than artificial TDD cycles.

## 4. Testing Layers

| Layer | Purpose | External dependencies |
|---|---|---|
| Backend unit | Business decisions and service behaviour | Controlled test doubles where appropriate |
| Backend integration | HTTP contracts, repositories, persistence | Real PostgreSQL |
| Database concurrency | Competing transactions and locking | Independent PostgreSQL connections |
| Frontend unit | Formatting, validation, utilities | None or controlled dependencies |
| Frontend interaction | Components, forms, navigation, workflows | MSW |
| End-to-end [P1] | Complete user journeys | Running frontend, backend, test database |

Prioritize business-critical tests over trivial implementation details.

Do not mock PostgreSQL behaviour when verifying database constraints, locking, transactions, or migrations.

## 5. Test Directory Structure

    backend/
    |-- tests/
    |   |-- conftest.py
    |   |-- fixtures/
    |   |   |-- factories.py
    |   |   `-- clocks.py
    |   |
    |   |-- unit/
    |   |   |-- auth/
    |   |   |-- events/
    |   |   |-- bookings/
    |   |   `-- core/
    |   |
    |   |-- integration/
    |   |   |-- test_auth_api.py
    |   |   |-- test_events_api.py
    |   |   |-- test_bookings_api.py
    |   |   |-- test_admin_api.py
    |   |   |-- test_constraints.py
    |   |   `-- test_migrations.py
    |   |
    |   `-- concurrency/
    |       |-- test_concurrent_booking.py
    |       |-- test_concurrent_cancellation.py
    |       |-- test_inventory_races.py
    |       `-- test_idempotency.py
    |
    `-- pyproject.toml

    frontend/
    |-- tests/
    |   |-- setup.ts
    |   |-- unit/
    |   |-- integration/
    |   |   |-- auth/
    |   |   |-- events/
    |   |   |-- bookings/
    |   |   `-- admin/
    |   |-- mocks/
    |   |   |-- handlers.ts
    |   |   |-- server.ts
    |   |   `-- factories.ts
    |   `-- e2e/
    |       |-- customer.spec.ts
    |       |-- admin.spec.ts
    |       `-- authorization.spec.ts
    |
    |-- vitest.config.ts
    `-- playwright.config.ts

This is a target structure. Create test files incrementally alongside their corresponding behaviours.

Avoid empty placeholder test files.

## 6. Test Design Standards

### Naming

Use descriptive behaviour-oriented names.

Backend examples:

    test_registration_creates_user_with_hashed_password
    test_booking_rejects_insufficient_inventory
    test_cancellation_restores_original_ticket_count
    test_concurrent_bookings_do_not_oversell

Frontend examples:

    displays validation when ticket quantity is invalid
    disables reservation while booking is pending
    refreshes booking history after cancellation

### Arrange-Act-Assert

Structure tests using:

    Arrange: Establish required data and dependencies.
    Act: Execute the behaviour under test.
    Assert: Verify observable results and side effects.

Prefer one logical behaviour per test.

Multiple assertions are appropriate when verifying one atomic operation.

For example, successful booking verification should check the response, persisted booking, captured price, and inventory deduction together.

### General Rules

- Test observable behaviour rather than private implementation details.
- Use deterministic inputs and controlled timestamps.
- Parameterize equivalent validation cases.
- Keep test setup readable.
- Avoid excessive mocking and shared mutable state.
- Do not depend on execution order.
- Do not use arbitrary sleep calls for synchronization.
- Use synthetic data without real personal information.
- Keep assertions specific enough to detect incorrect behaviour.

## 7. Fixtures and Test Isolation

### 7.1 Backend Fixtures

Provide reusable fixtures or factories for:

| Fixture | Responsibility |
|---|---|
| test_settings | Isolated test configuration |
| test_engine | PostgreSQL test connection |
| db_session | Controlled database session |
| app | FastAPI application with test dependencies |
| client | HTTPX API test client |
| user_factory | Create ordinary test users |
| admin_factory | Create administrative users |
| event_factory | Create events with configurable attributes |
| booking_factory | Create consistent booking records |
| auth_headers | Valid test bearer credentials |
| fixed_clock | Deterministic current time |

Factories should allow explicit overrides while providing valid defaults.

Booking fixtures must preserve the inventory invariant.

Do not insert confirmed bookings without accounting for allocated seats unless deliberately testing corrupted data.

Use actual authentication endpoints in authentication integration tests.

Other protected endpoint tests may use generated test tokens to avoid unnecessary repeated login operations.

### 7.2 Database Isolation

Use a dedicated PostgreSQL test database.

Before running tests:

- Verify that test configuration targets the intended test database.
- Apply Alembic migrations.
- Ensure no production credentials are present.
- Prevent accidental destructive operations against non-test environments.

Approved integration isolation uses committed fixtures and explicit cleanup.

Because authentication uses a separate database session, authentication fixtures must be visible to that session.

Required fixture approach:

- Commit required fixture data.
- Allow application services to execute real commits.
- Clean affected test records between tests.

This avoids relying on uncommitted fixtures that separate authentication sessions cannot observe.

Initial serial execution remains the proposed default in Section 21; shared fixture
cleanup must never run concurrently without approved worker-specific isolation.

Concurrency tests always use committed fixtures and independent connections.

### 7.3 Controllable Clock

Inject a fixed clock into time-dependent services.

Test boundaries using:

    current_time < event_start
    current_time = event_start
    current_time > event_start

Do not rely on the actual wall clock for deterministic business-rule tests.

For lock-wait scenarios, use a controllable thread-safe clock that can advance while a transaction waits.

### 7.4 Frontend Fixtures

Use MSW handlers for controlled API behaviour.

Provide reusable factories for:

- Users and administrators.
- Upcoming and sold-out events.
- Confirmed and cancelled bookings.
- Successful authentication responses.
- Validation and business-conflict responses.
- Expired sessions.
- Network and server failures.

Create a fresh QueryClient and authentication provider state for each test.

Reset MSW handlers after each test.

Unexpected network requests should fail tests rather than reaching external services.

Disable automatic retries in ordinary frontend tests unless retry behaviour is being tested explicitly.

## 8. Backend Unit Test Scenarios [P0]

Unit tests focus on business decisions and service behaviour without requiring the complete HTTP stack.

| Test ID | Requirement | Scenario |
|---|---|---|
| UT-A01 | AUTH-02 | Normalize email consistently |
| UT-A02 | AUTH-03 | Enforce password length boundaries |
| UT-A03 | AUTH-04 | Hash and verify passwords correctly |
| UT-A04 | AUTH-05 | Generate tokens with required claims |
| UT-A05 | AUTH-06 | Reject invalid credentials |
| UT-A06 | AUTH-09 | Prevent privilege escalation |
| UT-E01 | EVT-01 | Normalize event codes |
| UT-E02 | EVT-01 | Reject invalid scheduling input |
| UT-E03 | EVT-01 | Accept free events and zero capacity |
| UT-E04 | EVT-03 | Validate search range boundaries |
| UT-E05 | EVT-05 | Reject prohibited rescheduling |
| UT-E06 | EVT-06 | Evaluate archival eligibility |
| UT-E07 | INV-03 | Validate seat additions |
| UT-E08 | INV-04 | Validate capacity reduction |
| UT-B01 | BOOK-01 | Reject invalid ticket quantities |
| UT-B02 | BOOK-01 | Reject insufficient availability |
| UT-B03 | BOOK-01 | Reject started or archived events |
| UT-B04 | BOOK-02 | Calculate exact booking value |
| UT-B05 | BOOK-02 | Reject monetary overflow |
| UT-C01 | CANCEL-02 | Reject cancellation by non-owner |
| UT-C02 | CANCEL-02 | Reject cancellation at event start |
| UT-C03 | CANCEL-04 | Reject repeated cancellation |
| UT-C04 | CANCEL-03 | Preserve original booking attributes |
| UT-T01 | TIME-01 | Verify exact time-boundary behaviour |

Test the actual service or validation component responsible for each behaviour.

Do not create duplicate standalone business-rule functions solely to make unit testing easier.

Use real cryptographic libraries when verifying password hashing and token validation.

## 9. Backend API Integration Scenarios [P0]

Use HTTPX with the FastAPI application and real PostgreSQL persistence.

Every mandatory endpoint requires successful and applicable failure-path verification.

### 9.1 Authentication

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-A01 | AUTH-01 | Valid registration returns a persisted USER |
| IT-A02 | AUTH-02 | Duplicate normalized email is rejected |
| IT-A03 | AUTH-03 | Invalid password length is rejected |
| IT-A04 | AUTH-01 | Missing or invalid fields are rejected |
| IT-A05 | AUTH-04 | Stored password is hashed and excluded from responses |
| IT-A06 | AUTH-05 | Valid login returns usable JWT |
| IT-A07 | AUTH-06 | Incorrect password returns generic 401 |
| IT-A08 | AUTH-06 | Unknown account returns equivalent 401 |
| IT-A09 | AUTH-07 | Protected endpoint rejects missing token |
| IT-A10 | AUTH-07 | Invalid signature is rejected |
| IT-A11 | AUTH-07 | Expired token is rejected |
| IT-A12 | AUTH-07 | Unsupported token algorithm is rejected |
| IT-A13 | AUTH-08 | Current account and role are resolved |
| IT-A14 | AUTH-09 | Registration cannot create ADMIN |
| IT-A15 | AUTH-09 | USER cannot access administrative endpoints |
| IT-A16 | AUTH-10 | Secure CLI provisions an ADMIN |
| IT-A17 | AUTH-10 | Duplicate administrator email is rejected |

Verify applicable status codes and error structures against API_CONTRACT.md.

### 9.2 Event Creation and Discovery

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-E01 | EVT-01 | ADMIN creates a valid event |
| IT-E02 | EVT-01 | Duplicate normalized event code is rejected |
| IT-E03 | EVT-01 | Past or current start time is rejected |
| IT-E04 | EVT-01 | Negative price is rejected |
| IT-E05 | EVT-01 | Invalid capacity is rejected |
| IT-E06 | EVT-01 | Unsupported category is rejected |
| IT-E07 | EVT-01 | Free event creation succeeds |
| IT-E08 | EVT-01 | Zero-capacity event creation succeeds |
| IT-E09 | EVT-02 | Upcoming events are returned |
| IT-E10 | EVT-02 | Started events are excluded |
| IT-E11 | EVT-02 | Archived events are excluded |
| IT-E12 | EVT-02 | Sold-out upcoming events remain visible |
| IT-E13 | EVT-02 | Empty discovery returns an empty array |
| IT-E14 | EVT-04 | Valid event detail is returned |
| IT-E15 | EVT-04 | Unknown or archived event is unavailable |

Administrative listing (GET /api/admin/events), implemented in EVT-003:

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-M01 | UI-07 | ADMIN receives upcoming, sold-out, and started non-archived events |
| IT-M02 | EVT-06 | Archived events are excluded, including after archival |
| IT-M03 | UI-07 | No matching events returns 200 with an empty array |
| IT-M04 | AUTH-07 | Missing or invalid authentication is rejected |
| IT-M05 | AUTH-09 | USER cannot access the administrative listing |
| IT-M06 | UI-07 | Response follows EventResponse[] with deterministic ordering |

Use approved ordering and error contracts. Optional admin filters and lifecycle
parameters remain subject to contract approval before adding corresponding tests.

### 9.3 Search and Filtering

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-S01 | EVT-03 | Case-insensitive partial name matching |
| IT-S02 | EVT-03 | Case-insensitive partial venue matching |
| IT-S03 | EVT-03 | Category filtering |
| IT-S04 | EVT-03 | Inclusive date boundaries |
| IT-S05 | EVT-03 | Inclusive price boundaries |
| IT-S06 | EVT-03 | Multiple filters use AND semantics |
| IT-S07 | EVT-03 | Search without filters matches discovery |
| IT-S08 | EVT-03 | Inverted date range is rejected |
| IT-S09 | EVT-03 | Inverted price range is rejected |
| IT-S10 | EVT-03 | No matching events returns empty array |
| IT-S11 | EVT-03 | Wildcard characters are treated literally |
| IT-S12 | EVT-03 | SQL-like malicious input cannot alter query behaviour |

Use parameterized tests for equivalent filter validation cases.

### 9.4 Event Updates and Inventory

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-E16 | EVT-05 | ADMIN updates editable metadata |
| IT-E17 | EVT-05 | Updating to duplicate event code fails |
| IT-E18 | EVT-05 | Valid rescheduling without confirmed bookings succeeds |
| IT-E19 | EVT-05 | Rescheduling with confirmed bookings fails |
| IT-E20 | EVT-05 | Cancelled bookings do not prevent rescheduling |
| IT-E21 | EVT-05 | Unchanged timestamp does not trigger rescheduling restriction |
| IT-E22 | EVT-05 | Price update preserves historical booking prices |
| IT-E23 | INV-04 | Valid capacity reduction succeeds |
| IT-E24 | INV-04 | Capacity reduction below allocated seats fails |
| IT-E25 | INV-04 | Capacity equal to allocated seats produces zero availability |
| IT-E26 | INV-03 | Adding seats increases capacity and availability equally |
| IT-E27 | INV-03 | Invalid seat addition leaves inventory unchanged |
| IT-E28 | EVT-05 | Client cannot independently overwrite availability |
| IT-E29 | EVT-05 | Capacity increase through PUT is rejected |
| IT-E30 | EVT-05 | Failed update preserves original event data |

### 9.5 Event Archival

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-D01 | EVT-06 | Upcoming event without confirmed bookings is archived |
| IT-D02 | EVT-06 | Upcoming event with confirmed bookings cannot be archived |
| IT-D03 | EVT-06 | Started event can be archived |
| IT-D04 | EVT-06 | Archival preserves historical booking records |
| IT-D05 | EVT-06 | Archived event cannot accept new bookings |
| IT-D06 | EVT-06 | Archived event cannot receive additional seats |
| IT-D07 | EVT-06 | Repeated archival causes no additional mutation |

### 9.6 Booking

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-B01 | BOOK-02 | Valid booking creates confirmed reservation |
| IT-B02 | BOOK-02 | Successful booking deducts exact ticket quantity |
| IT-B03 | BOOK-02 | Unit and total price snapshots are correct |
| IT-B04 | BOOK-01 | Booking all remaining seats succeeds |
| IT-B05 | BOOK-01 | Booking sold-out event fails |
| IT-B06 | BOOK-01 | Insufficient inventory is rejected |
| IT-B07 | BOOK-01 | Invalid ticket quantities are rejected |
| IT-B08 | BOOK-01 | Unknown event is rejected |
| IT-B09 | BOOK-01 | Started event is rejected |
| IT-B10 | BOOK-01 | Booking at exact event start is rejected |
| IT-B11 | BOOK-03 | Same user can create independent bookings |
| IT-B12 | BOOK-02 | Booking ownership comes from authenticated identity |
| IT-B13 | BOOK-04 | Failed booking creates no record |
| IT-B14 | BOOK-04 | Persistence failure rolls back inventory changes |
| IT-B15 | MONEY-01 | Decimal arithmetic preserves exact monetary values |
| IT-B16 | MONEY-01 | Monetary overflow leaves inventory unchanged |
| IT-B17 | BOOK-02 | Client-supplied price and ownership fields are rejected |

Parameterize invalid ticket values:

    0
    -1
    1.5
    true
    "2"
    null
    missing field

Verify that invalid requests do not modify persistent state.

### 9.7 Booking History and Cancellation

| Test ID | Requirement | Expected behaviour |
|---|---|---|
| IT-C01 | CANCEL-01 | Personal history returns only owned bookings |
| IT-C02 | CANCEL-01 | Confirmed and cancelled bookings are included |
| IT-C03 | CANCEL-01 | Historical prices remain unchanged |
| IT-C04 | CANCEL-01 | Archived event bookings remain accessible |
| IT-C05 | CANCEL-03 | Eligible cancellation succeeds |
| IT-C06 | CANCEL-03 | Cancellation restores exact ticket quantity |
| IT-C07 | CANCEL-03 | Cancellation preserves total capacity |
| IT-C08 | CANCEL-04 | Repeated cancellation restores no additional seats |
| IT-C09 | CANCEL-02 | Another user cannot cancel the booking |
| IT-C10 | CANCEL-02 | ADMIN cannot bypass ownership |
| IT-C11 | CANCEL-02 | Started event booking cannot be cancelled |
| IT-C12 | CANCEL-02 | Exact event-start boundary is rejected |
| IT-C13 | CANCEL-04 | Unknown booking is rejected |
| IT-C14 | CANCEL-04 | Persistence failure rolls back cancellation |
| IT-C15 | BOOK-03 | Cancelling one booking does not modify another |

## 10. Database Integrity Tests [P0]

Verify database constraints independently of request validation.

| Test ID | Scenario |
|---|---|
| DB-01 | Duplicate email violates uniqueness |
| DB-02 | Duplicate event code violates uniqueness |
| DB-03 | Invalid foreign key is rejected |
| DB-04 | Negative capacity is rejected |
| DB-05 | Negative available seats are rejected |
| DB-06 | Availability above capacity is rejected |
| DB-07 | Non-positive booking quantity is rejected |
| DB-08 | Negative or non-finite monetary values are rejected |
| DB-09 | Incorrect booking total is rejected |
| DB-10 | Unsupported role, category, or status is rejected |
| DB-11 | Inconsistent cancellation timestamp is rejected |
| DB-12 | Referenced users and events cannot be physically deleted |
| DB-13 | Migrations successfully initialize an empty database |
| DB-14 | Persisted data survives new sessions and application restarts |
| DB-15 | Inventory verification query returns zero inconsistent events |
| DB-16 | Authentication lookup does not cause transaction autobegin conflicts |

Use explicit rollback after expected database constraint failures.

Verify persisted state using fresh sessions rather than relying exclusively on ORM identity-map values.

## 11. Concurrency Testing [P0]

Concurrency verification is mandatory for inventory-sensitive operations.

Use real PostgreSQL with independent sessions and connections.

### 11.1 Execution Method

1. Create and commit initial test records.
2. Start independent workers.
3. Synchronize competing operations using barriers or controlled events.
4. Execute operations through independent sessions or API requests.
5. Wait using bounded execution timeouts.
6. Collect outcomes and propagate worker exceptions.
7. Query final committed database state using a fresh session.
8. Verify the inventory invariant.
9. Clean up committed test data.

Do not share one SQLAlchemy session between workers.

Do not rely solely on asyncio concurrency when the underlying database operations are synchronous.

For deterministic lock-order tests, use controlled synchronization points rather than arbitrary delays.

### 11.2 Required Concurrency Scenarios

| Test ID | Competing operations | Required outcome |
|---|---|---|
| CT-01 | Two bookings exceeding combined inventory | At most one succeeds when only one request can fit |
| CT-02 | Multiple bookings fitting inventory | All valid requests succeed without lost updates |
| CT-03 | Multiple requests for the final seat | Exactly one confirmed reservation |
| CT-04 | Two cancellations of one booking | Inventory restored exactly once |
| CT-05 | Booking vs cancellation | Final inventory matches confirmed allocations |
| CT-06 | Booking vs seat addition | No lost capacity or inventory updates |
| CT-07 | Booking vs capacity reduction | Confirmed reservations remain valid |
| CT-08 | Booking vs archival | No successful booking against an archived event |
| CT-09 | Booking vs rescheduling | Scheduling restrictions remain consistent |
| CT-10 | Booking vs price update | Booking captures a valid serialized price |
| CT-11 | Duplicate event creation | At most one normalized event code persists |
| CT-12 | Duplicate registration | At most one normalized email persists |
| CT-13 | Booking waits until event starts | Booking is rejected after lock acquisition |
| CT-14 | Cancellation waits until event starts | Cancellation is rejected after lock acquisition |
| CT-15 | Mutation failure during contention | Transaction rolls back without partial effects |

### 11.3 Example Overselling Test

Initial state:

    Total capacity: 5
    Available seats: 5
    Confirmed bookings: 0

Concurrent requests:

    User A requests 4 tickets.
    User B requests 4 tickets.

Expected final state:

    Successful bookings: 1
    Rejected requests: 1
    Confirmed ticket quantity: 4
    Available seats: 1
    Total capacity: 5

Do not assume which user succeeds.

Verify actual database records and API outcomes.

### 11.4 Rollback Verification

Introduce controlled failures after meaningful persistence changes but before transaction completion.

Required cases:

- Booking inserted but inventory update fails.
- Inventory modified but booking persistence fails.
- Cancellation status modified but inventory restoration fails.
- Inventory restoration performed but cancellation persistence fails.

Verify that the entire transaction is rolled back.

Fault injection belongs in test dependencies or controlled test infrastructure, not production-only failure switches.

## 12. Enhancement Test Scenarios [P1]

Implement these tests alongside their corresponding optional features.

### Idempotency

| Test ID | Scenario |
|---|---|
| ID-01 | New key creates one booking |
| ID-02 | Matching replay returns existing booking |
| ID-03 | Same key with different quantity returns conflict |
| ID-04 | Same key with different event returns conflict |
| ID-05 | Different users may reuse the same key |
| ID-06 | Requests without keys remain independent |
| ID-07 | Failed request does not consume key |
| ID-08 | Concurrent identical requests deduct inventory once |
| ID-09 | Concurrent cross-event key conflict rolls back losing transaction |
| ID-10 | Successful replay works after event becomes sold out or started |
| ID-11 | Replay cannot reactivate cancelled booking |

### Public Discovery and Pagination

| Test ID | Scenario |
|---|---|
| EX-01 | Guest can access public discovery |
| EX-02 | Protected discovery still requires authentication |
| EX-03 | Public search follows normal visibility rules |
| EX-04 | Public details exclude unavailable events |
| EX-05 | Pagination returns correct page boundaries |
| EX-06 | Pagination metadata matches filtered results |
| EX-07 | Mandatory collection response remains an array |
| EX-08 | Invalid pagination parameters are rejected |

### Operational Enhancements

| Test ID | Scenario |
|---|---|
| OP-01 | Admin metrics match persisted aggregate data |
| OP-02 | Ordinary user cannot access admin metrics |
| OP-03 | Authentication rate limit activates correctly |
| OP-04 | Rate-limit expiration permits subsequent requests |
| OP-05 | Liveness works independently of database connectivity |
| OP-06 | Readiness reports unavailable database safely |
| OP-07 | Request identifiers are returned when enabled |
| OP-08 | Logs exclude passwords, tokens, and credentials |
| OP-09 | Demo seeding is repeatable without duplicate records |

## 13. Frontend Testing [P0]

Use Vitest and React Testing Library.

Test through user-visible interactions rather than internal component state.

Prefer accessible role, label, and text queries over implementation-specific selectors.

Use MSW for successful responses, business conflicts, and network failures.

### 13.1 Authentication and Navigation

| Test ID | Requirement | Scenario |
|---|---|---|
| FE-A01 | UI-01 | Login validates required fields |
| FE-A02 | UI-01 | Valid login establishes authentication state |
| FE-A03 | UI-01 | Invalid credentials display inline feedback |
| FE-A04 | UI-01 | Registration validates password confirmation |
| FE-A05 | UI-01 | Successful registration redirects to login |
| FE-A06 | UI-01 | Duplicate email displays field error |
| FE-A07 | UI-01 | Guest cannot access protected routes |
| FE-A08 | UI-07 | USER cannot access administrative routes |
| FE-A09 | UI-07 | ADMIN receives administrative navigation |
| FE-A10 | AUTH-11 | Logout clears identity and sensitive cache |
| FE-A11 | AUTH-12 | Expired token redirects to login |
| FE-A12 | AUTH-11 | Outstanding requests cannot restore logged-out data |

### 13.2 Event Discovery

| Test ID | Requirement | Scenario |
|---|---|---|
| FE-E01 | UI-02 | Event cards render API data |
| FE-E02 | UI-02 | Search submits expected parameters |
| FE-E03 | UI-02 | Category filters update results |
| FE-E04 | UI-02 | Advanced filters validate ranges |
| FE-E05 | UI-02 | Clearing filters resets discovery |
| FE-E06 | UI-08 | Loading state is displayed |
| FE-E07 | UI-08 | Empty collection displays appropriate message |
| FE-E08 | UI-08 | Retrieval failure provides retry action |
| FE-E09 | UI-03 | Sold-out event remains viewable |

### 13.3 Booking and Cancellation

| Test ID | Requirement | Scenario |
|---|---|---|
| FE-B01 | UI-03 | Quantity starts at one when available |
| FE-B02 | UI-03 | Quantity cannot exceed availability |
| FE-B03 | UI-03 | Quantity cannot fall below one |
| FE-B04 | UI-03 | Estimated price updates correctly |
| FE-B05 | UI-03 | Sold-out event disables reservation |
| FE-B06 | UI-03 | Started event disables reservation |
| FE-B07 | UI-03 | Pending booking prevents duplicate submission |
| FE-B08 | UI-04 | Successful response displays confirmed booking |
| FE-B09 | UI-08 | Inventory conflict refreshes availability |
| FE-B10 | UI-08 | Network failure does not display false success |
| FE-B11 | UI-05 | Booking history uses historical prices |
| FE-B12 | UI-05 | Bookings appear in correct lifecycle tabs |
| FE-B13 | UI-06 | Eligible booking exposes cancellation action |
| FE-B14 | UI-06 | Past and cancelled bookings cannot be cancelled |
| FE-B15 | UI-06 | Cancellation requires confirmation |
| FE-B16 | UI-06 | Successful cancellation refreshes affected data |
| FE-B17 | UI-08 | Failed cancellation preserves correct displayed state |

### 13.4 Administration

| Test ID | Requirement | Scenario |
|---|---|---|
| FE-M01 | UI-07 | Management page renders actual event records |
| FE-M02 | UI-07 | Valid create form submits expected payload |
| FE-M03 | UI-07 | Invalid event fields display validation |
| FE-M04 | UI-07 | Edit form loads current event data |
| FE-M05 | UI-07 | Update sends approved editable fields |
| FE-M06 | UI-07 | Capacity reduction conflict displays feedback |
| FE-M07 | UI-07 | Add-seats dialog validates positive quantity |
| FE-M08 | UI-07 | Successful addition refreshes inventory |
| FE-M09 | UI-07 | Delete operation requires confirmation |
| FE-M10 | UI-07 | Successful deletion removes event from listing |
| FE-M11 | UI-07 | Failed deletion preserves existing event |

### 13.5 Shared Utilities and Accessibility

Verify:

- Exact INR formatting and monetary calculations.
- Local date and timezone conversion.
- Event and booking lifecycle derivation.
- Error normalization.
- Accessible form labels.
- Keyboard-operated controls.
- Dialog focus behaviour.
- Accessible names for icon-only actions.
- Appropriate pending and disabled states.

Automated component tests do not replace browser-based responsive and accessibility verification.

## 14. End-to-End Testing [P1]

Use Playwright against the actual frontend, backend, and isolated PostgreSQL database.

Do not use MSW or fabricated API responses for end-to-end journeys.

### E2E-01 — Customer Reservation Journey

    Register
      -> Login
      -> Browse upcoming events
      -> Apply search filter
      -> Open event details
      -> Select ticket quantity
      -> Reserve tickets
      -> View confirmation
      -> Open My Bookings
      -> Cancel booking
      -> Verify cancelled status and restored inventory

### E2E-02 — Administrative Journey

    Login as ADMIN
      -> Open event management
      -> Create event
      -> Verify event listing
      -> Update event details
      -> Add seats
      -> Reduce capacity where permitted
      -> Archive eligible event
      -> Verify removal from discovery

### E2E-03 — Authorization Journey

    Login as USER
      -> Attempt administrative navigation
      -> Verify access denied
      -> Attempt unauthorized administrative API request
      -> Verify backend rejection
      -> Verify no persistent mutation

### E2E-04 — Inventory Conflict Journey

    Open same event in two independent browser contexts
      -> Submit competing reservations
      -> Verify valid booking outcome
      -> Verify rejected request receives meaningful feedback
      -> Verify final availability

### E2E-05 — Session Lifecycle

    Login
      -> Access protected page
      -> Trigger controlled session expiration
      -> Verify authentication reset
      -> Login again
      -> Logout
      -> Verify protected content is inaccessible

Use controlled fixtures, unique test identities, and reliable database cleanup.

Prefer stable accessible locators.

Do not use fixed browser sleeps.

Capture screenshots and traces on failure when configured.

Implementation (2026-12-12): `frontend/playwright.config.ts` starts the real
backend and Vite frontend against a disposable `passora_e2e` PostgreSQL database
prepared by `backend/tests/e2e/prepare_database.py`. `frontend/e2e/` implements
E2E-01 through E2E-05 plus axe accessibility scans of public, customer, dialog and
administrator pages. 24 checks (8 per browser) pass locally across Chromium,
Firefox and WebKit, and the GitHub Actions E2E matrix passed in run
`48982026324`. Manual NVDA screen-reader testing was not conducted and was
removed from the assessment scope by owner approval on 2026-12-13; automated
axe scans, keyboard navigation, focus management and browser behaviour are the
recorded accessibility evidence.

## 15. Manual Verification

Automated tests must be supplemented with targeted manual review.

### Responsive Verification

Proposed viewport widths:

    375px
    768px
    1024px
    1440px

Verify:

- Navigation usability.
- Form readability.
- Event card alignment.
- Ticket quantity controls.
- Administrative tables.
- Dialog positioning.
- Absence of unnecessary horizontal overflow.

### Accessibility Verification

Check:

- Keyboard-only navigation.
- Visible focus indicators.
- Logical focus order.
- Form labels and error associations.
- Dialog focus management.
- Text and interactive component contrast.
- Reduced-motion behaviour.
- Status information without reliance on color alone.

### API and Security Review

Use Swagger UI or an approved HTTP client to verify:

- Authentication and bearer tokens.
- Representative valid and invalid requests.
- Administrative access restrictions.
- Booking ownership.
- Safe error responses.
- Absence of sensitive response fields.

Manual verification results must describe actual observations.

Do not claim complete accessibility or security certification.

## 16. Coverage Targets

Coverage supports quality assessment but does not independently prove correctness.

| Area | Target |
|---|---|
| Backend application | Minimum 85% statement coverage before release |
| Critical business services | Aim for 95% or higher |
| Frontend application | Aim for 75% or higher |
| Mandatory API endpoints | Every endpoint verified |
| Inventory concurrency scenarios | All applicable P0 scenarios verified |
| Critical user journeys | Verified end-to-end when P1 is implemented |

Critical backend areas:

- Authentication and authorization.
- Booking creation.
- Cancellation.
- Inventory management.
- Event mutation restrictions.
- Transaction failure handling.

Enable branch coverage reporting where supported.

The approved numerical targets refer to statement coverage. Separate mandatory branch-coverage thresholds require confirmation.

Exclude generated files, dependency code, migration boilerplate, and test code from application coverage where justified.

Do not exclude difficult business logic to increase coverage.

Review uncovered lines and branches for meaningful missing scenarios.

## 17. Test Execution Commands

Commands below are intended interfaces. Finalize them after actual test configuration is created.

### Backend

From backend/:

    uv sync --locked

    uv run pytest

    uv run pytest tests/unit -q

    uv run pytest tests/integration -q

    uv run pytest tests/concurrency -q

Run a specific test:

    uv run pytest tests/integration/test_bookings_api.py \
        -k insufficient -v

Coverage and reports:

    uv run pytest \
        --cov=app \
        --cov-branch \
        --cov-report=term-missing \
        --cov-report=html:reports/coverage \
        --cov-report=xml:reports/coverage.xml \
        --junitxml=reports/junit.xml

Quality checks:

    uv run ruff check .
    uv run ruff format --check .
    uv run mypy app

The test database must be available and migrated before integration and concurrency tests execute.

### Frontend

From frontend/:

    npm ci

    npm run test

    npm run test:coverage

    npm run lint

    npm run typecheck

    npm run build

Proposed watch command:

    npm run test:watch

Configure npm scripts to provide consistent local and CI execution.

### End-to-End

From frontend/:

    npx playwright install chromium

    npm run test:e2e

Optional report inspection:

    npx playwright show-report

Playwright configuration must start or connect to the isolated test application environment.

Do not target production.

## 18. Quality Gates

### During a TDD Cycle

RED:

- Intended behaviour test fails for the correct reason.

GREEN:

- Previously failing test passes.
- Relevant regression tests pass.

REFACTOR:

- Behaviour remains unchanged.
- Relevant tests continue passing.

### Before Task Completion

- All task acceptance scenarios pass.
- Relevant linting and type checks pass.
- Database side effects are verified.
- Test code and fixtures are committed.
- No known regression is introduced.
- Actual verification results are reported.

### Before Merge

- Complete applicable backend test suite passes.
- Frontend tests and production build pass when affected.
- Concurrency tests pass when inventory-sensitive functionality is affected.
- All endpoint protection gates in PLAN.md Section 1 are satisfied; passing
  happy-path milestones alone do not authorize main-branch integration.
- No unresolved critical security or data-integrity defect exists.
- Human review is complete.

### Before Release

- All P0 requirements have verified test coverage.
- Backend coverage meets the approved release threshold.
- Frontend coverage target is measured and reported.
- Manual critical customer and administrative journeys pass [P0].
- Automated E2E journeys pass when selected for delivery [P1]; otherwise record deferral.
- Database migrations succeed from an empty database.
- Fresh-clone setup is verified.
- Known limitations and deferred scenarios are documented.

CI enforcement and workflow configuration belong in ENGINEERING.md.

## 19. Git and Test Artifacts

Commit:

- All permanent test source files.
- Test fixtures and factories.
- MSW handlers and synthetic test data.
- Pytest configuration.
- Vitest configuration.
- Playwright configuration.
- Test environment examples.
- CI workflows.
- Human-readable final verification summaries.

Do not commit:

- Temporary databases or database dumps.
- Real credentials or access tokens.
- Python and Node dependency directories.
- Pytest caches.
- Generated coverage directories.
- Playwright traces and temporary screenshots.
- Raw transient test logs.
- Secret-bearing environment files.

Generated reports may be retained as CI artifacts or local verification outputs.

Commit selected final application screenshots and concise test summaries when needed for project documentation.

Preserve meaningful RED and GREEN commits in Git history.

All AI-assisted testing commits require accurate co-author attribution.

## 20. Verification Reporting

Maintain a concise verification summary for each completed task.

Template:

    Task ID:
    Requirement IDs:
    Test scenario IDs:

    RED verification:
    - Test:
    - Expected failure:
    - Actual failure:
    - Commit:

    GREEN verification:
    - Tests executed:
    - Passed:
    - Failed:
    - Skipped:
    - Commit:

    REFACTOR verification:
    - Changes:
    - Regression results:
    - Commit or not applicable:

    Quality checks:
    Coverage:
    Database verification:
    Known limitations:
    Human review status:

Record actual observed results only.

### Final Verification Report

README.md must contain or reference a final summary:

| Metric | Actual result |
|---|---|
| Backend tests | Pending execution |
| Backend statement coverage | Pending execution |
| Backend branch coverage | Pending execution |
| Critical service coverage | Pending execution |
| Integration tests | Pending execution |
| Concurrency tests | Pending execution |
| Frontend tests | Pending execution |
| Frontend coverage | Pending execution |
| E2E journeys | Pending execution |
| Linting and type checks | Pending execution |
| Production build | Pending execution |
| Migration verification | Pending execution |
| Inventory consistency | Pending execution |
| Fresh-clone verification | Pending execution |

Replace pending values only after actual execution.

Report failed, skipped, and deferred tests explicitly.

Do not present planned scenarios as executed tests.

## 21. Proposed Defaults Requiring Confirmation

| Item | Proposed default |
|---|---|
| Initial test parallelism | Serial execution |
| Pytest markers | unit, integration, concurrency |
| Concurrency synchronization | Thread barriers and controlled events |
| Concurrency timeout | 15 seconds per scenario initially |
| Test database lock timeout | 5 seconds, configurable |
| Frontend test environment | jsdom |
| Frontend coverage provider | Vitest V8 |
| E2E browser | Chromium initially |
| E2E failure artifacts | Screenshots and traces |
| E2E retry policy | No automatic retries initially |
| Generated report location | reports/ |
| Test execution scripts | Commands in Section 17 |

Confirm these defaults before configuring the relevant tools.

Adjust timeout values based on measured execution characteristics rather than masking flaky tests.

## 22. Testing Definition of Done

Testing is complete when:

- Genuine TDD history is preserved.
- All implemented requirements map to meaningful verification scenarios.
- Mandatory API behaviours and security restrictions are tested.
- Real PostgreSQL integration and concurrency tests pass.
- Booking and cancellation rollback behaviour is verified.
- Inventory consistency is maintained.
- Frontend workflows and failure states are tested.
- Applicable end-to-end journeys pass.
- Coverage targets are measured and reported.
- Permanent test code and configuration are committed.
- Test execution is reproducible from a fresh clone.
- Actual results and known limitations are documented.

The objective is reliable software supported by meaningful evidence, not merely a high test count or coverage percentage.
