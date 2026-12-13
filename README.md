# Passora

Discover events. Reserve tickets. Manage bookings.

Passora is a full-stack event discovery and ticket reservation platform designed to provide a straightforward booking experience for customers and a centralized event management interface for administrators.

The project emphasizes reliable inventory management, secure authentication, transactional consistency, maintainable architecture, and test-driven development.

> Project status: Planning and development.
>
> This document includes implementation results recorded on 2026-12-12 and the isolated demo deployment verified on 2026-12-13. The assessment demo is not a commercial production launch.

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

- Booking request idempotency.
- Administrative overview metrics.
- Server-side pagination.
- Authentication rate limiting.

Remaining features listed above are planned until verified against the implementation. Public event discovery, `/health` readiness, GitHub Actions CI and the live demo deployment are now implemented and verified.

The current implementation status is maintained in docs/PLAN.md.

## 3. Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python 3.12.6 | Backend programming language |
| FastAPI 0.167.0 | REST API development |
| SQLAlchemy 2.1.10 | Object-relational mapping |
| PostgreSQL 17 | Persistent relational database |
| Alembic 1.20.1 | Database schema migrations |
| Pydantic 2.14.4 | Validation and configuration |
| PyJWT 2.15.1 | Token-based authentication |
| argon2-cffi 25.1.0 (Argon2id) | Password hashing |
| Uvicorn 0.56.0 | ASGI application server |
| uv 0.13.14 | Python dependency management |

### Frontend

| Technology | Purpose |
|---|---|
| React 19.3.1 | Component-based user interface |
| TypeScript 5.9.3 | Type-safe frontend development |
| Vite 6.4.6 | Development and build tooling |
| HTML5 and CSS3 | Web structure and styling |
| Tailwind CSS 4.3.5 | Responsive styling |
| TanStack Query 5.108.7 | Server-state management |
| React Context | Authentication state |
| React Hook Form 7.93.0 | Form management |
| Zod 4.6.7 | Frontend validation |
| Local UI primitives | Reusable components following shadcn/ui conventions (no runtime dependency) |
| Lucide React 0.468.0 | Interface icons |

### Testing and Engineering

| Technology | Purpose |
|---|---|
| Pytest 9.2.0 | Backend testing |
| HTTPX 0.29.0 | API integration testing |
| pytest-cov 7.1.0 | Backend coverage |
| Vitest 3.2.7 | Frontend testing |
| React Testing Library 16.3.0 | Component interaction testing |
| MSW 2.15.0 | Controlled frontend API responses |
| Playwright | End-to-end browser testing |
| Ruff 0.17.7 | Python linting and formatting |
| Mypy 2.4.1 | Python static type checking |
| ESLint 9.39.5 and Prettier 3.10.2 | Frontend code quality |
| Docker Compose | Local infrastructure |
| GitHub Actions | Continuous integration |

Versions are the locked dependency versions observed on 2026-12-12.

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

