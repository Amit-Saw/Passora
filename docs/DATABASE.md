# Passora — Database and Persistence Specification

## 1. Database Overview

Use PostgreSQL 17 as the primary persistent database, synchronous SQLAlchemy 2.x for ORM operations, and Alembic for schema migrations.

PostgreSQL is selected for relational integrity, transactional guarantees, database constraints, exact monetary storage, and row-level locking.

The database contains three primary tables:

- users
- events
- bookings

Business rules are defined in REQUIREMENTS.md. This document specifies their persistence-level enforcement.

## 2. Database Conventions

| Aspect | Convention |
|---|---|
| Table names | Plural, snake_case |
| Column names | snake_case |
| Primary keys | UUIDv4 |
| Foreign keys | Referenced entity followed by _id |
| Monetary values | NUMERIC(12,2), mapped to Python Decimal |
| Timestamps | TIMESTAMP WITH TIME ZONE |
| Seat quantities | INTEGER |
| Transaction isolation | READ COMMITTED |
| Schema management | Alembic migrations |
| Event deletion | Soft deletion |
| Booking deletion | Not supported |
| Database access | SQLAlchemy 2.x synchronous sessions |

Generate UUIDs using Python's uuid.uuid4. Use timezone-aware UTC timestamps throughout the application.

Use descriptive constraint and index names:

    pk_<table>
    fk_<table>_<column>
    uq_<table>_<column>
    ck_<table>_<condition>
    ix_<table>_<columns>

## 3. Entity Relationships

    users
      |
      | 1
      |
      | N
    bookings
      |
      | N
      |
      | 1
    events

Relationships:

- One user may have multiple bookings.
- One event may have multiple bookings.
- Each booking belongs to exactly one user and one event.
- A user may book the same event multiple times.
- The bookings table represents the reservation relationship between users and events.

Do not add a unique constraint on user_id and event_id because independent reservations are supported.

## 4. Database Schema

String lengths and maximum capacity shown below are proposed defaults from REQUIREMENTS.md. Confirm them before generating the corresponding migrations.

### 4.1 Users Table

Table: users

| Column | PostgreSQL type | Nullable | Default / Constraint |
|---|---|---|---|
| id | UUID | No | Primary key; UUIDv4 |
| name | VARCHAR(100) | No | Non-empty |
| email | VARCHAR(254) | No | Unique; normalized |
| password_hash | TEXT | No | Argon2id encoded hash |
| role | VARCHAR(10) | No | USER |
| created_at | TIMESTAMPTZ | No | Current UTC timestamp |

Constraints:

    PRIMARY KEY (id)
    UNIQUE (email)
    CHECK (role IN ('USER', 'ADMIN'))
    CHECK (length(trim(name)) > 0)
    CHECK (email = lower(trim(email)))
    CHECK (length(email) > 0)
    CHECK (length(password_hash) > 0)

Indexes:

| Index | Purpose |
|---|---|
| Primary key index on id | User lookup and foreign key references |
| Unique index on email | Authentication and duplicate registration protection |

Do not create an additional email index because the unique constraint already provides one.

Email format validation and password policy enforcement belong to application validation.

Password hashes must never be included in public response schemas.

### 4.2 Events Table

Table: events

| Column | PostgreSQL type | Nullable | Default / Constraint |
|---|---|---|---|
| id | UUID | No | Primary key; UUIDv4 |
| event_code | VARCHAR(32) | No | Unique; normalized uppercase |
| name | VARCHAR(150) | No | Non-empty |
| venue | VARCHAR(200) | No | Non-empty |
| category | VARCHAR(20) | No | Supported category |
| starts_at | TIMESTAMPTZ | No | Event start instant |
| ticket_price | NUMERIC(12,2) | No | Non-negative |
| total_capacity | INTEGER | No | Non-negative |
| available_seats | INTEGER | No | Between zero and capacity |
| description | TEXT | Yes | NULL; optional presentation text |
| image_url | VARCHAR(500) | Yes | NULL; trusted external image URL |
| image_object_key | VARCHAR(512) | Yes | NULL; private bucket key for an uploaded image |
| banner_url | VARCHAR(500) | Yes | NULL; trusted external banner URL |
| image_alt | VARCHAR(300) | Yes | NULL; descriptive alternative text |
| image_source | VARCHAR(100) | Yes | NULL; image provenance label |
| image_source_url | VARCHAR(500) | Yes | NULL; trusted source-page URL |
| image_credit | VARCHAR(200) | Yes | NULL; image attribution |
| is_demo | BOOLEAN | No | `false` |
| created_at | TIMESTAMPTZ | No | Current UTC timestamp |
| deleted_at | TIMESTAMPTZ | Yes | NULL |

