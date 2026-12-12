# Passora — System Architecture

## 1. Architectural Overview

Passora follows a feature-based modular monolith architecture with a separate React frontend, FastAPI backend, and PostgreSQL database.

The backend is a single deployable application organized into independent business modules. This provides clear separation of responsibilities without introducing distributed system complexity.

Architectural objectives:

- Maintain clear boundaries between presentation, business logic, and persistence.
- Support independent testing of business functionality.
- Ensure transactional consistency across booking and inventory operations.
- Minimize coupling between modules.
- Enable incremental development and future extension.
- Maintain simple, reproducible deployment.

## 2. Technology Stack

### Backend

| Technology | Responsibility |
|---|---|
| Python 3.12 | Backend programming language |
| FastAPI | REST API framework |
| Pydantic v2 | Request validation and response serialization |
| Pydantic Settings | Environment-based configuration |
| SQLAlchemy 2.x | Synchronous ORM and database access |
| Alembic | Database migrations |
| PostgreSQL 17 | Persistent relational database |
| Psycopg 3 with psycopg[binary] | PostgreSQL database driver |
| Argon2id | Password hashing |
| JWT HS256 | Access token authentication |
| Uvicorn | ASGI application server |
| uv | Dependency and environment management |

Approved backend composition: synchronous FastAPI route functions for blocking ORM
operations and a lightweight create_app() application factory.

### Frontend

| Technology | Responsibility |
|---|---|
| Node.js 24 LTS / npm 11 | Frontend development and Vercel build baseline (demo preparation) |
| React | Component-based user interface |
| TypeScript | Static typing |
| Vite 6.4.6 | Development server and build tooling |
| HTML5 and CSS3 | Semantic structure and styling foundations |
| Tailwind CSS | Responsive styling |
| shadcn/ui | Selected accessible UI components |
| Lucide React | Interface icons |
| TanStack Query | Server-state management |
| React Context | Authentication state |
| React Hook Form | Form management |
| Zod | Client-side form validation |
| npm | Dependency management |

### Testing and Quality

| Technology | Responsibility |
|---|---|
| Pytest | Backend testing |
| HTTPX | API integration testing |
| pytest-cov | Backend coverage |
| Vitest 3.2.7 | Frontend testing |
| React Testing Library | Component behaviour testing |
| MSW | Mock API responses in frontend tests |
| Playwright | End-to-end testing |
| Ruff | Python linting and formatting |
| mypy | Python static type checking |
| ESLint | TypeScript and React linting |
| Prettier | Frontend formatting |

### Infrastructure

| Technology | Responsibility |
|---|---|
| Docker | Containerized environments |
| Docker Compose | Local database and full-stack orchestration |
| GitHub | Source control |
| GitHub Actions | Continuous integration |
| Vercel | Intended frontend hosting |
| Render | Intended backend hosting |
| Neon | Intended production PostgreSQL hosting |

Frontend dependency graph is retained from the original Node.js 20.17.0
baseline and verified locally with Node.js 24.24.0/npm 11.21.3 using
`npm ci --engine-strict`: Vite 6.4.6, Vitest 3.2.7, @vitejs/plugin-react
4.7.0, React and React DOM 19.3.1, TypeScript 5.9.3, Tailwind CSS and
@tailwindcss/vite 4.3.5, TanStack Query 5.108.7, React Hook Form 7.93.0, Zod
4.6.7, MSW 2.15.0, ESLint 9.39.5, and Prettier 3.10.2. Preserve resolved
versions in `uv.lock` and `frontend/package-lock.json`.

Hosting providers remain subject to availability, compatibility, and cost verification.

## 3. High-Level System Architecture

    Customer / Administrator
               |
               v
    +-------------------------+
    | React SPA               |
    | Pages, Forms, Components|
    | Authentication Context  |
    | TanStack Query          |
    +-------------------------+
               |
          REST / JSON
          Bearer JWT
               |
               v
    +-------------------------+
    | FastAPI Application     |
    | Middleware              |
    | Authentication / RBAC   |
    | Request Validation      |
    +-------------------------+
               |
               v
    +-------------------------+
    | Business Modules        |
    | Auth | Events | Bookings|
    +-------------------------+
               |
               v
    +-------------------------+
    | Repository Layer        |
    | SQLAlchemy Sessions     |
    +-------------------------+
               |
               v
    +-------------------------+
    | PostgreSQL              |
    | Users, Events, Bookings |
    +-------------------------+