These are historical 2026-12-11 observations. The current frontend build
baseline is Node.js 24 LTS/npm 11 for the ₹0 demo; Node.js 24.24.0/npm
11.21.3 were verified locally with the unchanged locked dependencies. The P0 application and
database integration are implemented and verified. See SET-001 in docs/PLAN.md
for baseline findings and later entries for implementation evidence.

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
│   ├── ENGINEERING.md
│   └── NEON_OPERATIONS.md
│
├── prompts/
│   └── INDEX.md
│
├── scripts/
│   ├── postgres_backup.py
│   └── postgres_restore_drill.py
│
├── .github/
│   └── workflows/
├── .env.example
├── .gitignore
├── compose.yaml
├── neon.ts
├── AGENTS.md
└── README.md
```

Directories and configuration files reflect the implemented application.

## 6. Getting Started

### Prerequisites

Install the following tools:

- Git.
- Python 3.12.
- uv.
- Node.js 24 LTS with npm 11.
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

The setup below was re-verified from a fresh clone on 2026-12-12: dependency
installation, migrations on a new database, both test suites, the production
build, and live backend and frontend servers all succeeded.

### Step 1 — Clone the Repository

```bash
git clone https://github.com/Amit-Saw/Passora.git
cd Passora
```

The current release state is on main at this origin.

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

Command:

```bash
cd backend
uv run python -m app.cli create-admin --name "Administrator Name" --email admin@example.com
```

The CLI securely collects:

- Administrator name (argument).
- Email address (argument).
- Password (`PASSORA_ADMIN_PASSWORD` environment variable, or a hidden prompt).

Passwords must not be embedded in source code or exposed in terminal output.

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
uv run pytest -m concurrency -q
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

When a local PostgreSQL test container and Chromium are available:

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
| Backend statement coverage | At least 85% | 95% (branch-enabled run) |
| Critical business services | Aim for 95% or higher | Bookings 98%, auth service 96%, events service 93% |
| Frontend coverage | Aim for 75% or higher | 94.07% statements, 84.90% branches |
| Backend unit tests | Pass | 323 tests pass in total (unit, integration, concurrency) |
| API integration tests | Pass | Pass |
| PostgreSQL concurrency tests | Pass | 19 tests pass (`pytest -m concurrency`) |
| Frontend interaction tests | Pass | 83 tests pass |
| End-to-end journeys | Pass when implemented | 24 Playwright checks pass across Chromium, Firefox and WebKit: E2E-01–E2E-05 plus three axe accessibility scans per browser; CI run `49072710500` passed |
| Linting | Pass | Ruff and ESLint pass |
| Type checking | Pass | Mypy and TypeScript pass |
| Production build | Pass | Vite production build passes |
| Database migration verification | Pass | Fresh database upgraded through six revisions to `c1645f90d3e2`; Alembic reports no model drift |
| Inventory consistency | Zero inconsistent events | Integrity audit tests pass |
| Encrypted backup and restore drill | Pass on disposable local data | 21,536-byte encrypted dump restored into a disposable database; revision, 4 tables, 61 events, 3 users, 4 bookings and zero invalid inventory rows verified; drill database dropped |
| Fresh-clone verification | Pass with setup caveat | Clone of `086cae8` installed from lockfiles, migrated fresh isolated databases, provisioned an administrator, passed tests, built and served successfully on 2026-12-12; existing local PostgreSQL containers and development credentials were reused. Final-candidate re-validation remains part of release approval |

Results recorded 2026-12-12. Backend coverage is measured with `--cov-branch`;
frontend coverage uses the Vitest V8 provider. CI runs the same suites on Linux.

### Known Limitations

- Automated Playwright E2E (QA-002) passes locally and in CI across Chromium,
  Firefox and WebKit, including axe scans, keyboard/focus checks and browser
  verification. Manual NVDA testing was not conducted and was removed from the
  assessment scope by owner approval on 2026-12-13.
- Responsive checks used emulated viewports; no physical-device testing has
  been performed. No formal WCAG compliance is claimed.
- Original ChatGPT, Copilot and OpenCode conversation records are not yet preserved in
  `prompts/`; preservation is explicitly owner-deferred, not complete, and
  does not block development, release preparation, or deployment.
- Pexels licence terms were reviewed on 2026-12-12 and all 86 image URLs in
  the canonical demo seed returned image data. Photo suitability and final
  publication approval remain a human release decision.
- Local development and QA data (demo events, review accounts, one archived
  event, one cancelled booking, one confirmed booking) remain in the local
  PostgreSQL database; they are not production data.
- Health endpoints, metrics, booking idempotency, rate limiting and public
  event endpoints are implemented in the P1 enhancement batch (EXT-001–EXT-004).
- The P1 cinematic UI/UX redesign and final UI refinements (UX-009) were
  approved and merged into `main`.
- One local coverage run reported an unexplained test failure without captured
  details; a rerun and main CI passed. Manual NVDA testing was not conducted;
  Playwright E2E is implemented and passing.
- The root `.env.example` uses `http://localhost:8000`; frontend API paths
  already append `/api`.
- `npm audit` reports 13 development-only advisories (11 moderate, 2 critical);
  `npm audit --omit=dev` reports none. Removing them requires major upgrades to
  Vitest 4.1.12, `@vitest/coverage-v8` 5.1.2 and `typescript-eslint` 8.75.0,
  which need separate approval and regression testing.