Constraints:

    PRIMARY KEY (id)
    UNIQUE (event_code)

    CHECK (length(trim(event_code)) > 0)
    CHECK (event_code = upper(trim(event_code)))
    CHECK (length(trim(name)) > 0)
    CHECK (length(trim(venue)) > 0)

    CHECK (
        category IN (
            'CONCERT',
            'CONFERENCE',
            'SPORTS',
            'THEATRE'
        )
    )

    CHECK (
        ticket_price >= 0
        AND ticket_price <= 9999999999.99
    )

    CHECK (total_capacity >= 0)
    CHECK (available_seats >= 0)
    CHECK (available_seats <= total_capacity)

Add the maximum capacity constraint only after confirming the proposed limit.

Event code uniqueness applies across all persisted events, including archived events, subject to confirmation of the permanent reservation policy.

Do not persist derived lifecycle states such as AVAILABLE, SOLD_OUT, or STARTED.

`image_object_key` identifies an object in the private `uploads` bucket. It is
internal persistence state and must never appear in public event responses.
Clients receive short-lived signed URLs instead. Replacing an uploaded image
updates the key and removes the previous object after the database commit.

Do not add a constraint requiring starts_at to remain in the future. Events naturally become historical as time progresses. Future-time validation belongs in application services.

### 4.3 Bookings Table

Table: bookings

| Column | PostgreSQL type | Nullable | Default / Constraint |
|---|---|---|---|
| id | UUID | No | Primary key; UUIDv4 |
| user_id | UUID | No | Foreign key to users.id |
| event_id | UUID | No | Foreign key to events.id |
| ticket_count | INTEGER | No | Positive integer |
| unit_price | NUMERIC(12,2) | No | Historical unit price |
| total_price | NUMERIC(12,2) | No | Historical booking total |
| status | VARCHAR(10) | No | CONFIRMED |
| booked_at | TIMESTAMPTZ | No | Booking timestamp |
| cancelled_at | TIMESTAMPTZ | Yes | NULL |

Constraints:

    PRIMARY KEY (id)

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE RESTRICT

    FOREIGN KEY (event_id)
        REFERENCES events(id)
        ON DELETE RESTRICT

    CHECK (ticket_count > 0)

    CHECK (
        unit_price >= 0
        AND unit_price <= 9999999999.99
    )

    CHECK (
        total_price >= 0
        AND total_price <= 9999999999.99
    )

    CHECK (total_price = unit_price * ticket_count)

    CHECK (status IN ('CONFIRMED', 'CANCELLED'))

    CHECK (
        (status = 'CONFIRMED' AND cancelled_at IS NULL)
        OR
        (status = 'CANCELLED' AND cancelled_at IS NOT NULL)
    )

    CHECK (
        cancelled_at IS NULL
        OR cancelled_at >= booked_at
    )

Booking ownership, event association, ticket quantity, original pricing, and booking timestamp are immutable through normal application operations.

Only status and cancelled_at may change during cancellation.

Database constraints enforce valid stored values. Lifecycle transition restrictions and field immutability are enforced by application services.

Do not configure cascading deletion of bookings.

### 4.4 Idempotency Extension [P1]

Add the following column through a separate migration:

| Column | Type | Nullable |
|---|---|---|
| idempotency_key | UUID | Yes |

Add:

    UNIQUE (user_id, idempotency_key)

PostgreSQL's default unique-constraint semantics allow multiple NULL values. Therefore, bookings without an idempotency key remain independent.