The frontend communicates exclusively with backend APIs. It must never connect directly to PostgreSQL.

All authoritative business decisions and persistence operations occur within the backend.

## 4. Repository Structure

Maintain a monorepo containing both applications, infrastructure, documentation, and tests.

    passora/
    |-- AGENTS.md
    |-- README.md
    |-- .gitignore
    |-- .env.example
    |-- compose.yaml
    |
    |-- docs/
    |   |-- REQUIREMENTS.md
    |   |-- ARCHITECTURE.md
    |   |-- DATABASE.md
    |   |-- API_CONTRACT.md
    |   |-- FRONTEND.md
    |   |-- TESTING.md
    |   |-- PLAN.md
    |   `-- ENGINEERING.md
    |
    |-- prompts/
    |   |-- INDEX.md
    |   `-- [preserved AI conversations]
    |
    |-- backend/
    |   |-- app/
    |   |   |-- __init__.py
    |   |   |-- main.py
    |   |   |-- api.py
    |   |   |
    |   |   |-- core/
    |   |   |   |-- config.py
    |   |   |   |-- database.py
    |   |   |   |-- security.py
    |   |   |   |-- dependencies.py
    |   |   |   |-- exceptions.py
    |   |   |   |-- error_handlers.py
    |   |   |   |-- clock.py
    |   |   |   |-- logging.py
    |   |   |   `-- middleware.py
    |   |   |
    |   |   |-- modules/
    |   |   |   |-- auth/
    |   |   |   |   |-- router.py
    |   |   |   |   |-- service.py
    |   |   |   |   |-- repository.py
    |   |   |   |   |-- models.py
    |   |   |   |   |-- schemas.py
    |   |   |   |   `-- dependencies.py
    |   |   |   |
    |   |   |   |-- events/
    |   |   |   |   |-- router.py
    |   |   |   |   |-- service.py
    |   |   |   |   |-- repository.py
    |   |   |   |   |-- models.py
    |   |   |   |   |-- schemas.py
    |   |   |   |   `-- dependencies.py
    |   |   |   |
    |   |   |   `-- bookings/
    |   |   |       |-- router.py
    |   |   |       |-- service.py
    |   |   |       |-- repository.py
    |   |   |       |-- models.py
    |   |   |       |-- schemas.py
    |   |   |       `-- dependencies.py
    |   |   |
    |   |   `-- cli/
    |   |       |-- create_admin.py
    |   |       `-- seed.py
    |   |
    |   |-- migrations/
    |   |   |-- versions/
    |   |   `-- env.py
    |   |
    |   |-- tests/
    |   |   |-- unit/
    |   |   |-- integration/
    |   |   |-- concurrency/
    |   |   |-- fixtures/
    |   |   `-- conftest.py
    |   |
    |   |-- alembic.ini
    |   |-- pyproject.toml
    |   |-- uv.lock
    |   |-- .env.example
    |   `-- Dockerfile
    |
    |-- frontend/
    |   |-- public/
    |   |-- src/
    |   |   |-- app/
    |   |   |   |-- App.tsx
    |   |   |   |-- routes.tsx
    |   |   |   `-- providers.tsx
    |   |   |
    |   |   |-- features/
    |   |   |   |-- auth/
    |   |   |   |-- events/
    |   |   |   |-- bookings/
    |   |   |   `-- admin/
    |   |   |
    |   |   |-- components/
    |   |   |   |-- ui/
    |   |   |   |-- layout/
    |   |   |   `-- feedback/
    |   |   |
    |   |   |-- lib/
    |   |   |   |-- api-client.ts
    |   |   |   |-- query-client.ts
    |   |   |   |-- errors.ts
    |   |   |   `-- formatters.ts
    |   |   |
    |   |   |-- assets/
    |   |   |-- styles/
    |   |   `-- main.tsx
    |   |
    |   |-- tests/
    |   |   |-- unit/
    |   |   |-- integration/
    |   |   |-- e2e/
    |   |   `-- mocks/
    |   |
    |   |-- package.json
    |   |-- package-lock.json
    |   |-- tsconfig.json
    |   |-- vite.config.ts
    |   |-- .env.example
    |   `-- Dockerfile
    |
    `-- .github/
        `-- workflows/
            `-- ci.yml