- Encrypted logical backup and restore-drill tooling exists in `scripts/` and
  passed a disposable local drill on 2026-12-12. A restore rehearsal against a
  disposable Neon PostgreSQL 18 branch is still required. Production has no
  scheduled independent backup, off-project storage, or failure alerting, so it
  must not hold real customer data until that infrastructure is approved.
- Published history retains six legacy `AI@users.noreply.github.com` trailers
  and 48 Copilot account trailers that do not meet the current attribution
  policy. The history is preserved and disclosed rather than rewritten.

The complete testing strategy is available in [Testing Documentation](docs/TESTING.md).

## 12. Application Screenshots

Captured in a real browser from the current running application on 2026-12-12
at 1440×900 (desktop) and 375×812 (mobile emulation). The customer and admin
screens use the local development database; these are not mockups. Both themes
retain the deliberately dark cinematic hero, while the surrounding shell
follows the selected theme.

### Customer Experience

![Cinematic landing page with dark theme](docs/screenshots/landing-cinematic-dark-1440.png)

_Landing page, dark theme._

![Cinematic landing page with light theme](docs/screenshots/landing-cinematic-light-1440.png)

_Landing page, light theme._

![First-visit demo notice on the dark landing page](docs/screenshots/demo-notice-first-visit-dark-1440.png)

_Dismissible demo information, available again from the header._

![Event discovery with fictional demo listings](docs/screenshots/event-discovery-dark-1440.png)

_Event discovery with the local demo catalogue and individual demo badges._

![Event details and booking controls](docs/screenshots/event-details-booking-dark-1440.png)

_Event details, photo attribution and reservation controls._

![Personal booking history](docs/screenshots/booking-history-dark-1440.png)

_Personal booking history from the local database._

### Administrative Experience

![Administrator event-management workspace](docs/screenshots/admin-workspace-dark-1440.png)

_Administrator workspace with the local demo catalogue._

### Responsive Experience

![Mobile navigation drawer at 375px](docs/screenshots/mobile-navigation-dark-375.png)

_Mobile navigation at 375×812. Landing, discovery, details, bookings and
administrator layouts were also inspected from 320px through 1920px._

## 13. Deployment

The deployed demo architecture is:

| Component | Target provider | Status |
|---|---|---|
| Frontend | Vercel Hobby | Live at https://passora-seven.vercel.app ; production deployment `D9kr3MDrU`, source `0d2bfaf` |
| Backend | Render Free | Live demo service; deployment `dep-dcf2vgc0916s739neiag`, source `0d2bfaf` |
| Database | Neon PostgreSQL | Isolated `passora-demo` project, PostgreSQL 18.7; six migrations at `c1645f90d3e2`; 60 fictional events |
| CI/CD | GitHub Actions | Main run [49072710500](https://github.com/Amit-Saw/Passora/actions/runs/49072710500) passed on `0d2bfaf`, including all five jobs |

### Application Links

| Resource | Address |
|---|---|
| Source repository | https://github.com/Amit-Saw/Passora — public; main and feature branches published |
| Live frontend | https://passora-seven.vercel.app |
| Demo backend API | https://passora-api.onrender.com |
| Demo health | https://passora-api.onrender.com/health |
| Demo API documentation | https://passora-api.onrender.com/docs |

Deployment is subject to successful local verification, infrastructure availability, and approved hosting costs.

Production deployment requires:

- Secure environment configuration.
- HTTPS.
- Explicit CORS configuration.
- Controlled database migrations.
- Verified application builds.
- Production smoke testing.

Deployment configuration and demo operation:

- `render.yaml` defines the deployed Render Free web service and `/health` check.
- `frontend/vercel.json` defines the Vite build and SPA rewrite.
- The isolated demo database is already at migration head; do not run
  migrations on every instance start.

Required environment variable names:

- Render: `APP_ENV`, `DATABASE_URL`, `DATABASE_URL_UNPOOLED`, `JWT_SECRET`,
  `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ALLOWED_ORIGINS`,
  `LOG_LEVEL`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
  `AWS_ENDPOINT_URL_S3`, `AWS_REGION`.
- Vercel: `VITE_API_BASE_URL`.
- One-time administrator provisioning reads `PASSORA_ADMIN_PASSWORD`; clear
  the process variable after use and keep the owner copy in a protected vault.

The compromised demo database role password was rotated and both Render
database URLs were updated. The private Neon `uploads` bucket is branch-scoped
and its S3 credentials are held only by Render. A dedicated demo QA administrator
was provisioned; its password is in an owner-machine, DPAPI-protected file
outside the repository. Never expose it in frontend variables. Live API checks
covered registration, login, authorization, 60-event catalogue, booking and
cancellation, admin inventory/edit/archive, and private signed-image retrieval;
synthetic API and browser QA customer/event/booking/image records were cleaned up. The
deployed frontend was verified in Chromium for registration/login, catalogue,
search, event details, booking/cancellation, demo notice and three theme
settings; the administrator login and management page were additionally
verified in headless Chromium, including event creation, inventory adjustment,
editing, image upload and archival. On the final deployed commit `0d2bfaf`,
`/health` returned HTTP 200, exact-origin CORS preflight succeeded, and a
Chromium smoke check passed landing, administrator login, the 60-event
catalogue and production card-image loading with no page errors. CORS allows
only the exact frontend origin; the SPA rewrite serves direct deep links.
Firefox and WebKit live landing and registration-route smoke checks passed at
a mobile viewport; the full customer/admin workflow was not repeated in those
browsers. CI's local E2E matrix passed. Fresh live captures are stored in
`docs/screenshots/assessment-2026-12-13/`.
Render Free cold starts and Neon Free's limited recovery window
preclude a commercial availability or disaster-recovery guarantee.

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
| ChatGPT | Requirements analysis, architecture planning, documentation, and engineering discussions | Used during planning (AI-001) |
| OpenCode | Repository baseline, inventory and concurrency work, demo catalogue, frontend gate, P0 audit, UI/UX redesign, release readiness, encrypted backup tooling, and the isolated demo deployment | Used across several sessions (AI-002, AI-003, AI-006–AI-015) |
| Copilot SDK in VS Code | UI-001 frontend foundation and UI-002 authentication interface | Used (AI-004, AI-005) |

OpenCode sessions used different models (OpenAI GPT-6 Astra, OpenAI GPT-6
Sol, SubQ Savant 1.4 Free, and DeepSeek V4.1 Flash Free); the current session
uses SubQ Savant 1.4 Free, and the model for each session is recorded in
[prompts/INDEX.md](prompts/INDEX.md).

Original conversation records have not yet been verified as preserved. The
approved methods remain original exports, accessible share links, or complete
verbatim transcripts. Preservation is deferred by explicit project-owner
decision and does not block development, release preparation, or deployment.
The requirement and missing-record status remain visible. Nothing was
fabricated to fill the gap.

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

During SET-001, an OpenCode session inspected the local files, Git configuration,
remote accessibility, tool versions, and package metadata. It prepared safe
baseline configuration drafts, then initialized Git and corrected documentation
after explicit approval. Later OpenCode sessions implemented and verified the P0
backend, inventory concurrency protections, the fictional demo catalogue, the
frontend gate, the P0 audit, release verification, and encrypted backup/restore
tooling, with the human developer approving each task. A Copilot SDK session in
VS Code contributed the UI-001 foundation and UI-002 authentication interface.
Automated application testing is established: 340 backend and 83 frontend tests
pass in CI.

### Planned Implementation Workflow

OpenCode is the current primary development agent. This assessment
continuation uses SubQ Savant 1.4 Free
(opencode/subq-savant-1.4-free); earlier sessions used other models as
recorded in prompts/INDEX.md. Record the actual tool and model for each session.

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

Implementation-stage examples:

- **Flaky booking-confirmation test (FIX-001).** An AI-assisted test asserted
  the confirmation heading synchronously after the URL changed. CI failed on a
  documentation-only commit, proving the test was timing-dependent. The fix
  awaited the same heading with `findByText`; the assertion was not weakened,
  and main CI then passed.
- **Dialog keyboard handling.** Browser review found that opening a
  confirmation dialog left focus on the trigger behind it. RED tests required
  focus to move inside, Tab to wrap, Escape to close, and focus to return; the
  implementation was corrected to satisfy them.
- **Administrative overflow at 375px.** Browser measurement found a 479px
  document in a 375px viewport. A regression test required the navigation to
  wrap; the layout was corrected and re-measured at 375/768/1024/1440px.

These examples were reviewed by the human developer as part of task approval.
Do not invent implementation incidents or claim reviews that have not occurred.

### AI Attribution in Git

Recent AI-assisted commits include the verified OpenCode co-author attribution.
Legacy commits retain six `AI@users.noreply.github.com` trailers and 48 Copilot
GitHub-account trailers whose provider-controlled identity has not been verified
under the current policy. These require owner review; history has not been rewritten.

Example:

```text
feat(booking): implement atomic ticket reservation


Co-authored-by: OpenCode <noreply@opencode.ai>
```

The attribution identifies the actual contributing tool with a verified,
provider-controlled email.

### Conversation Records

The conversation register and preservation status are maintained in:

```text
prompts/
```

See [AI Conversation Index](prompts/INDEX.md).

Original exports, accessible share links, or complete verbatim transcripts
remain the approved preservation methods, subject to sensitive-information
review. None has been verified as preserved; the owner explicitly deferred
this work without making it a release or deployment gate. The index does not
replace the original conversations.

### Reflection

The planning process has demonstrated that AI can help structure a complex software project, identify implementation risks, and turn requirements into actionable development tasks.

It has also highlighted the importance of controlling scope and avoiding unnecessary documentation or architectural complexity.

Implementation confirmed the value of verification over assumption: CI exposed a timing-dependent test, browser review exposed keyboard-focus and narrow-layout defects, and each was corrected test-first. The remaining limits are recorded honestly rather than presented as complete.

## 17. Known Limitations

### Current Development Status

- The P0 backend, frontend, and demo catalogue are implemented; selected P1
  enhancements are deferred.
- Six versioned Alembic migrations exist; head is `c1645f90d3e2`.
- 323 backend and 83 frontend tests pass.
- Measured coverage: backend 95%, frontend 94.07% statements and 84.90%
  branches.
- Application screenshots are captured in `docs/screenshots/`.
- Isolated demo backend, database and frontend are live; see the deployed
  browser verification and remaining limitations in the deployment section.
- Backend and frontend setup are verified from a fresh clone.
- AI conversation records remain unpreserved (see above).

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
| [Production Readiness](docs/PRODUCTION_READINESS_CHECKLIST.md) | Deployment authorization checklist and blockers |
| [AI Conversation Index](prompts/INDEX.md) | AI conversation records |

## 19. Release Information

| Item | Current value |
|---|---|
| Release version | `v1.0.0` |
| Final commit SHA | `86c6c429bb4b2d9f295af74ae812644ef2e3f196` |
| Final CI | Run `48975198834` passed on `86c6c42` |
| Annotated tag object | `0565d11089bb5533369866ad87876e87eff0f560` |
| Repository URL | https://github.com/Amit-Saw/Passora |
| Git bundle | `passora-v1.0.0.bundle` (9,051,544 bytes) |
| Bundle SHA-256 | `459c197da31f284801f53cecf3e3c58c4cf6f86c8e3334e37ab732abd13e2c32` |
| Bundle verification | Passed: complete history, 33 refs, tag and `main` at `86c6c42`; fresh clone tree matches, 228 tracked files, 6 migrations, clean `git fsck --full` |
| Source archive | Not requested |
| Deployment URLs | Frontend: https://passora-seven.vercel.app ; demo API: https://passora-api.onrender.com |
| Verified application deployment | `0d2bfaf` on both hosting services; Render `dep-dcf2vgc0916s739neiag`, Vercel `D9kr3MDrU` |

The annotated tag was published on 2026-12-12; the bundle remains a verified
local release artifact. The post-release demo deployment was verified from
`main` on 2026-12-13 without changing `v1.0.0` or its bundle.

## 20. Author

**Amit Saw**

Engineering student with interests in backend development, software architecture, and artificial intelligence.

- GitHub: [Amit-Saw](https://github.com/Amit-Saw)
- LinkedIn: [Amit Saw](https://www.linkedin.com/in/amitsaw/)

---

Passora is built around a simple objective: provide a reliable event booking experience supported by understandable code, consistent data, and meaningful engineering practices.