Do not use NULLS NOT DISTINCT for this constraint.

The booking itself serves as the persisted idempotency record. A separate idempotency table is unnecessary for the current requirements.

## 5. Indexing Strategy

Primary keys and unique constraints automatically create supporting indexes.

Additional proposed indexes:

| Table | Columns | Condition | Purpose |
|---|---|---|---|
| events | starts_at, id | deleted_at IS NULL | Upcoming discovery and deterministic ordering |
| events | category, starts_at, id | deleted_at IS NULL | Category-filtered discovery |
| events | ticket_price | deleted_at IS NULL | Price-range filtering |
| bookings | user_id, booked_at DESC, id DESC | None | Personal booking history |
| bookings | event_id | None | Event relationships and foreign key operations |
| bookings | event_id | status = 'CONFIRMED' | Confirmed-booking existence and inventory queries |

Example partial index:

    CREATE INDEX ix_events_active_starts_at
    ON events (starts_at, id)
    WHERE deleted_at IS NULL;

Do not include NOW() in a partial index predicate because index predicates require immutable expressions.

Case-insensitive partial text searches may use escaped ILIKE expressions initially.

Ordinary B-tree indexes do not efficiently support arbitrary leading-wildcard substring searches.

Consider PostgreSQL pg_trgm and GIN indexes only if measured search performance justifies the extension and its deployment compatibility is verified.

Avoid indexing every column. Validate index usefulness through EXPLAIN or EXPLAIN ANALYZE using representative data.

## 6. Database Integrity Boundaries

### Database-Enforced Integrity

- Primary key uniqueness.
- Normalized email and event code uniqueness.
- Valid foreign key relationships.
- Required fields.
- Supported role, category, and booking status values.
- Non-negative monetary values.
- Positive booking quantities.
- Valid capacity and availability boundaries.
- Consistent booking price calculations.
- Consistent cancellation status and timestamp.

### Application-Enforced Integrity

- Event creation and rescheduling eligibility.
- Authentication and authorization.
- Booking ownership.
- Booking and cancellation time restrictions.
- Valid lifecycle transitions.
- Historical booking immutability.
- Event archival restrictions.
- Strict request-level integer and decimal validation.
- Cross-table inventory consistency.

The following invariant spans multiple records:

    available_seats =
        total_capacity - SUM(confirmed booking quantities)

A normal PostgreSQL CHECK constraint cannot reliably enforce this cross-table aggregate.

Enforce it through coordinated service transactions and event-level locking.

Do not introduce database triggers or stored procedures unless explicitly justified and approved.

## 7. SQLAlchemy Model Strategy

Use SQLAlchemy 2.x declarative models with typed mappings.

Recommended conventions:

- DeclarativeBase for shared ORM metadata.
- Mapped[T] and mapped_column() for typed columns.
- UUID(as_uuid=True) for UUID values.
- Numeric(12, 2, asdecimal=True) for monetary fields.
- DateTime(timezone=True) for timestamps.
- Explicit ForeignKey definitions and named constraints.
- Explicit relationships where required.

Use Python string-based enums for roles, categories, and booking statuses.

The proposed persistence representation is VARCHAR with CHECK constraints rather than PostgreSQL native ENUM types. This simplifies incremental changes and migrations.

ORM models represent persistence structures. Pydantic schemas define public API contracts.

Avoid automatic relationship loading that produces N+1 queries.

Use explicit joins or appropriate eager loading when retrieving booking history with associated event information.

Do not rely on implicit ORM lazy loading during response serialization.

## 8. Database Configuration

Create one SQLAlchemy engine per application process and a shared session factory.

Approved session configuration:

    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

Use explicit flush operations when generated values or constraint verification are required before transaction completion.

Enable connection health checking through pool_pre_ping where appropriate.

Database URLs and connection credentials must come from environment configuration.

Maintain isolated databases for:

| Environment | Database |
|---|---|
| Development | Local PostgreSQL development database |
| Testing | Dedicated PostgreSQL test database |
| Production | Managed PostgreSQL database |