This is the intended repository structure, not a requirement to generate every file during initialization.

Create files incrementally as their corresponding functionality is implemented. Avoid empty placeholder modules and speculative abstractions.

Python package initialization files are omitted from nested directories in this diagram for readability.

## 5. Backend Layered Architecture

### 5.1 Dependency Direction

    Router
      |
      v
    Service
      |
      v
    Repository
      |
      v
    SQLAlchemy / PostgreSQL

Dependency injection connects these layers at application boundaries.

| Layer | Responsibilities | Must not contain |
|---|---|---|
| Router | HTTP input, dependencies, response schemas, status codes | Core business rules, direct SQL |
| Service | Business validation, use cases, coordination, transactions | HTTP-specific response handling |
| Repository | Queries, persistence, row locking, data retrieval | HTTP concerns, independent commits |
| Model | ORM mappings, relationships, database constraints | Request handling, orchestration |
| Schema | Input validation, output serialization, API contracts | Persistence operations |
| Core | Shared infrastructure and cross-cutting utilities | Feature-specific business workflows |

### 5.2 Router Layer

Routers expose FastAPI endpoints and coordinate request-level dependencies.

Responsibilities:

- Accept validated request schemas and query parameters.
- Resolve authenticated identity and authorization requirements.
- Resolve the appropriate service.
- Invoke the corresponding business operation.
- Return explicitly defined response schemas.

Routers must remain thin and must not manipulate database records directly.

### 5.3 Service Layer

Services implement application use cases.

Responsibilities:

- Enforce domain rules defined in REQUIREMENTS.md.
- Coordinate one or more repositories.
- Own transaction boundaries.
- Perform business validation against current persistent state.
- Translate expected persistence conflicts into domain exceptions.
- Produce results suitable for response serialization.

Examples:

    AuthService.register()
    AuthService.login()
    EventService.create_event()
    EventService.update_event()
    EventService.add_seats()
    BookingService.create_booking()
    BookingService.cancel_booking()

Service methods must be callable independently of FastAPI routing.

### 5.4 Repository Layer

Repositories encapsulate feature-specific database operations.

Examples:

    UserRepository.get_by_email()
    UserRepository.get_by_id()
    EventRepository.get_by_id()
    EventRepository.get_for_update()
    EventRepository.search_upcoming()
    BookingRepository.get_by_id()
    BookingRepository.list_by_user()
    BookingRepository.count_confirmed_for_event()

Repositories may add, update, query, flush, and lock records through their supplied session.

Repositories must not independently commit or create unrelated database sessions.

Avoid generic CRUD repositories that hide important query and transaction behaviour.

### 5.5 Models and Schemas

SQLAlchemy models represent persistent database structures.

Pydantic schemas represent API input and output contracts.

Maintain separate request and response schemas where their responsibilities differ. Do not expose ORM models directly as public API contracts.

Sensitive fields such as password hashes must never appear in response schemas.

Use explicit response mapping or controlled Pydantic serialization. Avoid triggering unexpected lazy-loading queries during serialization.

## 6. Backend Module Responsibilities

### Authentication Module

Owns:

- User persistence.
- Account registration.
- Credential verification.
- Token issuance.
- Current-user resolution.
- Role-based access dependencies.
- Administrator provisioning logic.

The authentication module must not depend on events or bookings.

### Events Module

Owns:

- Event persistence.
- Event creation and modification.
- Discovery and filtering.
- Event lifecycle validation.
- Inventory management.
- Event archival.

Event operations requiring confirmed-booking information may use a narrowly scoped booking repository query.

