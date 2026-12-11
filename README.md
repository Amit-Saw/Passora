# Passora

Discover events. Reserve tickets. Manage bookings.

Passora is a full-stack event discovery and ticket reservation platform designed to provide a straightforward booking experience for customers and a centralized event management interface for administrators.

The project emphasizes reliable inventory management, secure authentication, transactional consistency, maintainable architecture, and test-driven development.

> Project status: Planning and development.
>
> The functionality, setup commands, and infrastructure described below represent the intended implementation. Verification results will be updated as development progresses.

## Table of Contents

- Project Overview
- Features
- Technology Stack
- Architecture
- Repository Structure
- Getting Started
- Environment Configuration
- Database Management
- Administrator Provisioning
- API Documentation
- Testing and Quality Assurance
- Application Screenshots
- Deployment
- Engineering Decisions
- Development Workflow
- My AI Usage
- Known Limitations
- Project Documentation
- Author

## 1. Project Overview

Event booking systems must handle more than event listings and ticket purchases. They must ensure that simultaneous reservations do not oversell inventory, cancellations restore the correct number of seats, historical booking prices remain accurate, and administrative operations do not invalidate existing reservations.

Passora is designed around these requirements.

The application provides two primary experiences:

- Customers can discover events, search and filter listings, reserve tickets, view booking history, and cancel eligible reservations.
- Administrators can create and manage events, update event information, adjust ticket inventory, and archive eligible events.

The backend acts as the authoritative source for authentication, authorization, pricing, availability, and booking eligibility.

## 2. Features

### Customer Features

- User registration and secure authentication.
- Upcoming event discovery.
- Search by event name and venue.
- Category, date, and price filtering.
- Event details and ticket availability.
- Ticket quantity selection.
- Booking confirmation.
- Personal booking history.
- Cancellation of eligible reservations.
- Responsive customer interface.

### Administrative Features

- Role-based administrative access.
- Event creation and modification.
- Event-code uniqueness enforcement.
- Ticket inventory management.
- Controlled capacity reduction.
- Event archival.
- Administrative event management interface.

### Backend Capabilities

- PostgreSQL persistence.
- JWT-based authentication.
- Argon2id password hashing.
- Transactional booking and cancellation.
- Concurrent inventory protection.
- Historical booking price snapshots.
- Centralized validation and error handling.
- Database migrations.
- Automated testing.

### Planned Enhancements

- Public event discovery.
- Booking request idempotency.
- Administrative overview metrics.
- Server-side pagination.
- Authentication rate limiting.
- Operational health endpoints.
- Automated CI/CD.
- Live application deployment.

All features listed above are planned until verified against the implementation.

The current implementation status is maintained in docs/PLAN.md.

## 3. Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend programming language |
| FastAPI | REST API development |
| SQLAlchemy 2 | Object-relational mapping |
| PostgreSQL 17 | Persistent relational database |
| Alembic | Database schema migrations |
| Pydantic | Validation and configuration |
| JWT | Token-based authentication |
| Argon2id | Password hashing |
| Uvicorn | ASGI application server |
| uv | Python dependency management |

### Frontend

| Technology | Purpose |
|---|---|
| React | Component-based user interface |
| TypeScript | Type-safe frontend development |
| Vite | Development and build tooling |
| HTML5 and CSS3 | Web structure and styling |
| Tailwind CSS | Responsive styling |
| TanStack Query | Server-state management |
| React Context | Authentication state |
| React Hook Form | Form management |
| Zod | Frontend validation |
| shadcn/ui | Selected reusable UI components |
| Lucide | Interface icons |

### Testing and Engineering

| Technology | Purpose |
|---|---|
| Pytest | Backend testing |
| HTTPX | API integration testing |
| pytest-cov | Backend coverage |
| Vitest | Frontend testing |
| React Testing Library | Component interaction testing |
| MSW | Controlled frontend API responses |
| Playwright | End-to-end testing |
| Ruff | Python linting and formatting |
| Mypy | Python static type checking |
| ESLint and Prettier | Frontend code quality |
| Docker Compose | Local infrastructure |
| GitHub Actions | Continuous integration |

These are selected technologies and target runtime versions.