Never run destructive test operations against development or production databases.

Pool sizes, connection timeouts, and production connection options must be configured after environment verification.

## 9. Session and Transaction Ownership

### 9.1 Request-Scoped Sessions

Create one business database session per request.

The session dependency is responsible only for session creation, cleanup, and defensive rollback when necessary.

Conceptual implementation:

    def get_db():
        with SessionLocal() as session:
            try:
                yield session
            except Exception:
                session.rollback()
                raise

The dependency must not automatically commit successful requests.

Repositories receive the same business session through dependency injection.

Services own transaction boundaries.

### 9.2 Resolving SQLAlchemy Autobegin

SQLAlchemy automatically begins a transaction when a session performs its first database operation.

For example:

    session.execute(user_lookup_query)
    with session.begin():
        ...

The second operation can fail because the session already has an active transaction.

This commonly occurs when an authentication dependency queries the current user before a mutation service begins its transaction.

### Approved Authentication Session Boundary

Separate authentication reads from business transaction sessions.

Use a short-lived authentication session to resolve the current account and role. Return an immutable authenticated principal containing the required identity fields.

Close the authentication session before executing the business operation.

Use a separate request-scoped business session for service and repository operations.

    Protected request
        |
        v
    Validate JWT
        |
    Open authentication session
        |
    Resolve user identity and role
        |
    Return immutable principal
        |
    Close authentication session
        |
    Resolve business service
        |
    Begin business transaction
        |
    Execute business operation
        |
    Commit or roll back

The authentication dependency must not return a live ORM User object that depends on the closed session.

The principal may contain:

    user_id: UUID
    role: Role
    email: str

Only include fields required by downstream operations.

This design preserves one business session per request while allowing a separate, short-lived authentication lookup.

It also prevents authentication queries from implicitly starting the mutation service's transaction.

### 9.3 Mutation Transaction Pattern

Conceptual implementation:

    def create_booking(self, principal, event_id, tickets):
        with self.session.begin():
            event = self.events.get_for_update(event_id)

            # Validate current state and apply changes.

            self.session.flush()

            result = build_booking_response(...)

        return result

The transaction context commits on successful exit and rolls back when an exception escapes.

Return the result only after successful transaction completion.

Do not perform database queries using the business session before entering a service-owned mutation transaction.

If a service receives an unexpectedly active transaction, treat it as a transaction ownership defect rather than silently committing or rolling it back.

Do not use begin_nested() as a general workaround for autobegin. A savepoint does not replace the required outer transaction boundary.

### 9.4 Read Operations

Read-only services may execute queries without an explicit mutation transaction.

SQLAlchemy may automatically begin a read transaction. Session cleanup must release that transaction and its connection.

Read operations must not introduce pending mutations.

### 9.5 Transaction Rules

- Every mutation has one clearly defined transaction owner.
- Repositories never independently commit.
- Cross-repository operations share the same business session.
- Do not share SQLAlchemy sessions across concurrent threads or requests.
- Do not hold database locks during slow external network operations.
- Build required response data before closing the session.
- Never return success before the transaction commits.

## 10. Concurrency and Locking

### 10.1 Isolation Level

Use PostgreSQL READ COMMITTED isolation with explicit row-level locking.

This provides a practical balance between correctness, transaction complexity, and concurrency for event inventory management.

READ COMMITTED alone does not prevent overselling. Correctness depends on coordinated locking and validation.

### 10.2 Event-Level Locking

All mutations affecting event inventory, scheduling, pricing, or archival must acquire an exclusive row lock on the corresponding event.

SQL:

    SELECT *
    FROM events
    WHERE id = :event_id
    FOR UPDATE;