### Bookings Module

Owns:

- Booking persistence.
- Booking creation.
- Personal booking history.
- Booking cancellation.
- Historical price snapshots.
- Idempotency when enabled.

Booking services coordinate event and booking repositories within the same transaction.

### Shared Core

Owns:

- Configuration.
- Database engine and session factory.
- Password and token primitives.
- Shared dependencies.
- Domain exception hierarchy.
- HTTP exception translation.
- Clock abstraction.
- Logging and middleware.

The shared core must not become a dumping ground for feature-specific logic.

## 7. Cross-Module Dependencies

Cross-module coordination is permitted where required by business operations.

    AuthService
        -> UserRepository

    EventService
        -> EventRepository
        -> BookingRepository (confirmed-booking queries)

    BookingService
        -> BookingRepository
        -> EventRepository

Rules:

- Services may depend on repositories from another module when necessary.
- Services must not form circular service-to-service dependencies.
- Repositories must not invoke services.
- Cross-module writes must share the same transaction and session.
- Feature modules must not import frontend or HTTP-specific concerns into business logic.
- Shared infrastructure must not depend on feature services.

A service must not call another service that independently commits a transaction.

## 8. Dependency Injection

Use constructor injection for services and repositories. Use FastAPI Depends at the composition boundary.

Conceptual example:

    class BookingService:
        def __init__(
            self,
            session,
            booking_repository,
            event_repository,
            clock,
        ):
            self.session = session
            self.bookings = booking_repository
            self.events = event_repository
            self.clock = clock

Production composition:

    Request
      -> Request-scoped database session
      -> Repository instances sharing that session
      -> Service instance
      -> Router operation

Testing composition:

    Test
      -> Controlled session or test double
      -> Required repository implementations
      -> Fixed clock
      -> Service instance

Do not instantiate repositories, clocks, or database connections internally when they should be injected.

Use lightweight Protocol interfaces only where meaningful substitution or testability benefits exist. Do not create an interface for every class merely to satisfy a design pattern.

## 9. SOLID Application

| Principle | Application in Passora |
|---|---|
| Single Responsibility | Routers handle HTTP, services handle business operations, repositories handle persistence |
| Open/Closed | Extend behaviour through focused components and policies without repeatedly modifying unrelated modules |
| Liskov Substitution | Repository implementations and test doubles preserve expected behavioural contracts |
| Interface Segregation | Dependencies expose only operations required by their consumers |
| Dependency Inversion | Services receive repositories, clocks, and infrastructure dependencies through injection |

Apply SOLID pragmatically. Additional abstraction is justified only when it improves clarity, substitution, testing, or maintainability.

Avoid unnecessary inheritance hierarchies, generic frameworks, and interfaces without actual consumers.

## 10. Applicable Design Patterns

| Pattern | Usage |
|---|---|
| Repository | Encapsulate database queries and persistence operations |
| Service Layer | Centralize business use cases and transaction coordination |
| Dependency Injection | Supply dependencies externally and support isolated testing |
| Unit of Work | Use SQLAlchemy Session as the transaction and persistence coordination mechanism |
| DTO | Use Pydantic schemas to define API data boundaries |
| Factory | Compose services, repositories, sessions, and application dependencies |
| Adapter | Isolate infrastructure-specific password hashing and token operations |
| Middleware | Handle request identifiers, logging, and other cross-cutting HTTP concerns |

SQLAlchemy already provides Unit of Work behaviour. Do not build a redundant custom Unit of Work framework.

Use ordinary functions, classes, and composition when they are sufficient.

CQRS, event sourcing, distributed Saga, message brokers, and service discovery are unnecessary for the current architecture.

## 11. Transaction Ownership

Use synchronous SQLAlchemy with one business session per request. Protected requests
first resolve identity and current role through a separate short-lived authentication
session, close it, and pass an immutable principal to the business operation.

The database dependency creates and closes the session. It must not automatically commit successful requests.

Mutation services explicitly own transaction boundaries.

    Open request-scoped session
               |
    Resolve required dependencies
               |
    Begin or enter service-owned transaction
               |
    Acquire required locks
               |
    Validate current business state
               |
    Apply persistence changes
               |
    Commit on success / rollback on failure
               |
    Serialize response
               |
    Close session