### Baseline Tool Inspection — 2026-12-11

These observations include the SET-001 follow-up environment verification.

| Tool | Observed version / status |
|---|---|
| Python | 3.12.6 through python and py |
| Node.js | 20.17.0; approved project baseline |
| npm | 10.8.2 |
| uv | 0.13.14 installed in user scope; run through `python -m uv` until its scripts directory is on PATH |
| Docker CLI | 27.4.0 |
| Docker Compose | 2.31.0-desktop.2 |
| Docker engine | 27.4.0; running Linux engine through desktop-linux, verified by version and info |
| Git | 2.47.0.windows.1 |

Package metadata supports the approved runtime direction. Node.js 20.17.0 is the
project baseline; compatible frontend versions are pinned in ARCHITECTURE.md and
resolved successfully with engine-strict npm metadata. Application and database
integration are implemented incrementally under SET-002 and later tasks.
See SET-001 in docs/PLAN.md for baseline findings and verification evidence.

## 4. Architecture

Passora follows a feature-oriented modular monolith architecture with a layered backend and a component-based frontend.

### System Overview

```mermaid
flowchart TD
    A[React Frontend] -->|REST API / JSON| B[FastAPI Application]

    B --> C[Authentication and Authorization]
    B --> D[API Routers]

    D --> E[Business Services]
    E --> F[Repositories]
    F --> G[(PostgreSQL)]

    H[Alembic Migrations] --> G
    I[Automated Tests] -.-> B
    I -.-> G
```

### Backend Responsibilities

| Layer | Responsibility |
|---|---|
| Router | HTTP requests, responses, and dependency resolution |
| Service | Business rules, orchestration, and transaction ownership |
| Repository | Database queries and persistence |
| Model | Database entities and relationships |
| Schema | Request and response contracts |
| Core | Configuration, security, and shared infrastructure |

Backend functionality is organized into authentication, events, and bookings modules.

### Frontend Responsibilities

The frontend is organized into feature-specific modules supported by shared components and infrastructure.

- React components handle presentation.
- TanStack Query manages server data.
- Authentication Context manages session state.
- A centralized API client handles backend communication.
- Shared components provide consistent interactions and visual styling.