SQLAlchemy:

    statement = (
        select(Event)
        .where(Event.id == event_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    event = session.execute(statement).scalar_one_or_none()

populate_existing prevents previously loaded ORM attributes from remaining stale after the lock is acquired.

Acquire the event by identity, then evaluate its deletion state, time eligibility, and current inventory.

Do not use stale event values obtained before locking.

### 10.3 Lock Ordering

Use the following global ordering:

    Event row -> Booking row

| Operation | Required locks |
|---|---|
| Create booking | Event |
| Cancel booking | Event, then booking |
| Add seats | Event |
| Reduce capacity | Event |
| Update event | Event |
| Archive event | Event |
| Read event details | None |
| Read booking history | None |

All services must follow this ordering.

Consistent lock ordering reduces deadlock risk but does not eliminate every possible database deadlock.

## 11. Booking Transaction

Execute booking creation within one transaction.

    BEGIN

    1. Acquire event row lock.
    2. Read current backend time.
    3. Validate event existence and eligibility.
    4. Validate requested quantity against current availability.
    5. Capture the current ticket price.
    6. Calculate total price using Decimal.
    7. Validate monetary storage limits.
    8. Create CONFIRMED booking.
    9. Deduct requested seats.
    10. Flush changes and verify constraints.

    COMMIT

If any step fails:

    ROLLBACK

Example:

    Initial availability: 5

    Transaction A requests 4 tickets.
    Transaction B requests 4 tickets.

    A acquires the event lock.
    B waits.

    A creates its booking and commits.
    Remaining availability: 1.

    B acquires the lock.
    B reads current availability: 1.
    B rejects the request and rolls back.

    Final availability: 1
    Confirmed tickets: 4

The same correctness requirement applies if transaction B acquires the lock first.

## 12. Cancellation Transaction

Execute cancellation within one transaction.

    BEGIN

    1. Locate booking by identifier without locking it.
    2. Verify ownership before acquiring unnecessary locks.
    3. Identify the associated event.
    4. Acquire event row lock.
    5. Acquire booking row lock.
    6. Refresh previously loaded booking state.
    7. Revalidate ownership, status, and event eligibility.
    8. Set booking status to CANCELLED.
    9. Record cancellation timestamp.
    10. Restore original ticket quantity.
    11. Flush changes and verify constraints.

    COMMIT

The initial booking lookup is not authoritative for mutable booking state.

Always revalidate after acquiring the required locks.

Concurrent cancellation requests must not restore inventory twice.

If cancellation fails after modifying either record, roll back both changes.

## 13. Administrative Transactions

### Add Seats

    BEGIN
    Lock event.
    Validate event and requested addition.
    Validate resulting capacity and availability.
    Increase capacity and available seats equally.
    COMMIT

### Reduce Capacity

    BEGIN
    Lock event.
    Calculate allocated seats.
    Validate proposed capacity.
    Recalculate available seats.
    COMMIT

Allocated seats may be derived from:

    allocated_seats = total_capacity - available_seats

This calculation is valid because all inventory mutations preserve the cross-table invariant.

Use confirmed-booking aggregate queries for verification where necessary.

### Update Event

    BEGIN
    Lock event.
    Validate proposed field changes.
    Check confirmed bookings when rescheduling.
    Validate capacity reduction when applicable.
    Apply changes.
    COMMIT

### Archive Event

    BEGIN
    Lock event.
    Evaluate current time and confirmed-booking existence.
    Validate archival eligibility.
    Set deleted_at.
    COMMIT

All booking mutations acquire the same event lock. Therefore, confirmed-booking checks performed after acquiring that lock are protected against competing booking operations.

## 14. Idempotency Transactions [P1]

Use the unique constraint on user_id and idempotency_key as the final concurrency safeguard.

### Normal Request Flow

    1. Authenticate and validate request identity.
    2. Begin transaction.
    3. Look up an existing user-scoped key.
    4. If found, compare event and quantity.
    5. Return existing booking or reject conflict.
    6. Otherwise, acquire event lock.
    7. Recheck the key after acquiring the lock.
    8. Validate booking eligibility.
    9. Create booking with the key.
    10. Deduct inventory.
    11. Commit.

Existing successful keys must be resolved before applying new-booking eligibility rules.

A replay must not fail solely because the event has subsequently sold out or started.

### Concurrent Cross-Event Conflict

Requests using the same key may target different events and therefore acquire different event locks.

The unique constraint protects against both transactions committing the same user-scoped key.

If a unique constraint violation occurs:

    1. Roll back the entire failed transaction.
    2. Confirm the violated constraint is the idempotency constraint.
    3. Start a fresh read transaction.
    4. Retrieve the committed booking for that key.
    5. Compare event and quantity.
    6. Return the existing booking or reject conflict.

Never query using a failed SQLAlchemy transaction before rollback.

Do not classify unrelated integrity violations as idempotency conflicts.

Failed transactions must not consume keys or leave deducted inventory.

## 15. Persistence Error Handling

Translate expected database conflicts into domain-level failures.

| Database condition | Handling |
|---|---|
| Duplicate normalized email | Duplicate account error |
| Duplicate normalized event code | Duplicate event code error |
| Duplicate idempotency key | Resolve committed request identity |
| Foreign key violation | Appropriate resource or integrity failure |
| Check constraint violation | Domain validation failure when expected; otherwise investigate |
| Numeric overflow | Reject unsupported monetary or inventory value |
| Deadlock | Roll back and report retryable transaction failure |
| Lock timeout | Roll back and report temporary contention |
| Connection failure | Generic service or infrastructure error |

Identify expected uniqueness violations using SQLSTATE and named constraints rather than fragile string matching.

Useful PostgreSQL SQLSTATE values:

| Code | Meaning |
|---|---|
| 23505 | Unique violation |
| 23503 | Foreign key violation |
| 23514 | Check violation |
| 22003 | Numeric value out of range |
| 40P01 | Deadlock detected |
| 40001 | Serialization failure |
| 55P03 | Lock not available |

Handle IntegrityError outside the failed transaction context or after explicit rollback.

Do not expose raw database exceptions to clients.

Do not automatically retry arbitrary mutations after ambiguous connection or commit failures. A transaction may have committed even if the response was lost.

Idempotency provides a safe recovery mechanism for supported booking retries.

## 16. Query Design

| Operation | Query approach |
|---|---|
| Login | Lookup normalized email |
| Current user | Lookup UUID |
| Upcoming events | Active events with future starts_at |
| Event search | Parameterized filters combined with AND |
| Event detail | Lookup event UUID and enforce visibility |
| Admin listings | Explicit management visibility rules |
| Booking history | Filter by user_id and load required event metadata |
| Confirmed-booking check | EXISTS query |
| Inventory verification | SUM(ticket_count) for confirmed bookings |
| Idempotency lookup | user_id and idempotency_key |

Use SQLAlchemy parameter binding for all user-provided values.

Escape wildcard characters in literal substring searches.

Use deterministic ordering and bounded pagination when enabled.

Do not fetch entire tables into Python for filtering, sorting, counting, or aggregation.

Avoid N+1 queries when serializing event and booking collections.

## 17. Migration Strategy

Alembic is the authoritative schema management mechanism.

Do not use Base.metadata.create_all() as the production or integration-test schema deployment mechanism.

Create migrations incrementally alongside corresponding implementation tasks.

| Migration phase | Changes |
|---|---|
| 001 | Users table and identity constraints |
| 002 | Events table, event constraints, discovery indexes |
| 003 | Bookings table, foreign keys, booking constraints, indexes |
| 004 [P1] | Booking idempotency key and unique constraint |
| Subsequent | Approved schema improvements only |

Migration identifiers above describe logical order, not literal Alembic revision hashes.

Migration workflow:

    uv run alembic revision --autogenerate -m "<description>"
    uv run alembic upgrade head
    uv run alembic current

Review every autogenerated migration manually.

Verify:

- Correct column types and nullability.
- Named constraints and foreign keys.
- Index definitions.
- Upgrade and applicable downgrade behaviour.
- Compatibility with existing records.
- Absence of unintended table or column removal.

Do not modify migration history that has already been shared or deployed. Create corrective migrations instead.

Production migrations must run through a controlled release procedure.

## 18. Database Seeding [P1]

Provide an idempotent development/demo seed command.

Requirements:

- Create representative events across supported categories.
- Use deterministic event codes.
- Include different prices, capacities, and availability states.
- Avoid duplicate records when executed repeatedly.
- Preserve existing user-generated data.
- Use relative future dates for newly seeded upcoming events.
- Never overwrite confirmed bookings or invalidate inventory.

Administrator provisioning remains a separate secure command.

Do not commit administrator passwords or production credentials.

Do not automatically execute demo seeding during production startup.

## 19. Database Testing Boundaries

Use a dedicated real PostgreSQL database for integration and concurrency verification.

SQLite must not substitute for PostgreSQL-specific locking, constraints, transaction behaviour, or migration tests.

### Ordinary Integration Tests

- Apply Alembic migrations to the test database.
- Use committed fixtures and explicit cleanup as specified in TESTING.md Section 7.2.
- Allow services to commit real transactions so separate sessions observe persisted state.
- Ensure authentication sessions can see required committed fixture data.
- Verify persistence using fresh queries rather than only cached ORM objects.

### Concurrency Tests

- Use independent sessions and database connections.
- Commit initial fixture data before starting competing transactions.
- Use separate threads or equivalent independent execution contexts.
- Synchronize competing operations using barriers.
- Apply bounded execution and lock timeouts.
- Verify final committed database state using a fresh session.
- Clean up committed test records safely.

Do not run concurrency tests inside a shared rollback-only transaction.

### Required Database Verification

- Unique normalized email and event codes.
- Foreign key integrity.
- Valid capacity and monetary constraints.
- Successful booking persistence.
- Atomic rollback after booking failure.
- Atomic rollback after cancellation failure.
- Concurrent booking without overselling.
- Concurrent cancellation without duplicate restoration.
- Administrative inventory races.
- Concurrent idempotency conflicts.
- Migration execution against an empty database.

Detailed test scenarios and fixtures belong in TESTING.md.

## 20. Inventory Verification Query

Use the following diagnostic query to detect inconsistent event inventory:

    SELECT
        e.id,
        e.event_code,
        e.total_capacity,
        e.available_seats,
        COALESCE(
            SUM(b.ticket_count)
                FILTER (WHERE b.status = 'CONFIRMED'),
            0
        ) AS allocated_seats
    FROM events e
    LEFT JOIN bookings b
        ON b.event_id = e.id
    GROUP BY
        e.id,
        e.event_code,
        e.total_capacity,
        e.available_seats
    HAVING
        e.available_seats <>
        e.total_capacity -
        COALESCE(
            SUM(b.ticket_count)
                FILTER (WHERE b.status = 'CONFIRMED'),
            0
        );

Expected result: zero rows.

Use this query for integration verification, concurrency tests, and final database consistency checks.

Do not automatically repair detected inconsistencies without investigating their cause and obtaining approval.

## 21. Proposed Defaults and Approval Requirements

The following implementation choices require confirmation:

| Item | Proposed default |
|---|---|
| String lengths | As specified in REQUIREMENTS.md |
| Maximum capacity | 1,000,000 tickets (approved 2026-12-11) |
| Enum persistence | VARCHAR with CHECK constraints |
| Connection health checks | pool_pre_ping=True |
| Foreign key deletion policy | ON DELETE RESTRICT |
| Additional indexes | Section 5; verify against query patterns |
| Transaction retry policy | No automatic mutation retries initially |
| Connection pool configuration | Determine after environment verification |
| Database lock timeout | Environment-configurable; determine during testing |

No production database, migration, or concurrency behaviour should be considered verified until executed against the actual PostgreSQL environment.

## 22. Database Acceptance Criteria

The persistence layer is complete when:

- All required tables and constraints are created through Alembic.
- Data persists across application restarts.
- Repository operations use correctly scoped sessions.
- Mutation services own explicit transaction boundaries.
- Authentication does not cause autobegin transaction conflicts.
- Booking and cancellation operations remain atomic.
- Concurrent requests preserve inventory consistency.
- Historical booking records and prices remain intact.
- Integration and concurrency tests pass against PostgreSQL.
- The inventory verification query returns zero inconsistent events.
- Database configuration and migration procedures are reproducible.