Important constraints:

- Repositories participating in an operation share the same session.
- Inventory and booking changes must commit together.
- Exceptions must not leave the session in a failed transaction state.
- Read operations must not accidentally persist pending mutations.
- Construct response data while required ORM attributes remain safely accessible.
- Do not perform slow external network operations while holding inventory locks.

SQLAlchemy may automatically begin a transaction during authentication queries. The transaction design must account for this behaviour instead of blindly starting a nested transaction.

The exact transaction implementation, isolation level, lock ordering, and concurrency handling are specified in DATABASE.md.

## 12. Request Lifecycles

### 12.1 Registration

    Registration form
      -> POST /api/auth/register
      -> Request schema validation
      -> AuthService
      -> Normalize email and validate identity
      -> Hash password
      -> UserRepository
      -> Commit user record
      -> Serialize safe user response

Duplicate identity conflicts must be handled correctly even when registrations occur concurrently.

### 12.2 Protected Request

    Frontend API client
      -> Authorization: Bearer <token>
      -> Token validation
      -> Current user lookup
      -> Role authorization, when required
      -> Router
      -> Service
      -> Repository
      -> Response

Authentication establishes identity. Authorization determines whether the identity may perform the requested operation.

### 12.3 Event Discovery

    Discovery page
      -> TanStack Query
      -> GET /api/events or /api/events/search
      -> Validate filters
      -> EventService
      -> EventRepository
      -> PostgreSQL query
      -> Event response collection
      -> Render event cards

Public discovery uses separate read-only routes when enabled.

### 12.4 Ticket Booking

    Event details page
      -> Select ticket quantity
      -> POST /api/events/:id/book
      -> Authenticate and validate request
      -> BookingService
      -> Acquire event lock
      -> Revalidate eligibility and inventory
      -> Capture price and create booking
      -> Update available seats
      -> Commit transaction
      -> Return booking confirmation
      -> Invalidate affected frontend queries

All authoritative booking decisions occur inside the backend operation.

### 12.5 Booking Cancellation

    My Bookings
      -> Confirm cancellation
      -> POST /api/bookings/:id/cancel
      -> Authenticate request
      -> BookingService
      -> Identify associated event
      -> Acquire event lock, then booking lock
      -> Revalidate ownership and eligibility
      -> Update booking status
      -> Restore inventory
      -> Commit transaction
      -> Refresh affected frontend data

The service must not acquire booking locks before event locks.

### 12.6 Administrative Mutation

    Admin interface
      -> Submit validated form
      -> Protected administrative endpoint
      -> Verify ADMIN role
      -> EventService
      -> Acquire event lock when modifying existing events
      -> Validate business restrictions
      -> Apply changes and commit
      -> Refresh management and discovery queries

## 13. Error Handling Architecture

Business services raise meaningful domain exceptions rather than HTTP-specific exceptions.

Recommended exception categories:

    DomainError
    |-- ResourceNotFoundError
    |-- DuplicateResourceError
    |-- AuthenticationError
    |-- PermissionDeniedError
    |-- BusinessRuleViolationError
    |-- InventoryConflictError
    |-- IdempotencyConflictError

The exception hierarchy is illustrative. Create only classes required by actual error-handling behaviour.

Centralized FastAPI exception handlers translate domain failures into consistent HTTP responses.

    Domain exception
      -> Centralized exception handler
      -> HTTP status and stable error code
      -> Sanitized response
      -> Frontend error presentation

Handle request-validation errors consistently with other API errors.

Unexpected infrastructure failures must be logged safely and returned as generic server errors.

Exact response formats and error mappings belong in API_CONTRACT.md.

## 14. Frontend Architecture