### Database Overview

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : creates
    EVENTS ||--o{ BOOKINGS : receives

    USERS {
        uuid id PK
        string name
        string email UK
        string password_hash
        string role
        timestamp created_at
    }

    EVENTS {
        uuid id PK
        string event_code UK
        string name
        string venue
        string category
        timestamp starts_at
        decimal ticket_price
        integer total_capacity
        integer available_seats
        timestamp created_at
        timestamp deleted_at
    }

    BOOKINGS {
        uuid id PK
        uuid user_id FK
        uuid event_id FK
        integer ticket_count
        decimal unit_price
        decimal total_price
        string status
        timestamp booked_at
        timestamp cancelled_at
    }
```

The database design preserves relationships between users, events, and bookings.

Event archival preserves historical booking references.

The complete schema and transaction strategy are documented in docs/DATABASE.md.

## 5. Repository Structure

The intended repository structure is:

```text
passora/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   ├── events/
│   │   │   └── bookings/
│   │   ├── cli/
│   │   └── main.py
│   ├── migrations/
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── concurrency/
│   │   └── fixtures/
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── uv.lock
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── features/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── assets/
│   │   └── styles/
│   ├── tests/
│   ├── package.json
│   ├── package-lock.json
│   └── .env.example
│
├── docs/
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API_CONTRACT.md
│   ├── FRONTEND.md
│   ├── TESTING.md
│   ├── PLAN.md
│   └── ENGINEERING.md
│
├── prompts/
│   └── INDEX.md
│
├── .github/
│   └── workflows/
├── .env.example
├── .gitignore
├── compose.yaml
├── AGENTS.md
└── README.md
```

Directories and configuration files will be introduced incrementally as their functionality is implemented.

## 6. Getting Started

### Prerequisites

Install the following tools:

- Git.
- Python 3.12.
- uv.
- Node.js 20.17.0.
- npm.
- Docker with Docker Compose.

Verify installation:

```bash
git --version
python --version
uv --version
node --version
npm --version
docker --version
docker compose version
```

The following development workflow is being verified incrementally. Backend
commands were verified for SET-002; the UI-001 frontend foundation is implemented
and verified locally.

### Step 1 — Clone the Repository

```bash
git clone https://github.com/Amit-Saw/Passora.git
cd Passora
```

The baseline commit is pushed to main at this origin.

### Step 2 — Configure Environment Files

Create local environment files from the supplied examples:

```text
.env.example          -> .env
backend/.env.example  -> backend/.env (optional; root .env is loaded by default)
```

Copy `frontend/.env.example` to `frontend/.env.local` when a non-default API
base URL is required.

Update database credentials, connection URLs, JWT configuration, and allowed frontend origins.

Never commit actual environment files.

### Step 3 — Start PostgreSQL

From the repository root:

```bash
docker compose up -d postgres postgres-test
```

Check service status:

```bash
docker compose ps
```

Development and automated testing use separate PostgreSQL environments.

### Step 4 — Set Up the Backend

```bash
cd backend
uv sync --locked
```

If uv's scripts directory is not on PATH, replace `uv` with `python -m uv`.

Apply database migrations:

```bash
uv run alembic upgrade head
```

Start the backend:

```bash
uv run uvicorn app.main:app --reload
```

Run the backend tests while PostgreSQL services are running:

```bash
uv run pytest
```

Set `APP_ENV=test` before running Alembic when targeting the test database.

Intended local backend address:

```text
http://localhost:8000
```

### Step 5 — Set Up the Frontend

Open another terminal:

```bash
cd frontend
npm ci
npm run dev
```

Intended local frontend address:

```text
http://localhost:5173
```

### Step 6 — Access the Application

Once both services are running:

1. Open the frontend.
2. Register a customer account.
3. Provision an administrator account.
4. Create an upcoming event.
5. Verify event discovery.
6. Create a reservation.
7. Verify booking history and cancellation.

## 7. Environment Configuration

### Backend

Backend environment variables (canonical JWT names approved):

| Variable | Purpose |
|---|---|
| APP_ENV | Current application environment |
| DATABASE_URL | PostgreSQL connection URL |
| TEST_DATABASE_URL | Isolated test database connection URL |
| JWT_SECRET | Secret used to sign access tokens |
| JWT_ALGORITHM | Approved token-signing algorithm |
| ACCESS_TOKEN_EXPIRE_MINUTES | Access token lifetime |
| CORS_ALLOWED_ORIGINS | Allowed frontend origins |
| LOG_LEVEL | Application logging level |

Illustrative development configuration:

```dotenv
APP_ENV=development

DATABASE_URL=postgresql+psycopg://<user>:<password>@localhost:5432/<database>
TEST_DATABASE_URL=postgresql+psycopg://<user>:<password>@localhost:5433/<test_database>

JWT_SECRET=<generated-secret>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

CORS_ALLOWED_ORIGINS=["http://localhost:5173"]
LOG_LEVEL=INFO
```

Replace all placeholders with environment-specific values.

The final configuration format must match the implemented settings class.

Generate a cryptographically secure JWT secret using:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Do not share or commit the generated value.

### Frontend

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

Frontend environment variables must contain public configuration only.

Database credentials and JWT signing secrets belong exclusively to the backend.

## 8. Database Management

Passora uses Alembic for version-controlled database migrations.

### Apply Migrations

```bash
cd backend
uv run alembic upgrade head
```

### Check Current Revision

```bash
uv run alembic current
```

### View Migration History

```bash
uv run alembic history
```

### Create a Migration

For development purposes:

```bash
uv run alembic revision --autogenerate -m "describe schema change"
```

Review autogenerated migrations before applying them.

Do not use ORM table creation as a substitute for managed migrations.

Development, test, and production migrations must target their respective databases.

### Fictional Demo Catalogue (Opt-In)

The 60-event catalogue in `backend/seed/demo-events.json` is fictional. Its
prices, venues, inventory, dates and descriptions are demonstration content;
Pexels photos are illustrative and do not depict the advertised events.

After applying migrations to the **local development** database, explicitly run:

```bash
cd backend
uv run python -m app.cli seed-demo-events
```

The command only accepts `APP_ENV=development` with the approved local
`passora_dev` database account and a local `passora`, `passora_dev`, or
`passora_demo` database. It validates the complete manifest and rejects
expired dates before writing. Event codes are insert-only: rerunning inserts
zero duplicates and never updates existing events, inventory, or bookings.
It does not run during application startup, migrations, CI, or production.
The four zero-seat events remain sold out. Do not silently change dates when
they expire; seek approval for an updated source dataset.

All 86 active direct CDN image variants returned JPEG bytes in bounded checks.
The 43 matching source pages were also reachable through a second read-only
HTTP path (the local HTTP client received 403). The current Pexels license
and October 2026 terms permit ordinary use subject to restrictions on
misleading association, people/brands, and third-party rights; they do
not themselves establish that every photo is suitable for a ticket listing.
Human review of imagery and delivery terms remains required before public
release. Do not deploy the demo imagery until that review is complete.
Four demo entries use visually reviewed neutral imagery for basketball,
DJ sets and stage drama. Other listings use verified, licensed Pexels
illustrations that broadly match their category, not necessarily their
specific fictional event; reuse is intentional. Do not interpret illustrative
stock photos as images of the fictional events.

## 9. Administrator Provisioning

Public registration creates ordinary customer accounts.

Administrator accounts are provisioned through a dedicated backend CLI.

Proposed command:

```bash
cd backend
uv run python -m app.cli.create_admin
```

The CLI should securely collect:

- Administrator name.
- Email address.
- Password.

Passwords must not be embedded in source code or exposed in terminal output.

The exact CLI invocation will be updated after implementation.

No default administrator credentials are included in the repository.

## 10. API Documentation

The backend exposes REST endpoints under:

```text
/api
```

FastAPI provides interactive OpenAPI documentation at the intended local addresses:

```text
Swagger UI: http://localhost:8000/docs
ReDoc:      http://localhost:8000/redoc
OpenAPI:    http://localhost:8000/openapi.json
```

### Authentication

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/auth/me | Authenticated |

### Events

| Method | Endpoint | Access |
|---|---|---|
| GET | /api/events | Authenticated |
| GET | /api/events/search | Authenticated |
| GET | /api/events/{id} | Authenticated |
| POST | /api/events | ADMIN |
| PUT | /api/events/{id} | ADMIN |
| DELETE | /api/events/{id} | ADMIN |
| POST | /api/events/{id}/add-seats | ADMIN |
| GET | /api/admin/events | ADMIN |

### Bookings

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/events/{id}/book | Authenticated |
| GET | /api/bookings/me | Authenticated |
| POST | /api/bookings/{id}/cancel | Booking owner |

Additional public discovery and operational endpoints may be introduced through approved enhancements.

### Authenticated Requests

Protected endpoints require a bearer token:

```http
Authorization: Bearer <access-token>
```

### Example Booking Request

```http
POST /api/events/<event-id>/book
Authorization: Bearer <access-token>
Content-Type: application/json
```

```json
{
  "tickets": 2
}
```

The backend determines the final price, validates inventory, and persists the reservation.

The frontend cannot override the booking owner or authoritative ticket price.

See [API Contract](docs/API_CONTRACT.md) for complete request schemas, response schemas, validation rules, and error codes.

## 11. Testing and Quality Assurance

Passora follows test-driven development for business-critical functionality.

The development cycle is:

```text
RED -> GREEN -> REFACTOR
```

Tests are written to establish expected behaviour before the corresponding implementation.

Meaningful RED and GREEN milestones are preserved in Git history.

### Backend Testing

From backend/:

```bash
uv run pytest
```

Run specific test layers:

```bash
uv run pytest tests/unit -q
uv run pytest tests/integration -q
uv run pytest tests/concurrency -q
```

Generate coverage:

```bash
uv run pytest \
  --cov=app \
  --cov-branch \
  --cov-report=term-missing \
  --cov-report=html:reports/coverage
```

Integration and concurrency tests require an isolated, migrated PostgreSQL test database.

### Frontend Testing

From frontend/:

```bash
npm run test
npm run test:coverage
```

### End-to-End Testing

When Playwright integration is available:

```bash
npx playwright install chromium
npm run test:e2e
```

### Code Quality

Backend:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy app
```

Frontend:

```bash
npm run lint
npm run format:check
npm run typecheck
npm run build
```

### Critical Verification Areas

- Authentication and role-based authorization.
- Event-code uniqueness.
- Search and filtering.
- Booking eligibility.
- Atomic inventory deduction.
- Concurrent booking protection.
- Cancellation ownership.
- Prevention of repeated seat restoration.
- Historical price preservation.
- Transaction rollback.
- Frontend interactions and failure handling.

### Verification Report

| Verification area | Target | Actual result |
|---|---|---|
| Backend statement coverage | At least 85% | Pending |
| Critical business services | Aim for 95% or higher | Pending |
| Frontend coverage | Aim for 75% or higher | 80.18% statements |
| Backend unit tests | Pass | Pending |
| API integration tests | Pass | Pending |
| PostgreSQL concurrency tests | Pass | Pending |
| Frontend interaction tests | Pass | 6 tests |
| End-to-end journeys | Pass when implemented | Pending |
| Linting | Pass | Pending |
| Type checking | Pass | Pending |
| Production build | Pass | Pending |
| Database migration verification | Pass | Pending |
| Inventory consistency | Zero inconsistent events | Pending |
| Fresh-clone verification | Pass | Pending |

No test execution or coverage result has been recorded yet.

Update this table using actual verification evidence before release.

The complete testing strategy is available in [Testing Documentation](docs/TESTING.md).

## 12. Application Screenshots

Screenshots will be captured from the actual running application after the corresponding features are implemented.

### Customer Experience

| Screen | Status |
|---|---|
| Landing page | Pending |
| Login and registration | Pending |
| Event discovery | Pending |
| Event details | Pending |
| Booking confirmation | Pending |
| Personal booking history | Pending |

### Administrative Experience

| Screen | Status |
|---|---|
| Event management | Pending |
| Event creation | Pending |
| Event editing | Pending |
| Inventory management | Pending |
| Administrative overview | Pending |

### Responsive Experience

Mobile and tablet screenshots will be captured after responsive verification.

Proposed screenshot directory:

```text
docs/screenshots/
```

Example Markdown reference to add after capturing an actual screenshot:

```markdown
![Event discovery interface](docs/screenshots/event-discovery.png)
```

Do not publish broken image references or conceptual mockups as implemented application screenshots.

## 13. Deployment

The intended deployment architecture is:

| Component | Target provider | Status |
|---|---|---|
| Frontend | Vercel | Not deployed |
| Backend | Render | Not deployed |
| Database | Neon PostgreSQL | Not provisioned |
| CI/CD | GitHub Actions | Not configured |

### Application Links

| Resource | Address |
|---|---|
| Source repository | https://github.com/Amit-Saw/Passora — public; no refs advertised at baseline inspection |
| Live frontend | Not available |
| Live backend | Not available |
| Production API documentation | Not available |

Deployment is subject to successful local verification, infrastructure availability, and approved hosting costs.

Production deployment requires:

- Secure environment configuration.
- HTTPS.
- Explicit CORS configuration.
- Controlled database migrations.
- Verified application builds.
- Production smoke testing.

See [Engineering Documentation](docs/ENGINEERING.md) for deployment and rollback procedures.

## 14. Engineering Decisions and Trade-offs

### Modular Monolith Instead of Microservices

A modular monolith keeps authentication, events, and bookings within one deployable backend while maintaining clear feature boundaries.

This reduces infrastructure complexity and makes cross-feature database transactions straightforward.

The trade-off is that modules cannot be independently deployed or scaled without additional architectural changes.

### PostgreSQL Instead of an In-Memory Database

PostgreSQL provides persistent storage, relational constraints, transactions, and row-level locking.

These capabilities are important for maintaining correct ticket inventory under concurrent requests.

The trade-off is additional local infrastructure and database configuration.

### Pessimistic Inventory Locking

Booking, cancellation, and inventory-changing operations coordinate through event-level database locks.

This prevents competing operations from independently modifying the same inventory using outdated values.

The trade-off is increased contention for highly popular events. Performance must be measured before considering alternative concurrency strategies.

### Soft Deletion

Events are archived instead of physically removed.

This preserves historical booking references and avoids destroying reservation history.

The trade-off is that discovery queries must consistently exclude archived records.

### Historical Price Snapshots

Each booking stores the applicable unit price and total price at reservation time.

Later event price changes do not modify historical booking values.

The trade-off is intentional duplication of monetary information to preserve historical accuracy.

### Decimal Monetary Representation

Monetary values use Decimal in Python and fixed-precision numeric types in PostgreSQL.

This avoids binary floating-point errors in authoritative price calculations.

### Synchronous Database Access

Synchronous SQLAlchemy provides explicit transaction handling and a straightforward repository model.

The trade-off is that blocking database operations require appropriate worker and connection-pool configuration.

### JWT Authentication with In-Memory Storage

Access tokens are short-lived and stored in frontend memory.

This avoids persistent browser token storage.

The trade-off is that refreshing the application requires authentication again, and server-side token revocation is not included in the initial scope.

### Test-Driven Development

Business behaviour is established through tests before implementation.

This supports incremental development and regression detection.

The trade-off is additional upfront testing effort, particularly for database integration and concurrent operations.

## 15. Development Workflow

Passora follows incremental, task-oriented development.

```text
Requirement
    -> Approved implementation task
    -> Failing behaviour test
    -> Minimum correct implementation
    -> Passing tests
    -> Refactoring when necessary
    -> Code review
    -> Integration
```

The project applies:

- SOLID principles.
- Separation of concerns.
- Dependency injection.
- Clean code practices.
- Explicit transaction ownership.
- Conventional Commits.
- Feature-oriented development.
- Human review of AI-assisted changes.

Illustrative commit sequence:

```text
test(booking): define insufficient inventory behaviour
feat(booking): reject reservations exceeding inventory
refactor(booking): simplify inventory validation
```

Actual Git history will reflect executed development activities rather than predetermined commit counts.

## 16. My AI Usage

### Tools Used

| Tool | Usage | Current status |
|---|---|---|
| ChatGPT | Requirements analysis, architecture planning, documentation, and engineering discussions | Used during planning |
| OpenCode with OpenAI GPT-6 Astra | SET-001 baseline inspection, Git initialization, configuration drafts, and documentation corrections | Used; completion review and conversation preservation pending |

Update this table to reflect all tools actually used during development.

### How AI Has Been Used So Far

ChatGPT has supported the planning stage of Passora through discussions covering:

- Functional requirements and business rules.
- Technology selection.
- Backend and frontend architecture.
- Database schema and transaction boundaries.
- Booking and cancellation concurrency.
- Authentication and authorization.
- API contract design.
- User interface planning.
- Testing and TDD strategy.
- Git workflow and commit organization.
- Deployment and release planning.

The initial documentation approach was reviewed and consolidated into eleven primary documents to reduce repetition and unnecessary context consumption during implementation.

During SET-001, OpenCode with OpenAI GPT-6 Astra inspected the local files, Git
configuration, remote accessibility, tool versions, and package metadata. It prepared
safe baseline configuration drafts, then initialized Git and corrected documentation
after explicit approval. The sequence review moved booking/cancellation protection
checks into initial milestones and added endpoint integration gates. Remaining setup
decisions are tracked in PLAN.md. Application implementation and automated application
testing have not begun.

### Planned Implementation Workflow

OpenCode is the current primary development agent. This session uses OpenAI GPT-6
Astra (openai/gpt-6-astra); record the actual tool and model for future sessions.

The planned workflow is:

1. Select a task from the implementation plan.
2. Review the relevant requirements and technical decisions.
3. Define expected behaviour through tests.
4. Implement the required functionality.
5. Execute applicable tests and quality checks.
6. Review the generated changes.
7. Approve or request corrections.
8. Preserve the corresponding development history.

AI-generated code will not be treated as correct solely because it appears complete or compiles successfully.

### Human Ownership

The human developer remains responsible for:

- Selecting and approving requirements.
- Making architectural decisions.
- Understanding generated implementations.
- Reviewing source code and tests.
- Validating business behaviour.
- Approving dependency changes.
- Reviewing security-sensitive operations.
- Approving repository integration and release.

AI assistance is intended to improve development productivity without transferring responsibility for software correctness.

### Review and Correction of AI Suggestions

During planning, the documentation structure was reconsidered because the original approach contained too many separate documents and risked unnecessary repetition.

The resulting approach consolidates related specifications while preserving important implementation decisions.

Additional implementation-stage examples will be recorded after actual development.

For each meaningful example, document:

- The problem being addressed.
- The AI-generated suggestion.
- The concern or defect identified.
- The human decision or correction.
- The verification performed.
- The resulting lesson.

Do not invent implementation incidents or claim reviews that have not occurred.

### AI Attribution in Git

Commits containing AI-assisted work include appropriate co-author attribution.

Example:

```text
feat(booking): implement atomic ticket reservation


Co-authored-by: OpenCode <noreply@opencode.ai>
```

The attribution identifies the actual contributing tool with a verified,
provider-controlled email.

### Conversation Records

AI conversation records are maintained in:

```text
prompts/
```

See [AI Conversation Index](prompts/INDEX.md).

Original conversation records or accessible share links will be preserved, with sensitive information redacted where necessary.

The index does not replace the original conversations.

### Reflection

The planning process has demonstrated that AI can help structure a complex software project, identify implementation risks, and turn requirements into actionable development tasks.

It has also highlighted the importance of controlling scope and avoiding unnecessary documentation or architectural complexity.

The final reflection will be expanded after implementation to describe actual development experiences, AI-generated defects, corrections, verification practices, and lessons learned.

## 17. Known Limitations

### Current Development Status

- Backend foundation is implemented; product features are pending.
- Alembic executes successfully; schema migrations have not yet been created.
- 10 backend foundation tests pass; product/domain tests are pending.
- Coverage results are not yet recorded.
- Application screenshots are not available.
- Live infrastructure has not been provisioned.
- Backend local setup is verified; frontend setup commands await implementation.

### Initial Product Scope

The initial product intentionally excludes:

- Payment gateway integration.
- Financial refunds.
- Assigned seating and seat maps.
- Temporary ticket holds.
- Email notifications.
- Ticket QR-code generation.
- Distributed microservices.
- Persistent authentication sessions.
- Server-side token revocation.

Optional enhancements may be deferred to protect core product quality.

Performance, scalability, accessibility, and security claims must be supported by actual verification rather than assumptions.

## 18. Project Documentation

| Document | Description |
|---|---|
| [AGENTS.md](AGENTS.md) | Coding-agent operating instructions |
| [Requirements](docs/REQUIREMENTS.md) | Functional requirements and business rules |
| [Architecture](docs/ARCHITECTURE.md) | Technical architecture and module boundaries |
| [Database](docs/DATABASE.md) | Schema, persistence, and concurrency |
| [API Contract](docs/API_CONTRACT.md) | REST API and security contracts |
| [Frontend](docs/FRONTEND.md) | Visual identity and interface implementation |
| [Testing](docs/TESTING.md) | Test strategy and verification scenarios |
| [Implementation Plan](docs/PLAN.md) | Task roadmap and development progress |
| [Engineering](docs/ENGINEERING.md) | Engineering standards and operations |
| [AI Conversation Index](prompts/INDEX.md) | AI conversation records |

## 19. Release Information

| Item | Current value |
|---|---|
| Release version | Pending |
| Final commit SHA | Pending |
| Repository URL | Pending |
| Git bundle | Pending |
| Bundle verification | Pending |
| Source archive | Pending |
| Deployment URLs | Not available |

Release information will be updated only after the corresponding artifacts and references have been verified.

## 20. Author

**Amit Saw**

Engineering student with interests in backend development, software architecture, and artificial intelligence.

- GitHub: [Amit-Saw](https://github.com/Amit-Saw)
- LinkedIn: [Amit Saw](https://www.linkedin.com/in/amitsaw/)

---

Passora is built around a simple objective: provide a reliable event booking experience supported by understandable code, consistent data, and meaningful engineering practices.