Use feature-based organization rather than grouping every component by technical type.

    features/
    |-- auth/
    |   |-- api.ts
    |   |-- types.ts
    |   |-- schemas.ts
    |   |-- hooks/
    |   |-- components/
    |   `-- pages/
    |
    |-- events/
    |   |-- api.ts
    |   |-- types.ts
    |   |-- hooks/
    |   |-- components/
    |   `-- pages/
    |
    |-- bookings/
    |   |-- api.ts
    |   |-- types.ts
    |   |-- hooks/
    |   |-- components/
    |   `-- pages/
    |
    `-- admin/
        |-- api.ts
        |-- types.ts
        |-- schemas.ts
        |-- hooks/
        |-- components/
        `-- pages/

Create only subdirectories required by implemented functionality.

### 14.1 Component Responsibilities

| Component category | Responsibility |
|---|---|
| Pages | Route-level composition and workflow coordination |
| Feature components | Domain-specific presentation and interactions |
| Shared UI components | Reusable buttons, inputs, dialogs, cards, and tables |
| Layout components | Navigation, page containers, and administrative layout |
| Hooks | Reusable stateful behaviour and API integration |
| API modules | Feature-specific endpoint functions |
| Schemas | Form validation |
| Types | API and feature data contracts |

Keep business authority on the backend. Frontend components may derive display eligibility but cannot guarantee that a mutation will succeed.

### 14.2 State Management

| State type | Mechanism |
|---|---|
| Event and booking data | TanStack Query |
| Authentication identity and token | React Context |
| Form values and validation | React Hook Form and Zod |
| Ticket quantity and dialog visibility | Local component state |
| Search and filter parameters | URL search parameters where practical |
| Notifications | Lightweight shared feedback mechanism |

Do not duplicate server data into global client state unnecessarily.

Redux or another general-purpose global state framework is not required.

### 14.3 API Integration

Use a centralized API client responsible for:

- Configurable backend base URL.
- Authorization header attachment.
- JSON request and response handling.
- Consistent error normalization.
- Authentication-expiration handling.
- Request cancellation where supported.

Feature API modules define endpoint-specific functions.

    Page
      -> Feature hook
      -> Feature API module
      -> Shared API client
      -> Backend endpoint

Do not scatter raw network requests throughout presentation components.

### 14.4 Query Management

Use structured query keys.

Illustrative keys:

    ["events", "upcoming", filters]
    ["events", "detail", eventId]
    ["bookings", "me", userId]
    ["admin", "events", filters]

Invalidate affected queries after successful mutations.

| Mutation | Affected query groups |
|---|---|
| Create booking | Event details, discovery, personal bookings, relevant admin metrics |
| Cancel booking | Personal bookings, event details, discovery, relevant admin metrics |
| Create event | Discovery and admin listings |
| Update event | Event details, discovery, admin listings, affected booking displays |
| Delete event | Discovery, event details, admin listings, affected booking displays |
| Add seats | Event details, discovery, admin listings |

Do not optimistically modify authoritative ticket inventory. Prefer successful server responses followed by targeted cache invalidation.

Clear authentication-sensitive cached data on logout or identity change.

Detailed routes, page behaviour, visual standards, and query configuration belong in FRONTEND.md.

## 15. Configuration Architecture

Use environment-based configuration with validation during application startup.

| Environment | Purpose |
|---|---|
| Development | Local application development |
| Testing | Isolated automated verification |
| Production | Deployed application |

Backend configuration is centralized through Pydantic Settings.

Frontend configuration uses Vite environment variables for public settings only.

Never expose database credentials, JWT signing secrets, or private infrastructure configuration through frontend environment variables.

Maintain committed .env.example files containing placeholder credentials and secrets
only, alongside non-secret configuration. Actual secret-bearing .env files remain untracked.

## 16. Testing Architecture

Backend tests target different architectural boundaries:

    Unit tests
      -> Business rules and service behaviour

    Integration tests
      -> API, repositories, migrations, real PostgreSQL

    Concurrency tests
      -> Independent database sessions and competing operations

Frontend tests target:

    Unit / interaction tests
      -> Components, forms, hooks, user-visible behaviour

    Integration tests
      -> Feature workflows using controlled API responses

    End-to-end tests
      -> Running frontend, backend, and test database

Use dependency injection and controllable clocks to support deterministic verification.

Testing code is a permanent part of the repository.

Detailed scenarios, fixtures, isolation, and coverage gates belong in TESTING.md.

## 17. Deployment Architecture

### Local Development

    React / Vite development server
                |
    FastAPI / Uvicorn
                |
    PostgreSQL Docker container

Developers may run frontend and backend processes natively while PostgreSQL runs through Docker Compose.

A full-stack containerized configuration is a P1 enhancement.

### Intended Production Deployment [P1]

    Browser
       |
       v
    Vercel (React static application)
       |
     HTTPS
       |
       v
    Render (FastAPI application)
       |
    Secure database connection
       |
       v
    Neon (Managed PostgreSQL)

The frontend and backend remain independently deployable.

Production migrations must run through a controlled release procedure rather than uncontrolled schema creation during application startup.

Operational configuration, CI/CD, deployment verification, and rollback procedures belong in ENGINEERING.md.

## 18. Architectural Decision Records

| ID | Decision | Rationale | Trade-off |
|---|---|---|---|
| ADR-001 | Modular monolith | Clear business boundaries with simple deployment | Modules share one application runtime |
| ADR-002 | FastAPI | Typed validation, OpenAPI support, testability | Requires disciplined service boundaries |
| ADR-003 | PostgreSQL | Transactions, constraints, row locking, relational integrity | Requires database infrastructure |
| ADR-004 | Synchronous SQLAlchemy | Simpler transaction management and debugging | Blocking database operations require appropriate execution boundaries |
| ADR-005 | Feature-based modules | Cohesion and incremental development | Requires explicit cross-module dependency rules |
| ADR-006 | Router-service-repository separation | Isolated responsibilities and testability | Additional structure compared with direct CRUD endpoints |
| ADR-007 | Service-owned transactions | Atomic cross-repository business operations | Services must manage transaction boundaries carefully |
| ADR-008 | Pessimistic event locking | Reliable inventory protection under competing requests | Contention may serialize operations on popular events |
| ADR-009 | Soft event deletion | Preserve booking history and referential integrity | Requires consistent visibility filtering |
| ADR-010 | Decimal monetary arithmetic | Exact booking calculations | Requires explicit serialization |
| ADR-011 | JWT authentication with in-memory client storage | Simple token-based authentication without persistent browser tokens | Page refresh requires login; no immediate token revocation |
| ADR-012 | TanStack Query | Centralized server-state caching and invalidation | Requires disciplined query-key management |
| ADR-013 | Monorepo | Unified development history and coordinated changes | Frontend and backend tooling coexist |
| ADR-014 | Docker-based database | Reproducible development and testing | Requires Docker availability |
| ADR-015 | Separate public discovery APIs | Preserve protected API contracts | Additional read-only routes |
| ADR-016 | Incremental migrations | Traceable and reproducible schema evolution | Requires migration discipline |

Update this section when significant architectural decisions change. Record the reason, alternatives, and consequences.

## 19. Proposed Implementation Defaults

The following implementation choices require confirmation before adoption:

| Item | Proposed default |
|---|---|
| Client-side routing | React Router |
| HTTP client | Native Fetch API with a lightweight typed wrapper |
| JWT library | PyJWT |
| Argon2id library | argon2-cffi |
| API documentation | FastAPI-generated OpenAPI and Swagger UI |
| ORM serialization | Explicit Pydantic response schemas with controlled attribute mapping |
| Production worker configuration | Begin with a simple single-worker deployment; adjust based on verified needs |
| Repository layout | Follow Section 4, adapting only when justified |

Do not install additional dependencies or finalize unresolved implementation choices without approval.

## 20. Architectural Boundaries

Do not introduce:

- Microservices or distributed transactions.
- Redis, Kafka, or external message queues.
- Kubernetes or service discovery.
- CQRS or event sourcing.
- Generic enterprise repository frameworks.
- Redundant custom ORM or dependency injection frameworks.
- Premature caching infrastructure.
- Unnecessary abstraction layers.

Prefer a small number of well-defined components that solve current product requirements.

The architecture should remain understandable, testable, and maintainable by an individual developer.
