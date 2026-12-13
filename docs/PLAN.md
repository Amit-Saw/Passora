# Passora — Implementation Plan

## 1. Execution Strategy

Develop Passora incrementally using a backend-first approach.

Implementation sequence:

    Project initialization
        -> Backend foundation
        -> Authentication
        -> Event management
        -> Booking and cancellation
        -> Inventory and concurrency verification
        -> Customer frontend
        -> Administrative frontend
        -> Core product verification
        -> Selected enhancements
        -> Deployment and final release

Complete and verify business-critical backend functionality before integrating the corresponding frontend workflows.

Do not prioritize optional visual features or infrastructure over functional correctness, security, and data integrity.

### Endpoint Protection and Integration Gates

Task order describes incremental development milestones, not permission to expose
incomplete endpoints on main. Before declaring an endpoint complete or merging
changes that expose it on main, all its applicable protections and verification
must pass:

| Endpoint group | Required milestones and protections |
|---|---|
| Registration | AUTH-001–AUTH-002: validation, USER-only creation, normalized uniqueness, including duplicate-registration race |
| Login and protected access | AUTH-003–AUTH-004: JWT validation, current database role, authorization, and session boundaries |
| Event creation | EVT-001–EVT-002: ADMIN authorization, validation, inventory initialization, and duplicate-code race |
| Customer/admin reads | EVT-003–EVT-004 as applicable: authentication, ADMIN-only management listing, visibility, and approved filtering/ordering |
| Event updates, archival, and capacity changes | EVT-005–EVT-006, INV-001–INV-002, INV-004: confirmed-booking restrictions, capacity invariant, shared event locks, rollback, and administrative races |
| Booking creation | BOOK-001–BOOK-002, INV-003–INV-004: authenticated ownership, strict input, current eligibility/price, atomic inventory deduction, rollback, and competing mutations |
| Personal history | BOOK-003: authenticated owner-only retrieval and historical data preservation |
| Cancellation | BOOK-004–BOOK-005, INV-003–INV-004: ownership including ADMIN, confirmed status, post-lock time validation, single restoration, rollback, and competing mutations |

Keep staged backend work on a feature/integration branch while its gates are open.
Task branches may target that branch, subject to approval. A task may be approved as
an incremental milestone while endpoint completion remains explicitly pending;
do not describe such a milestone as a complete or main-ready endpoint.
These are integration gates, not circular task dependencies.

Write protection tests before their implementations. Introduce authentication and
ownership checks with each initial endpoint implementation. Booking and cancellation
mutations must validate eligibility against locked current state from their first implementation;
later tasks extend failure-path coverage and cross-operation verification.
Track outstanding gates in each affected task's completion record.

## 2. Priority Definitions

| Priority | Meaning |
|---|---|
| P0 | Required for a functional, secure, reproducible core product |
| P1 | Approved enhancements that improve product quality or operational readiness |
| P2 | Optional improvements requiring available time and explicit approval |

P0 tasks must not be deferred without explicit approval.

P1 tasks may be reordered or deferred according to available time.

P2 tasks must not begin until core functionality is stable.

## 3. Documentation References

| Document | Purpose |
|---|---|
| AGENTS.md | Agent operating rules and approval boundaries |
| REQUIREMENTS.md | Functional requirements and business rules |
| ARCHITECTURE.md | Technical architecture and module responsibilities |
| DATABASE.md | Persistence, transactions, and concurrency |
| API_CONTRACT.md | API schemas, endpoints, and security |
| FRONTEND.md | Visual identity and frontend behaviour |
| TESTING.md | Test scenarios and verification standards |
| ENGINEERING.md | Git, engineering standards, CI/CD, and deployment |
| README.md | Project usage and actual verification results |
| prompts/INDEX.md | AI conversation records |

For each task, read AGENTS.md, the relevant task definition, and only the necessary sections of supporting documents.

Do not repeatedly load unrelated documentation or complete conversation histories.

## 4. Task Status Model

| Status | Meaning |
|---|---|
| TODO | Not started |
| IN_PROGRESS | Approved and actively being implemented |
| REVIEW | Implementation and verification complete; awaiting human review |
| DONE | Verified and approved |
| BLOCKED | Cannot proceed because of an unresolved dependency or decision |
| DEFERRED | Explicitly postponed |

Only one primary implementation task should be IN_PROGRESS at a time.

A task must not be marked DONE merely because implementation code exists.

## 5. Current Execution State

    Current phase: Phase 11 — Final Release
    Current task: REL-001 closure (owner-approved)
    Task status: all planned tasks DONE; REL-001 DONE with documented preservation exceptions
    Last completed task: REL-001 — Documentation and Final Verification
    Backend status: P0 integrated; production safety and private image storage merged in 1b3b5a6; `/health` endpoint added; encrypted backup/restore tooling prepared
    Frontend status: UI-001–UI-007 and UX-001–UX-009 verified; admin private-image upload merged
    Database status: Production project remains empty; isolated demo project at c1645f90d3e2 with 60 fictional events, a private uploads bucket and six-hour PITR only
    Test status: Local verification 2026-12-13 on feature/ext-completion: 379 backend tests passed, 1 skipped (OpenSSL absent on Windows), and 87 frontend tests passed; the latest published main CI run 49075981945 passed on 94a1609 before this batch
    Deployment status: Demo live at https://passora-seven.vercel.app; Render health https://passora-api.onrender.com/health; deployed commit 0d2bfaf on Render dep-dcf2vgc0916s739neiag (manual deploy); Vercel production passora-hm98hwnko-rcoem.vercel.app is docs-only at 94a1609; v1.0.0 tag and bundle unchanged
    Next action: integration authorization (hosted database migration, Render deploy, PR merges); repository licence remains owner-only

Original AI conversation preservation was closed by explicit owner approval on
2026-12-13 with documented exceptions: the OpenCode session export is preserved,
the ChatGPT share link is recorded without a local transcript, and the Copilot
sessions AI-004/AI-005 are unavailable. Missing records are not represented as
preserved.
REL-002 is complete under this approved dependency exception. QA-002 is
DONE under the 2026-12-13 revised scope: automated E2E, axe, keyboard/focus and
browser checks pass; manual NVDA testing was not conducted and is no longer
required.

Update this section after each approved task completion.

## 6. Phase 1 — Project Initialization

### SET-001 — Repository and Planning Baseline

Priority: P0

Dependencies: None.

Reference: AGENTS.md, ARCHITECTURE.md, ENGINEERING.md.

Implementation:

- Finalize the consolidated documentation.
- Review unresolved implementation defaults.
- Verify required development tools and versions.
- Initialize a fresh Git repository.
- Configure the approved repository name and remote.
- Create .gitignore and environment examples.
- Preserve existing AI conversation records.
- Establish the initial documentation baseline.

Acceptance:

- Repository contains the approved planning documents.
- No credentials or generated dependency files are tracked.
- Tool availability and version compatibility are recorded.
- Unresolved decisions are explicitly documented.
- Initial commit is created only after authorization.

Verification: Repository inspection, Git status, tool version checks.

#### Baseline review — 2026-12-11

Status: COMPLETE — resolved 2026-12-11. Node.js 20.17.0 is the approved project
baseline; uv 0.13.14 is installed; compatible frontend pins are verified; and the
initial commit, push, and SET-002 implementation are authorized. Initial baseline
commit 804e2d3 was created and pushed to origin/main. AI-001 and AI-002
preservation remain PENDING and are tracked for completion before final delivery.

Scope authorized: Baseline inspection, safe configuration examples, local Git
initialization on main with the supplied origin, and documentation corrections.
Application implementation, project dependency installation, commits, pushes,
and SET-002 are not authorized.

Repository and documentation:

- All 11 required documents exist. The workspace contains documentation and two
  baseline configuration files; application code, tests, manifests, and lockfiles
  have not been created.
- Local Git is initialized on main with origin set to
  https://github.com/Amit-Saw/Passora.git. There are no commits or staged files.
- https://github.com/Amit-Saw/Passora is accessible and public. GitHub reports
  default branch main and size zero; git ls-remote succeeds with no advertised refs.
  Write access has not been tested.
- Effective Git author name and email are configured. The global default remains
  master; explicit local initialization selected main. core.autocrlf is true and
  credential.helper is manager. Global Git settings were not changed.
- The plan's task counts match its definitions: 32 P0 and 8 P1 tasks.
- A limited private-key/token-pattern scan found no matches in workspace files.
  Environment values inspected are placeholders. This is not a Git-history audit.

Latest verification (SET-001 follow-up):

| Tool | Observed result | Baseline assessment |
|---|---|---|
| Python / py | 3.12.6 | Matches Python 3.12 target |
| Node.js | 20.17.0 | Approved project baseline |
| npm | 10.8.2 | Available; used for engine-strict metadata resolution |
| uv | 0.13.14 | Installed in user scope; invoked through python -m uv |
| Docker CLI | 27.4.0 | Installed |
| Docker Compose | 2.31.0-desktop.2 | Installed |
| Docker engine | 27.4.0; OSType=linux; desktop-linux context; WSL2; overlay2 | Running and reachable |
| Git | 2.47.0.windows.1 | Available |

Python and py both execute successfully. Node.js 20.17.0 is the approved project
baseline. uv 0.13.14 is installed in user scope; its scripts directory is not on
PATH, so backend commands use python -m uv. Docker version and info both
successfully queried the Linux server. Database containers and application
dependencies were not started or installed during SET-001.

Engine-strict npm resolution with Node.js 20.17.0 succeeded for the pinned frontend
stack: Vite 6.4.6, Vitest 3.2.7, @vitejs/plugin-react 4.7.0, React and React DOM
19.3.1, TypeScript 5.9.3, Tailwind CSS 4.3.5, TanStack Query 5.108.7, React Hook
Form 7.93.0, Zod 4.6.7, MSW 2.15.0, ESLint 9.39.5, and Prettier 3.10.2. Pins are
recorded in ARCHITECTURE.md. Application and PostgreSQL integration are verified
during SET-002.

Approved decisions are recorded in their authoritative locations:

- ARCHITECTURE.md Sections 2 and 11: driver variant, synchronous routes,
  application factory, and separate authentication/business session boundary.
- DATABASE.md Sections 8–9 and TESTING.md Section 7.2: session settings,
  dedicated test database, committed fixtures, and explicit cleanup.
- API_CONTRACT.md Sections 4.3 and 20: booking quantity naming and canonical JWT
  setting names; ENGINEERING.md Sections 12 and 14: placeholder-only secret
  templates and approved local ports.
- AGENTS.md and prompts/INDEX.md: actual OpenCode tool and GPT-6 Astra model.
- EVT-003 and TESTING.md Section 9.2: admin listing acceptance and IT-M01–IT-M06.
- REQUIREMENTS.md Section 17 and TESTING.md Section 18: manual critical journeys
  are P0; automated E2E remains P1.
- Section 1 above: endpoint protection gates reviewed across the implementation sequence.

Remaining decisions stay in the existing authoritative approval queues: test
parallelism/timeouts, connection health/pool configuration, environment file loading
and layout, validation limits, lifecycle policies, optional admin filters,
ordering/error contracts, JWT claims/libraries and password parameters, and frontend
defaults. Resolve each before its affected task; do not treat unapproved proposals
as adopted merely because related foundation choices were approved.

Prepared changes:

- Expanded .gitignore for bytecode, build metadata, coverage variants, reports,
  logs, dumps, and local editor/OS artifacts.
- Updated the root .env.example with distinct development/test placeholders,
  approved JWT names and local ports, CORS_ALLOWED_ORIGINS, and the /api frontend base URL.
- Recorded observed tools and actual AI use in README.md.
- Registered this baseline session as AI-002 in prompts/INDEX.md.
- Added the owner's concise execution-efficiency and 150-word reporting rules to AGENTS.md.

Preservation and workflow:

- AI-001 planning export/share link is still missing; prompts/ contains only its index.
- AI-001 and AI-002 remain PENDING until their actual complete user-visible records
  are available. AI-002 includes the approval follow-up and updated report.
  Neither session is preserved or verified.
- OpenCode CLI is not on PATH; no usable export mechanism was verified through the
  available tools. Obtain an original export or preserve the complete available
  verbatim transcript, with permitted redactions and documented limitations.
- Behavioural work will use genuine executed RED/GREEN milestones and separate,
  authorized Conventional Commits. Refactor only when justified; preserve history
  through non-squashed integration. Every AI-assisted commit requires accurate
  co-author trailers with two empty lines before the trailer block.
- Keep one active task, record actual verification and commit references, use REVIEW
  only when implementation and verification are complete, and mark DONE only after
  human approval. This configuration/documentation audit does not require artificial TDD.

Resolution: Node.js 20.17.0 was approved as the project baseline; uv 0.13.14 was
installed in user scope; compatible frontend pins were verified; and the initial
commit, push, and SET-002 implementation were authorized. AI-001 and AI-002 remain
PENDING and must be preserved before final delivery. SET-001 verification claims
remain limited to the checks listed above; no application tests or quality-tool
runs were performed during SET-001.

Verification performed with Git and the installed Python standard library:

- PASS: main and the approved origin are configured; index and commit history are empty.
- PASS: All 11 required documentation files exist.
- PASS: Nine unique environment settings; valid CORS JSON and database URLs;
  distinct development/test credentials and databases; placeholder secrets only;
  the only VITE_ setting is the public API base URL.
- PASS: Real git check-ignore checks exclude 17 representative generated/secret paths
  and preserve 10 representative template, lockfile, test, migration, and transcript paths.
- PASS: All 268 task scenario references resolve; six admin listing scenarios are
  defined; the 40-task count and explicit dependency graph remain consistent and acyclic.
- PASS: Current/tracker statuses agree; AI-001 and AI-002 are PENDING, with zero
  preserved or verified sessions.
- PASS: Changed files have final newlines, no trailing whitespace, and no merge
  conflict markers. No application scaffolding was created.

Full proposed initial-commit review:

- All 13 intended files are untracked additions; ordinary git diff is empty because
  there is no HEAD or staged baseline. Reviewed the complete no-index new-file
  patch against /dev/null, with the review artifact stored outside the repository.
- The workspace contains exactly those 13 source/documentation files plus Git
  metadata. No actual environment files, generated dependencies, or unexpected files exist.
- Approved JWT names, ticket_count mappings, session boundaries, driver/composition,
  fixtures, ports, admin listing tests, protection gates, E2E priorities, and actual
  AI attribution are consistent. Remaining proposed defaults are explicitly identified.
- No suspected credentials were found in the checked private-key/token patterns;
  environment credentials are placeholders. This is a limited scan, not a guarantee.
- No merge conflicts or whitespace defects were found. Raw no-index checking
  initially treated existing Windows CRLF endings in ENGINEERING.md as trailing
  whitespace; a per-command cr-at-eol setting handled those endings while retaining
  ordinary whitespace checks. No repository/global Git setting was changed.
- Proposed initial commit contains the 11 required documents, .gitignore, and
  .env.example. Actual AI conversation records are not included because none are available.

The ad hoc reference checker initially failed to parse the existing scenario ID
formats and heading-based E2E definitions; its parser was corrected before the
successful reference check. Application tests were not involved.

### SET-002 — Backend Foundation

Priority: P0

Dependencies: SET-001.

Reference: ARCHITECTURE.md, DATABASE.md, TESTING.md.

Implementation:

- Initialize Python project and locked dependencies.
- Configure FastAPI application composition.
- Configure validated environment settings.
- Establish SQLAlchemy engine and session factory.
- Configure Alembic.
- Create development and test PostgreSQL environments.
- Configure Pytest and basic quality tools.
- Implement initial application smoke test.

Acceptance:

- Backend starts successfully.
- Development and test databases are isolated.
- Database connectivity is verified.
- Alembic and Pytest execute successfully.
- Configuration contains no embedded secrets.

Verification: Application startup, database connection, smoke test, linting.

#### Implementation progress — 2026-12-11

Status: DONE; human review accepted 2026-12-11 and development resumed.

TDD evidence:

- RED 24bbf98: foundation tests failed because app.core did not exist.
- GREEN e7058db: all 10 backend tests passed.

Environment and acceptance evidence:

- uv 0.13.14 locked 46 packages; backend/.venv was created locally and remains ignored.
- compose.yaml started PostgreSQL 17 development (5432) and disposable test (5433)
  services; both reported healthy. Direct queries confirmed databases passora and
  passora_test respectively.
- The integration test verifies test database connectivity and isolation from the
  development database.
- Alembic upgrade head and current succeed against the test database.
- Uvicorn served /openapi.json on port 8000 with title Passora API and version 0.1.0.
- Local .env credentials and backend/.venv are ignored; committed examples contain
  placeholders only.
- Quality checks: pytest 10 passed with one third-party deprecation warning; Ruff
  check and format check passed; mypy passed for app and tests.

### SET-003 — Initial CI Automation

Priority: P1

Dependencies: SET-002.

Implementation:

- Configure GitHub Actions for available backend checks.
- Add PostgreSQL service configuration.
- Establish initial linting and test execution.

Acceptance:

- Workflow executes successfully against implemented functionality.
- CI failures are visible and actionable.

This task may run after the P0 backend foundation or be consolidated into OPS-001 if time is limited.

#### Implementation progress — 2026-12-11

Status: DONE; verified by successful GitHub Actions run 48742091747 on 2026-12-11.

- Initial run 48741776682 failed because DATABASE_URL and TEST_DATABASE_URL both
  referenced passora_test, causing the isolation assertion to fail.
- Fixed the CI configuration to use a distinct passora_ci_dev development URL;
  the application test assertions were not weakened.
- Successful run verified test migrations, Ruff lint and formatting, mypy,
  10 passing tests, 99% statement coverage, and coverage artifact upload.
- Workflow URL: https://github.com/Amit-Saw/Passora/actions/runs/48742091747

## 7. Phase 2 — Authentication

### AUTH-001 — User Persistence and Registration

Priority: P0

Dependencies: SET-002.

Requirements: AUTH-01, AUTH-02, AUTH-04.

Tests: UT-A01, UT-A03, IT-A01, IT-A05, DB-01.

Implementation:

- Create user model and migration.
- Implement user repository.
- Implement registration service.
- Integrate Argon2id password hashing.
- Expose registration endpoint.

Acceptance:

- Valid registration persists one USER account.
- Password is securely hashed.
- Response excludes sensitive fields.
- User migration applies successfully.

#### Implementation progress — 2026-12-11

Status: DONE; human review accepted 2026-12-11 and CI run 48748466073 passed.

- Added the users ORM model and Alembic migration 02aa587bc3b1 with normalized
  email uniqueness, role and non-empty check constraints, and UTC timestamps.
- Added Argon2id password hashing, user repository, registration service, and
  POST /api/auth/register returning UserResponse.
- Covered UT-A01, UT-A03, IT-A01, IT-A05, and DB-01; the full suite has 17
  passing tests.
- Ruff check/format and mypy passed. The migration applied to development and
  test databases, and alembic check reported no pending schema changes.
- Full field validation, duplicate conflict responses, and privileged-field
  authorization tests remain in AUTH-002; unexpected fields are already rejected.

### AUTH-002 — Registration Validation

Priority: P0

Dependencies: AUTH-001.

Requirements: AUTH-02, AUTH-03, AUTH-09.

Tests: UT-A02, UT-A06, IT-A02–IT-A04, IT-A14, CT-12.

Implementation:

- Enforce approved field validation.
- Handle duplicate normalized emails.
- Reject client-supplied privileged fields.
- Normalize validation and conflict responses.

Acceptance:

- Invalid registration does not create records.
- Duplicate normalized identities are rejected.
- Public registration cannot create administrators.
- Concurrent duplicate registration persists at most one normalized identity.

#### Implementation progress — 2026-12-11

Status: DONE; human review accepted 2026-12-11.

- Enforced 15–128 character passwords without trimming, non-blank names, valid
  normalized emails, and rejection of privileged or unknown fields.
- Normalized request-validation errors into the standard VALIDATION_ERROR
  contract and duplicate emails into 409 EMAIL_ALREADY_EXISTS.
- Covered UT-A02, UT-A06, IT-A02–IT-A04, IT-A14, and CT-12; the full suite has
  38 passing tests.
- Concurrent duplicate registration is resolved by the uq_users_email
  constraint and translated into the conflict response after rollback.
- Ruff check/format and mypy passed; CI run 48749396472 succeeded.

### AUTH-003 — Login and JWT Issuance

Priority: P0

Dependencies: AUTH-002.

Requirements: AUTH-05, AUTH-06.

Tests: UT-A04, UT-A05, IT-A06–IT-A08.

Implementation:

- Implement credential verification.
- Implement JWT issuance and configuration.
- Expose login endpoint.
- Return safe authentication responses.

Acceptance:

- Valid credentials produce a usable access token.
- Invalid credentials return generic authentication errors.
- Token claims and expiration follow the approved contract.

#### Implementation progress — 2026-12-11

Status: DONE; human review accepted 2026-12-11.

- Added HS256 JWT issuance and verification with sub, iat, exp, iss, and aud
  claims, configured lifetime, and explicit algorithm allowlisting.
- Added credential verification that returns one generic INVALID_CREDENTIALS
  failure for unknown accounts and incorrect passwords.
- Exposed POST /api/auth/login returning TokenResponse with Cache-Control:
  no-store and WWW-Authenticate: Bearer on 401 responses.
- Covered UT-A04, UT-A05, and IT-A06–IT-A08; the full suite has 48 passing tests.
- Ruff check/format and mypy passed; CI run 48750201568 succeeded.

### AUTH-004 — Authentication and Authorization

Priority: P0

Dependencies: AUTH-003.

Requirements: AUTH-07, AUTH-08, AUTH-09.

Tests: IT-A09–IT-A13, IT-A15, DB-16.

Implementation:

- Implement current-principal resolution.
- Implement ADMIN authorization dependency.
- Implement current-user endpoint.
- Establish approved authentication session boundaries.
- Integrate centralized authentication error handling.

Acceptance:

- Missing, expired, and invalid tokens are rejected.
- Current roles are resolved from persistent user data.
- Ordinary users cannot access administrative operations.
- Authentication queries do not interfere with service-owned transactions.

#### Implementation progress — 2026-12-11

Status: DONE; human review accepted 2026-12-11.

- Added bearer authentication with standardized 401 responses for missing,
  invalid-signature, expired, and unsupported-algorithm tokens.
- Added immutable principal resolution from persistent user data and GET
  /api/auth/me; current roles are read from the database rather than token claims.
- Added require_admin enforcement returning 403 FORBIDDEN for USER accounts.
- Authentication lookup uses a short-lived session closed before the business
  operation, verified to leave the business session without an open transaction.
- Covered IT-A09–IT-A13, IT-A15, and DB-16; the full suite has 57 passing tests.
- Ruff check/format and mypy passed; CI run 48751752704 succeeded.

### AUTH-005 — Administrator Provisioning

Priority: P0

Dependencies: AUTH-004.

Requirements: AUTH-10.

Tests: IT-A16, IT-A17.

Implementation:

- Create secure administrator provisioning CLI.
- Reuse existing password hashing and validation.
- Handle duplicate identities.

Acceptance:

- Administrators can be provisioned without hardcoded credentials.
- Public registration remains restricted to USER accounts.

#### Implementation progress — 2026-12-11

Status: DONE; human review accepted 2026-12-11, including the Authentication Checkpoint.

- Added `python -m app.cli create-admin` with non-secret arguments and a password
  read from PASSORA_ADMIN_PASSWORD or a secure interactive prompt; no password
  argument is accepted.
- Provisioning reuses the registration validation and hashing rules, always
  assigns ADMIN, and rejects duplicate normalized emails with a safe message.
- Shared account persistence now handles duplicate identities consistently for
  registration and provisioning.
- Covered IT-A16 and IT-A17; public registration remains USER-only. The full
  suite has 63 passing tests.
- Ruff check/format and mypy passed; CI run 48753497481 succeeded.

### Authentication Checkpoint

Before proceeding:

- Authentication integration tests pass.
- User migration is verified.
- Security restrictions are demonstrated.
- Human review is complete.

## 8. Phase 3 — Event Management

### EVT-001 — Event Persistence and Creation

Priority: P0

Dependencies: AUTH-004, AUTH-005.

Requirements: EVT-01, INV-01.

Tests: IT-E01, IT-E07, IT-E08, DB-04–DB-06.

Implementation:

- Create event model and migration.
- Implement event repository.
- Implement event creation service and endpoint.
- Initialize event capacity and availability.

Acceptance:

- ADMIN can create valid events.
- Initial inventory is consistent.
- Free events and zero-capacity events are supported.

#### Implementation progress — 2026-12-11

Status: DONE; verified by tests and CI run 48756763120.

- Added the events ORM model and Alembic migration b9cc74df6487 with inventory,
  price, category, normalization, and uniqueness constraints.
- Added the event repository, creation service, and ADMIN-only POST /api/events;
  total_capacity and available_seats initialize from the supplied seats.
- Covered IT-E01, IT-E07, IT-E08, and DB-04–DB-06; the full suite has 69 tests.
- Ruff check/format and mypy passed; the migration applied to development and
  test databases.

### EVT-002 — Event Validation and Uniqueness

Priority: P0

Dependencies: EVT-001.

Requirements: EVT-01, MONEY-01, TIME-01.

Tests: UT-E01–UT-E03, IT-E02–IT-E06, DB-02, DB-08, DB-10, CT-11.

Implementation:

- Enforce normalized event-code uniqueness.
- Validate scheduling, category, price, and inventory.
- Handle database uniqueness conflicts.

Acceptance:

- Invalid events are rejected without partial persistence.
- Duplicate event codes produce consistent conflict responses.
- Concurrent duplicate event creation persists at most one normalized event code.

#### Implementation progress — 2026-12-11

Status: DONE; verified by tests and CI run 48760005021.

- Added future/aware start-time validation using the injectable UTC clock and a
  standardized 422 INVALID_EVENT_START response.
- Added normalized event-code uniqueness with 409 EVENT_CODE_ALREADY_EXISTS,
  including translation of the concurrent unique-constraint race.
- Validated finite non-negative prices within the maximum and two decimal
  places, strict non-negative integer capacity, supported categories, and
  non-blank text fields.
- Covered UT-E01–UT-E03, IT-E02–IT-E06, DB-02, DB-08, DB-10, and CT-11; the
  full suite has 98 passing tests.
- Ruff check/format and mypy passed.

### EVT-003 — Upcoming Events and Details

Priority: P0

Dependencies: EVT-002.

Requirements: EVT-02, EVT-04, EVT-06, AUTH-07, AUTH-09, UI-07.

Tests: IT-E09–IT-E15, IT-M01–IT-M06.

Implementation:

- Implement upcoming event retrieval.
- Implement event detail retrieval.
- Implement GET /api/admin/events using the supporting API contract.
- Apply approved visibility and ordering policies.

Acceptance:

- Upcoming events are returned correctly.
- Sold-out events remain visible.
- Started events are excluded from upcoming listings.
- Missing resources and empty collections are handled correctly.
- ADMIN listing includes upcoming, sold-out, and started non-archived events.
- Archived events are excluded; an empty admin listing returns 200 with [].
- Missing/invalid authentication is rejected and USER access is forbidden.
- Admin response follows EventResponse[] with deterministic ordering under the
  approved sorting policy. Optional filter/lifecycle parameters require contract approval.

Verify archival exclusion with persisted archived fixtures here, then repeat the
affected visibility checks against actual archival in EVT-006.

#### Implementation progress — 2026-12-11

Status: DONE; verified by tests and CI run 48764933651.

- Added authenticated GET /api/events returning upcoming non-archived events,
  authenticated GET /api/events/{id} with 404 EVENT_NOT_FOUND for unknown or
  archived events, and ADMIN-only GET /api/admin/events.
- Applied the approved start-time-ascending, UUID-ascending ordering to every
  listing, and excluded archived events from all normal retrieval.
- Covered IT-E09–IT-E15 and IT-M01–IT-M06; the full suite has 112 passing tests.
- Ruff check/format and mypy passed.

### EVT-004 — Search and Filtering

Priority: P0

Dependencies: EVT-003.

Requirements: EVT-03.

Tests: UT-E04, IT-S01–IT-S12.

Implementation:

- Implement parameterized search queries.
- Support approved filters and range validation.
- Preserve literal substring matching and deterministic ordering.

Acceptance:

- Individual and combined filters work correctly.
- Invalid ranges are rejected.
- Search input cannot alter query structure.

#### Implementation progress — 2026-12-11

Status: DONE; verified by tests and CI run 48766254992.

- Added authenticated GET /api/events/search with optional name, venue,
  category, date, and price filters combined using AND semantics, registered
  before the dynamic detail route.
- Search is limited to upcoming non-archived events and preserves the approved
  deterministic ordering; blank text filters are treated as absent.
- LIKE wildcard characters are escaped so user input remains a literal
  substring, and parameterized SQLAlchemy queries prevent SQL injection.
- Inverted date and price ranges return 422 INVALID_DATE_RANGE and
  INVALID_PRICE_RANGE.
- Covered UT-E04 and IT-S01–IT-S12; the full suite has 127 passing tests.
- Ruff check/format and mypy passed.

### EVT-005 — Event Metadata Updates

Priority: P0

Dependencies: EVT-004.

Requirements: EVT-05.

Tests: IT-E16–IT-E18, IT-E21, IT-E30.

Implementation:

- Implement event metadata update endpoint.
- Handle event-code uniqueness.
- Establish event-level locking.
- Validate scheduling changes.

Acceptance:

- Valid metadata changes persist atomically.
- Failed updates preserve existing event data.
- Updates follow approved event visibility restrictions.

This is an incremental milestone. Booking-dependent restrictions are completed in
INV-001–INV-002 and verified under contention in INV-004. Until the Section 1 gate
passes, the update endpoint is incomplete and cannot be integrated into main.

#### Implementation progress — 2026-12-11

Status: DONE for the EVT-005 milestone; booking-dependent completion remains in
INV-001–INV-004 as stated above. Verified by tests and CI run 48768913076.

- Added ADMIN-only PUT /api/events/{id} with row-level locking, atomic updates,
  normalized event-code uniqueness, and 409 EVENT_CODE_ALREADY_EXISTS.
- Archived events are unavailable (404 EVENT_NOT_FOUND); unchanged start
  timestamps do not trigger rescheduling checks.
- Rescheduling rejects past times (422 INVALID_EVENT_START) and events with
  allocated seats (409 EVENT_HAS_CONFIRMED_BOOKINGS); capacity increases return
  422 CAPACITY_INCREASE_NOT_ALLOWED and reductions below allocations return 409
  CAPACITY_BELOW_ALLOCATED_SEATS while preserving allocated seats.
- Covered IT-E16–IT-E18, IT-E21, and IT-E30; the full suite has 137 passing tests.
- Ruff check/format and mypy passed.

### EVT-006 — Basic Event Archival

Priority: P0

Dependencies: EVT-005.

Requirements: EVT-06.

Tests: IT-D01, IT-D03, IT-D07, IT-E11, IT-E15.

Implementation:

- Implement soft deletion.
- Exclude archived events from normal discovery.
- Prevent normal updates against archived events.

Acceptance:

- Eligible events can be archived.
- Archived records remain persisted.
- Archived events are excluded from normal customer access.

This is an incremental milestone. Confirmed-booking archival restrictions are
completed in INV-002 and verified under contention in INV-004. Until the Section 1
gate passes, the archival endpoint is incomplete and cannot be integrated into main.

#### Implementation progress — 2026-12-11

Status: DONE for the EVT-006 milestone; booking-dependent completion remains in
INV-002/INV-004 as stated above. Verified by tests and CI run 48770990805.

- Added ADMIN-only DELETE /api/events/{id} performing soft deletion with a row
  lock and a 204 response without a body.
- Upcoming events with allocated seats are rejected with 409
  EVENT_HAS_CONFIRMED_BOOKINGS; started events remain archivable. Repeated
  deletion returns 404 EVENT_NOT_FOUND without further mutation.
- Archived events stay persisted and are excluded from discovery, details, and
  the admin listing, and normal updates remain unavailable.
- Covered IT-D01, IT-D03, IT-D07, IT-E11, and IT-E15; the full suite has 142
  passing tests.
- Ruff check/format and mypy passed.

### Event Management Checkpoint

Before proceeding:

- Event creation and read operations pass their applicable gates.
- Update and archival milestones operate on the feature/integration branch.
- Event migration and validation tests pass.
- Open update/archival protection gates are tracked; this checkpoint authorizes
  neither endpoint completion nor main-branch integration of those mutations.
- Human review is complete.

## 9. Phase 4 — Booking and Cancellation

### BOOK-001 — Atomic Booking Creation

Priority: P0

Dependencies: EVT-006.

Requirements: BOOK-01, BOOK-02, INV-01, MONEY-01, TIME-01.

Tests: UT-B01–UT-B04, IT-B01–IT-B10, IT-B12, IT-B17, DB-03, DB-07, DB-09.

Implementation:

- Create booking model and migration.
- Implement booking repository.
- Implement service-owned booking transaction.
- Acquire event row lock.
- Derive ownership from the authenticated principal and reject client overrides.
- Validate strict quantity, availability, archival, and event-start eligibility
  against current locked state before any inventory mutation.
- Capture price snapshots and deduct inventory.
- Exercise the booking endpoint on the feature/integration branch.

Acceptance:

- Successful booking creates one confirmed reservation.
- Inventory deduction and booking persistence commit together.
- Historical unit and total prices are correct.
- Invalid ownership/input and ineligible bookings cannot mutate inventory.

Endpoint completion and main integration additionally require BOOK-002 and the
concurrency/integrity verification in the Section 1 gate.

#### Implementation progress — 2026-12-11

Status: DONE for the BOOK-001 milestone; endpoint completion remains gated by
BOOK-002 and the Section 1 concurrency/integrity verification. Verified by tests
and CI run 48774470667.

- Added the bookings ORM model and migration 03f007e38f11 with both foreign keys,
  query indexes, and quantity, price, total, status, and cancellation constraints.
- Added POST /api/events/{id}/book with an event row lock, principal-derived
  ownership, locked-state eligibility checks, exact Decimal price snapshots,
  inventory deduction, and one atomic commit.
- Covered UT-B01–UT-B04, IT-B01–IT-B10, IT-B12, IT-B17, DB-03, DB-07, and DB-09;
  the full suite has 179 passing tests.
- Section 1 gate: event update/archival booking-dependent protections remain
  deferred to INV-001–INV-002/INV-004, and booking creation completion remains
  pending BOOK-002 and INV-003–INV-004. This milestone does not close those gates.
- Ruff check/format and mypy passed.

### BOOK-002 — Booking Validation and Failure Handling

Priority: P0

Dependencies: BOOK-001.

Requirements: BOOK-01, BOOK-04, TIME-01.

Tests: UT-B01–UT-B03, UT-B05, IT-B05–IT-B10, IT-B13–IT-B17, IT-D05.

Implementation:

- Extend the BOOK-001 validation tests with remaining edge and failure paths.
- Handle insufficient inventory and monetary overflow.
- Verify transaction rollback.

Acceptance:

- Invalid bookings create no records.
- Failed operations leave inventory unchanged.
- Exact event-start boundaries are enforced.

#### Implementation progress — 2026-12-11

Status: DONE for the BOOK-002 milestone; endpoint completion remains gated by the
Section 1 concurrency/integrity verification. Verified by tests and CI run
48777221680.

- Extended failure-path coverage with a flushed-then-failed commit proving that
  booking persistence and inventory deduction roll back together.
- Verified monetary overflow returns 422 BOOKING_VALUE_LIMIT_EXCEEDED without
  inventory or booking changes, exact Decimal totals, archived-event rejection,
  and the remaining quantity/start-boundary paths from UT-B01–UT-B05 and
  IT-B05–IT-B17, IT-D05.
- The full suite has 190 passing tests; Ruff check/format and mypy passed.

### BOOK-003 — Personal Booking History

Priority: P0

Dependencies: BOOK-002.

Requirements: BOOK-03, CANCEL-01, MONEY-01.

Tests: IT-B11, IT-B12, IT-C01–IT-C04, IT-E22.

Implementation:

- Implement personal booking history endpoint.
- Support multiple independent bookings.
- Retrieve associated event information efficiently.
- Preserve historical price snapshots.

Acceptance:

- Users see only their own bookings.
- Multiple bookings remain independent.
- Event price changes do not modify historical booking values.
- Archived event history remains accessible.

#### Implementation progress — 2026-12-11

Status: DONE for the BOOK-003 milestone. Verified by tests and CI run
48777221680.

- Added authenticated GET /api/bookings/me using the principal identity and a
  single joined query returning each booking with its event summary.
- Results include confirmed and cancelled bookings for archived events, ordered
  by booking timestamp descending with UUID tie-breaking.
- Covered IT-B11, IT-B12, IT-C01–IT-C04, and IT-E22; historical price snapshots
  remain unchanged after an event price update.
- The full suite has 190 passing tests; Ruff check/format and mypy passed.

### BOOK-004 — Atomic Cancellation

Priority: P0

Dependencies: BOOK-003.

Requirements: CANCEL-02, CANCEL-03, CANCEL-04, CANCEL-05, TIME-01.

Tests: UT-C01–UT-C04, UT-T01, IT-C05–IT-C13, IT-C15, DB-11.

Implementation:

- Implement cancellation service and endpoint.
- Follow event-before-booking lock ordering.
- Enforce owner-only access, including ADMIN, and revalidate ownership, CONFIRMED
  status, and future event start after acquiring locks.
- Update booking status and cancellation timestamp.
- Restore original ticket quantity.

Acceptance:

- Eligible cancellation restores inventory exactly once.
- Booking history and pricing remain preserved.
- Cancellation and inventory restoration commit atomically.
- Unauthorized, repeated, missing, and late cancellation attempts do not mutate state.

Endpoint completion and main integration additionally require BOOK-005 and the
concurrency/integrity verification in the Section 1 gate.

#### Implementation progress — 2026-12-11

Status: DONE for the BOOK-004 milestone; endpoint completion remains gated by
BOOK-005 and the Section 1 concurrency/integrity verification. Verified by tests
and CI run 48778929235.

- Added POST /api/bookings/{id}/cancel with pre-lock ownership rejection,
  event-then-booking lock ordering, and post-lock revalidation of ownership,
  CONFIRMED status, and future event start.
- Cancellation updates status and timestamp, restores the original ticket
  quantity to availability, preserves capacity and price snapshots, and commits
  atomically.
- Covered UT-C01–UT-C04, UT-T01, IT-C05–IT-C13, IT-C15, and DB-11; the full
  suite has 208 passing tests.
- ADMIN callers cannot bypass ownership. Ruff check/format and mypy passed.

### BOOK-005 — Cancellation Failure-Path Verification

Priority: P0

Dependencies: BOOK-004.

Requirements: CANCEL-02, CANCEL-04, TIME-01.

Tests: UT-C01–UT-C03, UT-T01, IT-C08–IT-C14.

Implementation:

- Extend BOOK-004 ownership, status, missing-resource, and time-boundary regression coverage.
- Inject persistence failures and verify cancellation/inventory rollback.
- Correct any discovered defects through genuine TDD.

Acceptance:

- Unauthorized cancellation is rejected.
- ADMIN cannot bypass booking ownership.
- Invalid cancellation causes no persistent changes.

#### Implementation progress — 2026-12-11

Status: DONE; verified by tests and CI run 48780090055.

- Added a flushed-then-failed commit test proving cancellation status,
  cancellation timestamp, and restored inventory roll back together.
- Regression coverage for ownership, ADMIN bypass, repeated cancellation,
  unknown bookings, exact-start boundaries, and one-booking independence comes
  from UT-C01–UT-C04, UT-T01, and IT-C08–IT-C15.
- No defects were discovered; the full suite has 209 passing tests.
- Ruff check/format and mypy passed.

### Booking Checkpoint

Before proceeding:

- Booking and cancellation workflows operate through actual APIs.
- Personal booking history is correct.
- Historical prices remain immutable.
- Transaction rollback is verified.
- Inventory-sensitive endpoint completion and main integration remain pending
  until the Section 1 concurrency and administrative protection gates pass.
- Human review is complete.

Conditionally approved by the human on 2026-12-11 based on reported
verification. At that stage, final booking approval remained gated by
INV-003–INV-004.

Status: DONE. The human granted final Booking Checkpoint approval on
2026-12-11 after INV-003–INV-004 and the backend readiness audit. Booking and
cancellation protections were merged into main by merge commit `8bb5bf3`;
main CI run 48794444520 passed.

## 10. Phase 5 — Inventory and Concurrency

### INV-001 — Administrative Inventory Management

Priority: P0

Dependencies: BOOK-005.

Requirements: INV-01, INV-03, INV-04, EVT-05.

Tests: UT-E07, UT-E08, IT-E23–IT-E29, IT-D06.

Implementation:

- Implement add-seats endpoint.
- Complete capacity-reduction behaviour.
- Enforce approved capacity and overflow limits.
- Reject direct availability manipulation.

Acceptance:

- Seat addition increases capacity and availability equally.
- Capacity reduction never invalidates confirmed bookings.
- Archived events cannot receive additional seats.

#### Implementation progress — 2026-12-11

Status: DONE as an incremental milestone; the Section 1 event/capacity endpoint
gate remains open through INV-002 and INV-004. CI run 48782491336 passed on
`feature/inventory-gates`; no main integration is proposed yet.

- Human approved the proposed 1,000,000-ticket maximum. The request boundary
  and versioned database constraint enforce it.
- ADMIN add-seats locks the active event, validates the resulting capacity,
  increases capacity and availability together, and commits atomically.
- Verified archived/unknown events, strict positive quantities, ADMIN access,
  failed-commit rollback, direct-availability rejection, valid and invalid
  reductions, and an actual confirmed-booking capacity boundary.
- 227 backend tests pass; Ruff and mypy pass.

### INV-002 — Booking-Aware Event Restrictions

Priority: P0

Dependencies: INV-001.

Requirements: EVT-05, EVT-06.

Tests: UT-E05, UT-E06, IT-E19–IT-E21, IT-D02, IT-D04.

Implementation:

- Enforce confirmed-booking rescheduling restrictions.
- Enforce booking-aware archival restrictions.
- Verify historical booking preservation.
- Complete applicable event lifecycle validation.

Acceptance:

- Upcoming events with confirmed bookings cannot be archived.
- Confirmed bookings prevent prohibited rescheduling.
- Cancelled bookings do not unnecessarily restrict valid operations.

#### Implementation progress — 2026-12-11

Status: DONE as an incremental verification milestone; Section 1 event lifecycle
endpoint completion remains gated by INV-004.

- Real API booking/cancellation tests verify confirmed-booking rescheduling
  and archival restrictions, unchanged-start metadata updates, and valid
  rescheduling and archival after cancellation.
- Archived history retains cancelled booking status and historical prices;
  failed operations leave confirmed bookings and inventory unchanged.
- No corrective implementation was necessary. 230 backend tests pass; Ruff
  check/format and mypy pass.

### INV-003 — Concurrent Booking and Cancellation

Priority: P0

Dependencies: INV-002.

Requirements: BOOK-01, BOOK-02, CANCEL-03, INV-01.

Tests: CT-01–CT-05, CT-13, CT-14.

Implementation:

- Extend shared independent-session concurrency fixtures introduced for duplicate-creation races.
- Verify simultaneous reservations.
- Verify simultaneous cancellations.
- Verify lock-wait time boundaries.

Acceptance:

- Inventory cannot be oversold.
- Cancellation cannot restore seats twice.
- Competing operations preserve committed inventory consistency.

Concurrency tests should be introduced before any required corrective implementation.

#### Implementation progress — 2026-12-11

Status: DONE as an incremental verification milestone; booking/cancellation
endpoint completion remains gated by INV-004.

- Independent PostgreSQL sessions and synchronized event-lock attempts cover
  CT-01–CT-05, including final-seat, over-capacity, double cancellation, and
  booking-vs-cancellation outcomes.
- CT-13–CT-14 hold the event lock across the start boundary and verify that
  both booking and cancellation reject after acquiring it.
- The cross-table allocation query matches final inventory in each test.
  No corrective implementation was required. 237 backend tests pass; Ruff
  and mypy pass.

### INV-004 — Administrative Races and Integrity Audit

Priority: P0

Dependencies: INV-003.

Requirements: EVT-05, EVT-06, INV-01, BOOK-04, CANCEL-04.

Tests: CT-06–CT-12, CT-15, DB-12–DB-16.

Implementation:

- Verify booking races against administrative operations.
- Verify duplicate identity and event creation races.
- Complete persistence rollback scenarios.
- Execute database inventory consistency checks.
- Resolve identified defects through TDD.

Acceptance:

- All applicable P0 concurrency scenarios pass.
- Inventory consistency query returns zero inconsistent events.
- No unresolved critical data-integrity defect exists.

#### Implementation progress — 2026-12-11

Status: DONE as a verification milestone on `feature/inventory-gates`;
CI run 48785035053 succeeded. Final booking approval and main integration
remain subject to human review and explicit merge approval.

- CT-06–CT-10 serialize booking with add-seats, capacity reduction,
  archival, rescheduling, and price changes using independent PostgreSQL
  sessions and synchronized row-lock acquisition.
- CT-11–CT-12 are covered by the existing duplicate event-code and email
  registration race tests. CT-15 verifies rollback of a flushed booking
  during a competing seat addition.
- DB-12 verifies physical deletion restrictions; DB-13 runs migrations in
  CI's fresh database; DB-14 verifies history across application restart;
  DB-15's cross-table audit returned zero inconsistent events after actual
  booking, seat addition, and cancellation; DB-16 is covered by existing
  authentication transaction-boundary tests.
- A RED test exposed stale preloaded event state in administrative sessions
  after a competing booking. `get_active_by_id_for_update` now refreshes the
  identity map under the event lock, preventing over-restoration, invalid
  reduction, and archival with confirmed bookings.
- 249 backend tests pass locally and in CI; CI reports 98% app coverage.
  Thirteen concurrency cases passed five repeated local runs. Ruff
  check/format and mypy pass.

### Backend Completion Gate

Do not begin full frontend integration until:

- All mandatory backend endpoints operate.
- Supporting frontend-required endpoints are available.
- Authentication and role restrictions pass verification.
- Booking and cancellation transactions are atomic.
- P0 concurrency tests pass.
- API schemas and OpenAPI documentation are aligned.
- Backend coverage is measured.
- Human approval is obtained.

Verify all Section 1 endpoint protection gates, including the EVT-003 admin listing
criteria and tests. Only then may the affected backend endpoints be declared
complete and proposed for main integration; merging still requires explicit approval.

#### P0 backend readiness audit — 2026-12-11

Technical result: PASS on `feature/inventory-gates`. Release/frontend gate:
FAIL pending human approval and explicit main integration. No frontend work
has begun. CI run 48791751442 passed on `dae72fd`.

| Scope | Result | Evidence |
|---|---|---|
| AUTH-01–AUTH-10 | PASS | Argon2id, normalized uniqueness, JWT signature/algorithm/expiry/issuer/audience, current database role, CLI provisioning, registration and role/race tests. Unknown-account login performs an equivalent password check. AUTH-11–AUTH-12 are frontend-only. |
| EVT-01–EVT-06 | PASS | ADMIN-only creation/update/archival, protected customer/admin reads, literal search, approved validation, historical soft deletion, and event locks; admin listing IT-M01–IT-M06. Archived/started boundaries and post-lock archival timing verified. |
| BOOK-01–BOOK-04; CANCEL-01–CANCEL-05 | PASS | Strict ticket validation, backend monetary snapshots, owner-only history and cancellation, post-lock eligibility, atomic rollback and historical records; booking/cancellation API and concurrency tests. |
| INV-01–INV-04; CT-01–CT-15; DB-01–DB-16 | PASS | Shared event locks, approved capacity ceiling, exactly-once restoration, independent PostgreSQL sessions, rollback tests and zero inconsistent events in the cross-table audit. |
| API/config/security | PASS | All 14 P0/supporting routes appear in OpenAPI with standard error schemas; safe 404/405/500/503 responses, retryable lock-timeout 503, explicit bearer-only CORS, no tracked live secrets, and production wildcard/placeholder guards. |
| Schema/migrations/checks | PASS | Development and test databases at Alembic head `4da93cb784a0`; `alembic check` reports no drift for both. Human-approved additive development upgrade applied after verifying zero over-limit rows. 278 tests, Ruff, mypy, 98% coverage and CI pass. |

TDD corrections made during the audit: normalized length checks for email
and event code; CORS and standard/runtime/OpenAPI errors; archival clock
evaluation after locking; metadata-based SQLSTATE uniqueness handling;
retryable database errors; production CORS guard; and equalized unknown
account password verification. RED failures and GREEN commits are preserved.

Nonblocking integration/test risks: several older event/cancellation fixtures
seed synthetic inventory without matching bookings, while newer API and
cross-table audit tests use real reservations. Some exact-start HTTP tests
depend on wall-clock timing, supplemented by deterministic unit and lock-wait
tests. Discovery, admin listing and personal history currently return
unpaginated collections; load/performance verification is not part of this
P0 gate. Rate limiting and booking idempotency remain approved P1 work.
The proposed restriction on changing started-event inventory has not been
approved; do not silently add it.

At the time of this audit, human review, conversation preservation, and merge
approval remained outstanding. Approval and main integration are recorded
below; conversation preservation is still pending.

#### Approved backend integration — 2026-12-11

Backend Completion Gate status: DONE. The human approved the Backend Readiness
and Booking Checkpoints and explicitly authorized a merge commit. Section 1
endpoint gates (authentication, event creation/discovery/admin listing,
updates/archival/capacity, booking, history, and cancellation) are satisfied
by the P0 audit and INV-001–INV-004 verification. `feature/inventory-gates`
was merged into main as `8bb5bf3`, preserving RED/GREEN history. Main CI run
48794444520 passed: 278 tests, Ruff, mypy, migrations and 98% app coverage.

The preceding audit's pending-approval text records its earlier state;
this approval supersedes it. Complete conversation preservation remains an
AI-governance follow-up, not a claim that it was verified. UI-001 remains TODO
until separately authorized.

## 11. Phase 6 — Customer Frontend

### UI-001 — Frontend Foundation

Priority: P0

Dependencies: Backend completion gate.

Requirements: UI-08, UI-09, UI-10.

Reference: FRONTEND.md, ARCHITECTURE.md.

Implementation:

- Initialize React, TypeScript, Vite, and Tailwind.
- Configure approved routing and UI dependencies.
- Establish design tokens and application layouts.
- Implement shared API client.
- Configure TanStack Query and authentication providers.
- Configure Vitest and MSW.

Acceptance:

- Frontend starts and builds successfully.
- Shared layout and design system are established.
- API connectivity and error handling are verified.
- Initial frontend smoke tests pass.

Status: DONE — verified 2026-12-11. React 19.3.1, TypeScript 5.9.3, Vite
6.4.6, Tailwind CSS 4.3.5, TanStack Query 5.108.7, React Router 7.18.5,
Vitest 3.2.7, MSW 2.15.0, ESLint 9.39.5, and Prettier 3.10.2 are installed
from a committed lockfile. The foundation includes semantic design tokens,
responsive customer layout, landing and not-found routes, shared UI
primitives, a typed API client with contract error mapping, query provider,
and in-memory authentication context. No production mock data or
unapproved business workflows were added.

Verification: 6 frontend tests pass, 80.18% statement coverage, ESLint,
Prettier, TypeScript, and production build pass. Production dependencies
report zero vulnerabilities. CI now includes the frontend quality gates.
CI run 48798804375 passed on `7935ed7`, with both frontend and backend jobs
successful. The UI-001 implementation is ready for human review before UI-002.

#### UI-001 development dependency security review — 2026-12-11

Status: APPROVED — no critical exploitable production or development risk
remains. `npm audit` reports 13 development-only advisories: 2 critical labels
and 11 moderate advisories. Production dependencies report zero
vulnerabilities. No `npm audit fix --force` command or major dependency
upgrade was used.

| Advisory group | Installed package chain | Severity | Risk assessment | Compatible remediation |
|---|---|---|---|---|
| Tinypool prototype-pollution RCE | `vitest@3.2.7` -> `tinypool@1.1.1` | Critical label | Not exploitable in this project: tests run locally/CI with fixed configuration, no external worker-options input, and no exposed Vitest server. | Deferred major upgrade to `vitest@4.1.12` or later. |
| Vitest mocker traversal/code injection | `vitest@3.2.7` -> `@vitest/mocker@3.2.7` | Critical label / moderate advisories | Not remotely reachable: CI uses `vitest run`, jsdom, and MSW Node handlers; no browser/UI test server or unauthenticated mock endpoint is exposed. | Deferred paired upgrade to `vitest@4.1.12` and `@vitest/coverage-v8@4.1.12` or later. |
| Coverage dependency chain | `@vitest/coverage-v8@3.2.7` -> `test-exclude@7.0.2` -> `glob@10.5.0` / `minimatch` | Moderate | Development/CI-only. Coverage patterns are repository-controlled and do not accept external glob input. | Deferred with the Vitest/Coverage-v8 major upgrade; npm currently recommends `@vitest/coverage-v8@5.1.2`. |
| TypeScript ESLint dependency chain | `typescript-eslint@8.46.4` -> parser/plugin/type-utils/typescript-estree -> `minimatch@9.0.9` | Moderate | Development/CI-only. ESLint processes repository-owned source files; no network-facing parser service exists. | Compatible non-breaking upgrade to `typescript-eslint@8.75.0` is available and tracked for later remediation. |

The 13 findings comprise:

- 2 critical labels: `tinypool` and `vitest`.
- 11 moderate advisories: `@vitest/mocker`, `@vitest/coverage-v8`,
  `test-exclude`, `glob`, three `minimatch` installations, `typescript-eslint`,
  `@typescript-eslint/eslint-plugin`, `@typescript-eslint/parser`,
  `@typescript-eslint/type-utils`, `@typescript-eslint/typescript-estree`,
  and `@typescript-eslint/utils`.

Exploitability conclusion: the critical Tinypool and Vitest advisories require
attacker-controlled worker or mock-server inputs that the project does not
expose. The moderate advisories are confined to local/CI tooling and
repository-controlled file patterns. The production bundle and runtime API
surface are unaffected. Dependency remediation remains deferred because the
compatible Vitest fixes require a major upgrade; it will be handled in a later
approved task after regression validation.

### UI-002 — Authentication Interface

Priority: P0

Dependencies: UI-001.

Requirements: UI-01, AUTH-11, AUTH-12.

Tests: FE-A01–FE-A12.

Implementation:

- Implement login and registration pages.
- Implement protected routes.
- Implement role-aware navigation.
- Implement session expiration and logout.
- Establish basic landing page.

Acceptance:

- Users can register and authenticate through the real backend.
- Protected routes enforce expected navigation behaviour.
- Logout clears sensitive application state.

Status: DONE — verified and approved 2026-12-11.
Login, registration, protected routes, role-aware navigation, logout,
session expiry, 401 handling, safe intended destinations, and server
validation-field mapping are implemented through the real API contract.
No tokens or user-sensitive query data are persisted in browser storage.

Verification: 19 frontend tests pass, 93.84% statement coverage, ESLint,
Prettier, TypeScript, production build, and production dependency audit pass.
The UI-002 test-first history includes a genuine RED test for server
validation-field mapping and the corresponding GREEN implementation.
CI run 48828263759 passed on `e30bcd9`, with both frontend and backend jobs
successful. The public-auth 401 regression was verified by a genuine RED/
GREEN cycle. Human review is complete.

### UI-003 — Event Discovery Interface

Priority: P0

Dependencies: UI-002.

Requirements: UI-02, UI-08, UI-09.

Tests: FE-E01–FE-E09.

Implementation:

- Implement event cards and discovery layout.
- Implement search and filters.
- Integrate actual discovery endpoints.
- Implement loading, empty, and error states.

Acceptance:

- Upcoming events render from backend data.
- Filters produce correct results.
- Discovery remains usable across supported viewports.

Status: DONE — verified and approved 2026-12-11.
Authenticated discovery now uses the approved event APIs, URL-backed search
and filters, exact INR formatting, responsive event cards, sold-out states,
loading/error/empty states, and retry behavior. No mock event data or
unapproved discovery features are present.

Verification: 28 frontend tests pass, 93.84% statement coverage, ESLint,
Prettier, TypeScript, production build, and production dependency audit pass.
CI run 48830186933 passed on `8ed76d0`, with both frontend and backend jobs
successful. The UI-003 test-first history includes nine discovery behavior
tests and the corresponding implementation. Human review is complete.

### UI-004 — Event Details and Reservation

Priority: P0

Dependencies: UI-003.

Requirements: UI-03, UI-04, UI-08.

Tests: FE-B01–FE-B10.

Implementation:

- Implement event details.
- Implement ticket quantity selector.
- Implement booking summary.
- Integrate reservation mutation.
- Implement booking confirmation page.

Acceptance:

- Valid reservations complete successfully.
- Invalid and unavailable operations receive meaningful feedback.
- Confirmation reflects actual persisted booking information.

Status: DONE — verified and approved 2026-12-11.
Event details now load through the approved API, quantity controls enforce
availability, exact INR totals use integer cents, and successful bookings
navigate to a confirmation derived from the persisted response. Sold-out,
started, pending, inventory-conflict, validation, and network-failure states
are handled without fabricated booking data.

Verification: 38 frontend tests pass, 93.56% statement coverage, ESLint,
Prettier, TypeScript, production build, and production dependency audit pass.
CI run 48833433003 passed on `43d8ffb`, with both frontend and backend jobs
successful. Main CI run 48833792069 passed on `b695266`. The UI-004 test-first
history includes ten reservation behavior tests and the corresponding
implementation. Human review is complete.

### UI-005 — Personal Bookings and Cancellation

Priority: P0

Dependencies: UI-004.

Requirements: UI-05, UI-06.

Tests: FE-B11–FE-B17.

Implementation:

- Implement personal booking history.
- Implement booking lifecycle tabs.
- Implement cancellation confirmation.
- Integrate cancellation mutation and cache invalidation.

Acceptance:

- Booking history displays correct historical information.
- Eligible cancellations work.
- Affected booking and event data refresh correctly.

Status: DONE — verified and approved 2026-12-11.
Personal history now uses the real booking API, applies upcoming/past/cancelled
classification, preserves historical prices, and provides accessible
cancellation confirmation with cache refresh and failure-state preservation.

Verification: 45 frontend tests pass, 93.55% statement coverage, ESLint,
Prettier, TypeScript, production build, and production dependency audit pass.
CI run 48837576627 passed on `7356136`, with both frontend and backend jobs
successful. The UI-005 test-first history includes seven history/cancellation
scenarios. Human review is complete.

## 12. Phase 7 — Administrative Frontend

### UI-006 — Event Management and Forms

Priority: P0

Dependencies: UI-002, INV-004.

Requirements: UI-07, UI-08, UI-09.

Tests: FE-M01–FE-M06.

Implementation:

- Implement administrative layout.
- Implement event management listing.
- Implement create and edit event forms.
- Integrate approved event update contracts.

Acceptance:

- Administrators can create and edit events.
- Form validation and server conflicts are handled.
- Ordinary users cannot access administrative pages.

Status: DONE — verified and approved 2026-12-11.
Administrators now have a responsive management layout, real event listing,
shared create/edit forms, local timezone conversion, approved update payloads,
validation, and capacity-conflict handling. No available-seat field is
exposed as an independent update.

Verification: 51 frontend tests pass, 93.54% statement coverage, ESLint,
Prettier, TypeScript, production build, and production dependency audit pass.
CI run 48842170326 passed on `c7e5cf5`, with both frontend and backend jobs
successful. The UI-006 test-first history includes six management/form
scenarios. Human review is complete.

### UI-007 — Administrative Inventory and Archival

Priority: P0

Dependencies: UI-006.

Requirements: UI-07, UI-08.

Tests: FE-M07–FE-M11.

Implementation:

- Implement add-seats dialog.
- Implement capacity-management controls.
- Implement event deletion confirmation.
- Refresh affected discovery and management queries.

Acceptance:

- Administrators can manage inventory through approved operations.
- Eligible archival works.
- Failed mutations preserve accurate interface state.

Status: DONE — verified and approved 2026-12-11.
Administrators can add positive inventory quantities with projected totals,
refresh affected event data, confirm archival, and preserve records after
failed deletion. No bulk actions or unapproved inventory changes are present.

Verification: 56 frontend tests pass, 93.40% statement coverage, ESLint,
Prettier, TypeScript, production build, and production dependency audit pass.
CI run 48843576687 passed on `3e751d4`, with both frontend and backend jobs
successful. Main CI run 48843993790 passed on `ee5e70f`. The UI-007 test-first
history includes five inventory/archival scenarios. Human review is complete.

### Frontend Completion Gate

Before proceeding:

- Customer and administrative workflows operate end-to-end.
- Frontend uses actual backend APIs.
- No production mock data remains.
- Loading, empty, error, and conflict states are implemented.
- Responsive and keyboard interaction checks are completed.
- Frontend tests, type checks, linting, and build pass.
- Human review is complete.

Status: DONE — approved 2026-12-12 by the human developer based on the recorded
browser verification and passing CI. TDD history was preserved and merged into
`main` with merge commit `c3c63e8`; main CI
[48865657773](https://github.com/Amit-Saw/Passora/actions/runs/48865657773)
passed both backend and frontend jobs. Customer and administrative workflows
use real API contracts and include loading, empty, error, and conflict states.
Two browser-confirmed defects were fixed test-first.

Retained limitations (accepted for the gate, not resolved): viewports were
emulated rather than checked on physical devices; no screen-reader testing has
been performed; local QA data remains in the development database (two users,
one admin, one archived event, one cancelled booking); the automated Playwright
E2E suite is P1 and not present; Pexels image rights still need human review.

Browser verification (2026-12-12): exact 375/768/1024/1440px
viewports were emulated through headless Chrome DevTools Protocol against the
running local frontend (`localhost:5173`) and backend (`localhost:8000`),
because the in-app browser viewport is fixed at 481px. Checked routes:
`/login`, `/register`, `/events`, `/events/:id`, `/my-bookings`,
`/admin/events`, `/admin/events/new`, `/admin/events/:id/edit`, and
`/bookings/confirmation/:id`. After the fixes below, the document width never
exceeded the viewport at any checked route and width; long admin tables use
their intended horizontal scroll container. Customer journey exercised:
registration, failed login (`Invalid email or password` alert), login,
60-event discovery, name search (1 result), category filter with empty state
and Clear filters, event details, ticket quantity 1→2 with updated total,
reservation, confirmation, My bookings, cancel dialog, and cancellation to the
Cancelled tab and empty Upcoming state. Admin journey exercised: login,
create-event validation errors, event creation, add-seats dialog (capacity
2→4 with projected totals), price edit (₹99→₹105), and event archival.
Loading states were observed on discovery, details, bookings and admin lists,
and pending submit buttons (Creating…, Logging in…, Reserving…, Saving…,
Adding…). No browser console errors were recorded in these flows. At the
in-app browser's fixed 481px viewport, login and registration had no
horizontal overflow, Tab focus was visible, and the mobile navigation opened
and closed using the keyboard.

Defects found and fixed test-first on `feature/frontend-completion-gate`:
1. Dialog focus management: opening a confirmation dialog left focus on the
   trigger behind it. RED `239d349` (test) → GREEN `a634eea` (fix): focus moves
   to the close control, Tab/Shift+Tab wrap inside the dialog, Escape closes,
   and focus returns to the opener.
2. Admin horizontal overflow at 375px: the admin navigation row forced a
   479px document width. RED `e44d12f` (test) → GREEN `7902d2e` (fix):
   `flex-wrap` on narrow screens, column layout retained at `lg`.

Verification after fixes: 63 frontend tests pass (9 files), ESLint,
TypeScript, Prettier on changed files, and the production build pass. A
login-page Lighthouse audit scored accessibility 100 and best practices 100;
SEO 80 (robots.txt warning) was not optimized, per instruction.
Feature-branch CI [48863812815](https://github.com/Amit-Saw/Passora/actions/runs/48863812815)
passed on `7902d2e`, with both the backend and frontend jobs successful.

Remaining limitations: human review is not complete; viewports were emulated
rather than checked on physical devices; no screen-reader session was run;
the automated Playwright E2E suite is P1 and not present; the Past bookings
tab, booking-retrieval error state, and conflict states were verified by
component tests but not exercised with live data in the browser; a
confirmation deep link checked after cancellation correctly showed
“Booking unavailable”; Pexels image rights still need human review. Browser
test data was created in the local development database (two users, one admin,
one archived event, one cancelled booking) and was not deleted, because
destructive cleanup needs approval. The four TDD commits are pushed to
`feature/frontend-completion-gate`; this documentation update records them.
No merge into `main` has been performed; the gate awaits final human approval.

### DEMO-001 — Fictional Demo Catalogue

Status: DONE — human-approved category-level imagery; integrated into `main`,
verified in main CI, and opt-in local development seed confirmed idempotent.
Source: `docs/passora-demo-events.json` and
`docs/PASSORA_DEMO_INTEGRATION_PROMPT.md` (user-provided, preserved).
Add optional event metadata with an additive migration/API contract, explicit
development-only non-overwriting seed, and safe customer/admin presentation.
Verify dataset, image sources/CDN, backend and frontend regressions. No
production seeding or deployment. Frontend Completion Gate remains REVIEW.
Migration: `8a4e61c0d2b7`. Local verification: 284 PostgreSQL-backed
backend tests, 60 frontend tests, Ruff, mypy, TypeScript, ESLint, frontend
build, and Alembic model drift check. 84/84 direct CDN image variants
returned valid JPEG bytes; 42/42 Pexels source pages contained matching
photo IDs on a second read-only HTTP path (local HTTP requests returned 403).
Pexels license and October 2026 terms reviewed; per-photo rights/suitability
still require human release review. All touched frontend files pass Prettier; the
repository-wide check flags 51 unrelated existing files. The seed command
was exercised only against the disposable test database through explicit
integration tests, not against the development database. No branch CI was
triggered because pushing needed human approval (later granted).

Corrective verification, 2026-12-12: initial branch CI run
`48851725143` failed four seed integration tests because CI sets
`APP_ENV=test`. The test fixture now explicitly supplies synthetic,
approved-shape development settings while the real SQLAlchemy session
continues to use only the disposable test PostgreSQL database. Production
environment checks and seed CLI remain unchanged. RED reproduced with four
failures; GREEN under `APP_ENV=test`: 285 backend tests (96% coverage),
60 frontend tests (93.78% statement coverage), Ruff, mypy, ESLint,
TypeScript, build, and migration drift check pass locally.
Image replacement RED/GREEN: `DEMO-MUS-008` uses Pexels photo 38097863
(DJ mixer); `DEMO-SPT-003` and `DEMO-SPT-008` use 12896161 (empty basketball
court, replacing branded football imagery); `DEMO-THR-001` uses 39027935
(empty theatre stage). Three source pages display "License: Free"; all six
exact card/banner URLs returned HTTP 200 `image/jpeg` with JPEG signatures.
Verified replacement source links:
[`38097863`](https://www.pexels.com/photo/38097863/),
[`12896161`](https://www.pexels.com/photo/12896161/), and
[`39027935`](https://www.pexels.com/photo/39027935/). Exact direct image
URLs for each 1200px card and 1800px banner are recorded in
`backend/seed/demo-events.json`; all six were requested and verified.
The active catalogue has 60 `is_demo=true` events, 43 distinct photo sources,
and 86 direct image variants. Original untracked inputs under `docs/` are
unchanged. At this checkpoint, some sports images depicted a different sport;
the human later approved broad category-level matching and image reuse.
No development seeding, merge or deployment had occurred at that checkpoint.
Corrective code CI: [run 48853727910](https://github.com/Amit-Saw/Passora/actions/runs/48853727910)
passed on `50bed16` (backend and frontend jobs). Documentation-only
follow-up will receive its own CI verification after push.

Integration approval, 2026-12-12: broad category-level matching and reuse of
verified Pexels images are accepted; exact event/sport matching is not
required. All 60 remain labeled fictional, with fallbacks and source links.
Feature CI [48856256431](https://github.com/Amit-Saw/Passora/actions/runs/48856256431)
passed. Approved merge commit `9227d63` is on local `main`. Read-only
development preflight found migration `8a4e61c0d2b7` already applied and all
60 matching demo records present with no bookings. The explicit seed command
has not yet run in this execution; main CI must pass first. Public release
still needs human review of third-party image rights; no deployment approved.

Completion, 2026-12-12: main [CI 48856771018](https://github.com/Amit-Saw/Passora/actions/runs/48856771018)
passed after merge `9227d63` and documentation commit `598d4ee` (backend and
frontend jobs). The explicit `seed-demo-events` command ran against the
approved local development account, inserted **0** because all 60 catalogue
events were already present, and left existing event codes unchanged.
Post-run verification found 60/60 matching records, 4 sold-out records,
0 bookings and no missing codes. No production changes or deployment.
The general frontend completion gate and public image-rights review remain
separate release matters.

## 13. Phase 8 — Core Product Verification

### QA-001 — P0 Product Audit

Priority: P0

Dependencies: UI-005, UI-007.

Reference: All relevant requirement and test documents.

Implementation:

- Execute complete backend test suite.
- Execute frontend test suite.
- Execute all P0 concurrency tests.
- Verify mandatory API contracts.
- Review security and data integrity.
- Measure backend and frontend coverage.
- Perform responsive and accessibility checks.
- Manually verify customer and administrative journeys.
- Resolve release-blocking defects.

Acceptance:

- All P0 requirements are verified.
- Backend coverage meets the approved release threshold.
- No critical security or data-integrity defects remain.
- Actual verification results are recorded.

Defects discovered during this audit receive focused task identifiers.

Example:

    FIX-001 — Correct stale booking availability
    FIX-002 — Resolve administrative form validation

Do not silently expand the original implementation tasks.

Status: DONE — approved 2026-12-12 by the human developer. The P0 audit was
executed on merged `main`. One release-blocking CI flake was found and fixed
as FIX-001. Retained limitations are recorded below.

FIX-001 — Flaky post-navigation confirmation assertion. Main CI
[48867068140](https://github.com/Amit-Saw/Passora/actions/runs/48867068140)
failed on a documentation-only commit (`73d9d2a`) after the same test code had
passed in earlier runs, proving a timing-dependent test rather than a product
regression. `EventDetails.test.tsx` asserted the confirmation heading
synchronously right after the URL changed, before React had necessarily
committed the confirmation page. Fixed in `b7ae433` by awaiting the same
`/booking confirmed/i` text with `findByText`; the assertion was not weakened.
Main CI [48867880377](https://github.com/Amit-Saw/Passora/actions/runs/48867880377)
then passed both backend and frontend jobs on `b7ae433`.

Audit results (actual):
- Backend: all 285 tests pass; 95% total coverage with branch coverage
  (1116 statements, 43 missed) against the 85% release minimum. Critical
  services measured: bookings 98%, events service 93%, auth service 96%.
- Frontend: all 63 tests pass; 93.9% statement, 83.9% branch, 84.5% function
  coverage against the 75% target.
- Concurrency: `pytest -m concurrency` executed 19 tests (booking/inventory,
  event, administrative inventory, and registration races); all pass.
- API contract: the running backend exposes exactly 14 operations
  (11 paths), matching the documented P0 and supporting endpoint set; no P1
  metrics, idempotency, or logout-only surface is presented as complete.
  Contract tests pass. The P1 health endpoints are not implemented.
- Security/data integrity: no credential patterns found in tracked files;
  no generated dependency, coverage, or build directories are tracked;
  production dependency audit reports 0 vulnerabilities; the earlier P0
  readiness audit (Section 12) remains applicable.
- Responsive/accessibility: browser checks at emulated 375/768/1024/1440px
  and login Lighthouse accessibility 100 (see Frontend Completion Gate).
  Retained limitations still apply: emulated viewports, no screen-reader
  session, no formal WCAG claim.
- Manual journeys: customer booking/cancellation and admin create/update/
  inventory/archive flows were exercised in the browser (see gate record).
- Quality checks: Ruff lint/format and mypy pass. ESLint, TypeScript and the
  production build pass. Repository-wide Prettier reports 61 files locally
  because this Windows checkout uses CRLF while Prettier expects LF; CI on
  Linux passes the same command. All changed files were formatted before
  merge. This is a known environment artifact, not a release blocker.

Main CI history for this integration: `48865657773` passed on merge `c3c63e8`;
`48866239490` passed on gate-close docs `94e740c`; `48867068140` failed on docs
`73d9d2a` because of FIX-001; `48867880377` passed after the fix `b7ae433`.

Remaining limitations: human audit approval; automated Playwright E2E (QA-002)
is P1; local QA data remains in the development database; public image-rights
review remains. No deployment.

### Core Product Release Candidate

At this point, Passora should be a complete locally runnable product.

Create an approved release-candidate checkpoint before beginning optional enhancements.

If available time is limited, prioritize final documentation and reproducibility over additional features.

## 14. Phase 9 — Approved Enhancements

### EXT-001 — Booking Idempotency

Priority: P1

Dependencies: QA-001.

Requirements: EXT-01.

Tests: ID-01–ID-11.

Implementation:

- Add idempotency migration.
- Implement user-scoped key resolution.
- Handle matching replays and conflicting requests.
- Integrate frontend retry intent.

Acceptance:

- Duplicate requests cannot deduct inventory twice.
- Cross-event key conflicts roll back correctly.
- Existing bookings are returned without reactivation.

Status (2026-12-13): DONE. Migration `7d41c9a2b6f3` adds a per-user idempotency
key with event + ticket-count request identity. Matching replays return the
existing booking without inventory changes or reactivation, mismatches return
`IDEMPOTENCY_CONFLICT`, failed attempts leave the key available, and concurrent
losers roll back before resolving the winner. ID-01–ID-11 pass in
`tests/integration/test_booking_idempotency.py`; the frontend reuses one key per
booking intent.

### EXT-002 — Public Event Discovery

Priority: P1

Dependencies: QA-001.

Requirements: EXT-02.

Tests: EX-01–EX-04.

Implementation:

- Add separate public read-only endpoints.
- Integrate guest discovery and event details.
- Add authentication redirect for booking intent.

Acceptance:

- Guests can discover eligible events.
- Mandatory protected endpoints remain protected.
- Booking still requires authentication.

Status (2026-12-13): DONE. Anonymous `/api/public/events`, `/search` and
`/{id}` reuse the discovery service; protected endpoints remain authenticated,
guest browsing is enabled in the SPA, and booking intent redirects guests to
login. EX-01–EX-04 pass in `tests/integration/test_public_discovery.py`;
guest frontend tests pass.

### EXT-003 — Pagination, Metrics, and Visual Refinement

Priority: P1

Dependencies: QA-001.

Requirements: EXT-03, EXT-04.

Tests: EX-05–EX-08, OP-01, OP-02.

Implementation:

- Implement approved pagination contract.
- Add administrative aggregate metrics.
- Integrate admin overview.
- Add curated category imagery.
- Refine skeletons, transitions, and responsive layouts.

Acceptance:

- Pagination preserves mandatory response contracts.
- Administrative metrics reflect persisted data.
- Visual refinements do not introduce regressions.

This task may be divided into smaller approved subtasks.

Status (2026-12-13): DONE. Optional `page`/`page_size` (1–100) preserves array
bodies and adds `X-Total-Count`, `X-Page`, `X-Page-Size` and `X-Total-Pages` to
protected, public and admin listings; `/api/admin/metrics` aggregates persisted
events, bookings and inventory, and the admin page renders the overview.
EX-05–EX-08, OP-01 and OP-02 pass; the design-gallery imagery and responsive
refinements remain those verified in UX-004/UX-008/UX-009.

### EXT-004 — Operational and Security Enhancements

Priority: P1

Dependencies: QA-001.

Requirements: EXT-05 and applicable operational requirements.

Tests: OP-03–OP-09.

Implementation:

- Add configurable authentication rate limiting.
- Implement health endpoints.
- Add structured logging and request identifiers.
- Implement idempotent demo seeding.

Acceptance:

- Operational endpoints report accurate status.
- Authentication abuse controls behave as configured.
- Logs do not expose credentials.
- Demo seeding is repeatable.

Status (2026-12-13): DONE. `/api/health/live` and `/api/health/ready` follow
the documented contract, structured JSON access logs include validated request
identifiers without credentials, bounded in-memory rate limiting covers
registration and login (single-process limitation documented in `.env.example`),
and demo seeding remains repeatable. OP-03–OP-09 pass; OP-09 is covered by the
existing seed idempotency test.

### QA-002 — Automated End-to-End Verification

Priority: P1

Dependencies: QA-001.

Tests: E2E-01–E2E-05.

Implementation:

- Configure Playwright.
- Establish isolated end-to-end environment.
- Implement critical customer and admin journeys.
- Verify authorization and session behaviour.
- Execute final coverage review.

Acceptance (revised 2026-12-13 by owner approval):

- Automated Playwright E2E journeys pass against the real application in
  Chromium, Firefox and WebKit.
- Axe accessibility scans pass for public, customer, dialog and administrator
  pages.
- Keyboard navigation, focus visibility and dialog focus management are
  verified.
- Browser behaviour is verified against the deployed application.
- Failure artifacts are available when configured, and actual results are
  recorded.
- Manual NVDA screen-reader testing is not a completion requirement.

Prioritize QA-002 ahead of cosmetic enhancements when time is limited.

Status (2026-12-12): IN PROGRESS. A Playwright suite in `frontend/e2e/`
now runs E2E-01 through E2E-05 against the real backend, frontend and a disposable
`passora_e2e` PostgreSQL database, plus axe scans of public, customer, dialog and
administrator pages. Chromium, Firefox and WebKit projects pass locally (24
checks), and the GitHub Actions E2E matrix passed in run `48982026324`. The scans
found two genuine contrast defects on the bookings page, which were corrected.
Manual screen-reader verification was prepared but has not been executed; the
manual checklist was later discontinued by owner approval (2026-12-13).

Update (2026-12-13): automated and directly observable accessibility checks were
repeated against the deployed demo (`0d2bfaf`), and the three-browser E2E matrix
passed again in main CI `49072710500`. Axe WCAG 2 A/AA scans reported zero
violations on landing, login, registration, discovery, event details, my
bookings, the cancel-booking dialog, admin event management, admin event edit
and mobile discovery. Keyboard observation confirmed a working skip link
(`#main-content`), landmarks, one H1 with ordered H2/H3 sections, visible focus
indicators, and a cancel dialog that moves focus inside, traps Tab, closes on
Escape and restores focus to its trigger. One moderate finding remains:
registration inputs do not expose `aria-invalid`/`aria-describedby`; their
error text is `role="alert"` and is announced when it appears, but is not
re-associated with the field on return. NVDA was not executed: no
screen-reader environment or human operator was available to this agent.
Scope update (2026-12-13): the project owner approved removing manual NVDA
screen-reader testing from the assessment scope. The manual session guide and
checklist were discontinued, and the recorded QA-002 evidence is the automated
Playwright E2E matrix, axe scans, keyboard/focus checks and verified browser
behaviour. QA-002 is DONE under the revised criteria; manual NVDA testing was
not conducted and is not claimed as passed.

## 14A. UI/UX Redesign Workstreams [P1]

Source: `docs/PASSORA_UI_UX_DESIGN_GALLERY.md` (authoritative specification,
v2.0). Branch: `feature/ux-redesign`. This is a frontend presentation
enhancement: backend contracts, the demo catalogue, permissions, bookings and
inventory behaviour are unchanged.

| Task | Scope | Status |
|---|---|---|
| UX-001 | Theme foundation and semantic tokens | DONE |
| UX-002 | Navigation and application shell | DONE |
| UX-003 | Landing page and Canvas 2D atmosphere | DONE |
| UX-004 | Discovery layout and premium event cards | DONE |
| UX-005 | Event details and booking presentation | DONE |
| UX-006 | Authentication and My Bookings | DONE |
| UX-007 | Administrator workspace | DONE |
| UX-008 | Complete visual regression audit | DONE |

Verification (2026-12-12): 76 frontend tests pass (13 new behavioral tests for
theme preference/persistence/system updates, the mobile drawer focus contract,
and Canvas particle/reduced-motion behavior); ESLint, TypeScript and the
production build pass; frontend statement coverage is 90.6%.

Browser audit at 320/375/481/768/1024/1440/1920px found no page-level horizontal
overflow across public pages, customer discovery/details/bookings, or admin
management/create/edit, in both light and dark themes and for both roles.
Contrast checks: all text pairs meet 4.5:1 (lowest 4.79 for P1 demo metadata),
focus rings measure 6.75:1 (light) and 7.26:1 (dark), and input borders were
strengthened to meet the 3:1 UI threshold. With `prefers-reduced-motion:
reduce`, the Canvas remains undrawn (default 300×150) and the CSS gradient is
the visible fallback. Decorative border/surface separators remain intentionally
subtle (1.27:1 light, 1.44:1 dark); interactive boundaries use stronger tokens.

Screenshots in `docs/screenshots/` were recaptured from the redesign in dark
theme, with one light-theme discovery capture.

Retained limitations: no screen-reader session has been run; the Playwright E2E
suite (QA-002) is still P1; visual review was performed through emulated
viewports. Human visual review and UX-008 were approved on 2026-12-12; the
feature branch was merged into `main` by merge commit
`8fa6ff1080db4451651ab54ce915e07d74328820`, preserving all 15 commits
and TDD history. No deployment occurred.

### UX-009 — Final UI Refinements [P1]

Status: DONE (2026-12-12, human visual review approved). The permanent demo
banner was replaced with a keyboard-accessible, dismissible first-visit notice
with locally persisted dismissal and a header control to reopen it. The hero
uses four independently phased Canvas 2D beams with reduced-motion and
visibility safeguards. Eight README image links point to genuine browser
captures of the running application. Backend contracts, demo badges, photo
attribution and booking behaviour are unchanged.

RED `20c0c7a`, GREEN `24b6f5b` and capture `ad0ded9` remain separate commits,
preserved by merge commit `6257c2c5c5e23fef6131cd7c338ec99477ee9ee4`.
Feature CI 48959416747 passed backend and frontend; 81 frontend tests, lint,
typecheck and build passed locally. Browser review found no document overflow
in 84 route/theme/width combinations from 320–1920px. A local coverage run
reported one unexplained failure without captured details; a subsequent
coverage run passed (94.12% statements, 84.74% branches), as did feature CI.
Screen-reader testing has not been performed and Playwright E2E (QA-002)
remains unimplemented. No production deployment occurred.
Main CI run 48960178935 passed backend and frontend after the merge and
the UX-009 completion record.

## 15. Phase 10 — Infrastructure and Deployment

### OPS-001 — Full-Stack Containers and CI

Priority: P1

Dependencies: QA-001.

Reference: ENGINEERING.md.

Implementation:

- Create backend and frontend Dockerfiles.
- Configure full-stack Docker Compose.
- Complete GitHub Actions workflows.
- Configure test, lint, type-check, coverage, and build jobs.
- Configure E2E execution when implemented.

Acceptance:

- Full-stack local environment is reproducible.
- Applicable CI jobs pass.
- Environment configuration remains secure.
- CI reports actual test results.

Status (2026-12-13): **DONE.** `backend/Dockerfile` builds a non-root Python
3.12.6 image from locked production dependencies with a `/health` healthcheck;
`frontend/Dockerfile` is a multi-stage Node 24 build served by nginx with SPA
fallback; `compose.yaml` adds opt-in `full-stack` backend and frontend services
alongside the existing databases. Verified with `docker compose config`,
`build` and an isolated `-p passora-ops001-check` stack: migrations reached
`7d41c9a2b6f3`, all services became healthy, `/health`, `/api/health/live` and
`/api/health/ready` returned 200, the frontend root and `/events` deep link
returned 200, registration/login and public/authenticated discovery worked,
and a browser render reported no page errors. The disposable stack was removed
and the local database containers restored. CI workflows already run backend,
frontend and the three-browser matrix.

### OPS-002 — Free-Tier Portfolio/Demo Deployment

Priority: P1

Dependencies: OPS-001 and applicable verification gates. The owner approved a
**demo-only exception** to OPS-001's full-stack Docker prerequisite on
2026-12-12. OPS-001 remains TODO; this exception does not complete it or waive
applicable verification and security gates.

Implementation:

- Confirm ₹0 eligibility and quotas for Neon Free, Render Free web service
  (where available), and non-commercial personal Vercel Hobby. No billing
  activation, paid plan, custom domain purchase, or Render Free Postgres
  (which expires after 30 days).
- With separate authorization, use an isolated Neon Free PostgreSQL 18 demo
  project and a private `uploads` object-storage bucket (where the service is
  available), not the existing production project. Keep image upload functional.
  Use fictional demo events and disposable accounts only. No real payments or
  sensitive customer data.
- Keep `render.yaml` (`plan: free`, Python 3.12.6, manual deploy, `/health`) and
  `frontend/vercel.json` (Vite SPA rewrite). The Free service has no shell or
  one-off jobs, so any approved
  Alembic migration must run separately from a controlled local environment.
- Migrate the frontend build engine and both frontend/E2E CI jobs from
  Node.js 20.17.0 to Node 24 LTS with npm 11; keep the pinned dependency graph.
  Verify `npm ci --engine-strict`, lint, formatting, typecheck, unit tests,
  production build and all three Playwright browsers before deployment.
- Supply only demo-scoped secrets via Render (`DATABASE_URL` pooled,
  `DATABASE_URL_UNPOOLED` direct, `JWT_SECRET`, explicit
  `CORS_ALLOWED_ORIGINS`, and Neon private `uploads` S3 credentials:
  `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_ENDPOINT_URL_S3`,
  `AWS_REGION`); use `postgresql+psycopg://` and TLS for both database
  connections. Independently review and authorize schema migrations against
  this demo project using the existing guarded Alembic procedure.
  `VITE_API_BASE_URL` is a public Vercel build setting, never a secret.
- With explicit deployment approval, verify HTTPS `/health`, SPA deep links,
  CORS, register/login, event discovery, booking/cancellation, inventory,
  admin operations and signed private-image upload/display using disposable
  data. Record URLs and a rollback decision.

Acceptance:

- Verified free-tier frontend and backend URLs are available.
- Demo configuration contains no exposed secrets; no sensitive or real customer
  data is accepted.
- Authentication, private images and core booking workflows operate.
- Deployment and rollback procedures are documented; limitations are disclosed.

Do not deploy failing or unreviewed code.

Do not provision paid resources or activate billing under the ₹0 budget.

If hosting availability or cost prevents deployment, document the limitation and preserve complete local reproducibility.

Completion (2026-12-13): **DONE — owner-approved ₹0 portfolio/demo
deployment.**

- Production demo: https://passora-seven.vercel.app
- Render health: https://passora-api.onrender.com/health (HTTP 200 verified)
- Deployed commit: `0d2bfaf` on both hosting services
- CI: [49072710500](https://github.com/Amit-Saw/Passora/actions/runs/49072710500)
  passed all five jobs on `0d2bfaf`

The compromised demo Neon role password was rotated; Render pooled/direct
URLs were corrected. Six Alembic migrations remain at `c1645f90d3e2` with no
drift. The guarded 60-event seed was applied only to `passora_demo`; a
dedicated QA administrator has a DPAPI-protected owner-machine password. The
private demo `uploads` bucket and signed image flow were verified. Live
backend QA passed registration/login, permissions, booking/cancellation,
inventory restoration, admin management, image upload and signed retrieval.
Targeted synthetic customer, booking, event and image records were removed;
the 60-event catalogue remains. Vercel account verification completed and the
Vite SPA is live at `https://passora-seven.vercel.app`.

Deployed Chromium QA passed customer registration/login, event search and
details, booking/cancellation, themes and demo notice. Headless deployed
administrator QA passed login, event creation/editing, inventory adjustment,
image upload and archival. The guarded seed RED/GREEN commits were merged
through PR #1 (merge commit `6c00e3e`). All targeted QA users, bookings,
events and uploaded images were cleaned up; demo state is 60 events, one
admin and zero bookings. Verified deployments on Render
(`dep-dcf2vgc0916s739neiag`) and Vercel (`D9kr3MDrU`) served `0d2bfaf`.
Post-redeploy `/health` returned HTTP 200, exact-origin CORS preflight
succeeded, and Chromium passed landing, administrator login, the 60-event
catalogue and production image loading with no page errors.

Documented limitations:

- Render Free cold starts delay requests after inactivity.
- Neon Free provides only a six-hour recovery window and limited free-tier
  capacity; this is not a commercial availability or disaster-recovery
  guarantee.
- Live browser coverage is partial: Chromium was exercised for the full
  customer and administrator journeys, while Firefox and WebKit received
  mobile landing/registration smoke checks only. The full live workflow was
  not repeated in those browsers; CI's local three-browser E2E suite passed.
- Vercel Hobby is personal/non-commercial; this demo is not a commercial
  production SLA.

The 2026-12-12 preparation statement below remains historical.

Status (2026-12-12): **IN_PROGRESS — preparation only.** No Render or
Vercel resources exist and no deployment occurred. The owner approved the
demo-only OPS-001 exception and Node 24 baseline migration. Hobby eligibility,
publication rights, isolated demo resource authorization and final deployment
approval remain outstanding. Local Node 24.24.0/npm 11.21.3 verification:
`npm ci --engine-strict`, ESLint, typecheck, 83 unit tests (94.05%
statement coverage), Vite production build and 24 Playwright E2E checks
(Chromium/Firefox/WebKit) passed. Formatting passes on Windows after
configuring `endOfLine: auto` and ignoring generated Playwright reports; CI
passed on Linux. GitHub CI passed on the feature branch (run `49001275100`)
and after the true merge to main (run `49001961179`, merge `e0dea6f`).
OPS-002 was then **IN_PROGRESS**: no service was provisioned and no
deployment had occurred. Render Free spins down after 15 minutes (cold starts around one minute), has ephemeral
storage and no one-off jobs; Neon Free has a six-hour PITR window, 1 GB
database storage, 5 GB object storage, 100 CU-hours and 5 GB public transfer
per project/month.
Quotas can suspend availability. Vercel Hobby is personal/non-commercial only;
the owner must confirm eligibility. This is not a commercial production SLA.

₹0 demo backup alternative: keep seed data reproducible locally; for demo
data worth retaining, an owner can manually export the approved demo database
from a local encrypted machine using PostgreSQL 18 `pg_dump` and encrypt the
dump before copying it to owner-controlled offline media. This is a **manual
alternative, not an implemented or verified remote-backup workflow**.
`scripts/postgres_backup.py` supports local-only backups of loopback
databases, but deliberately refuses a remote Neon target without off-site
storage; do not bypass this guard. Neon Free's six-hour history offers
short-term rollback only. A single manual snapshot is listed on Free, but
Neon's published snapshot-storage pricing is not unambiguously ₹0: do not
create one under this budget without explicit zero-cost confirmation.
Manual export/copy/restore checks require operator action; there is no
automatic off-site verification, heartbeat, proven RPO/RTO or independent
availability. Loss of the device, key, project or data outside the history
window can be unrecoverable. Never use this as readiness for real customer
data.

Backup-safety implementation (2026-12-12): **DONE (code only).** Off-site
encrypted upload/readback verification, failure signaling, post-verification
success heartbeat, and 30-daily/12-monthly retention are implemented and
tested. The PostgreSQL 18 non-production rehearsal procedure validates the
decrypted archive and uses a separate `postgres` maintenance connection for
cleanup. Feature-branch GitHub CI run `48994176873` passed: 340 backend tests
with OpenSSL exercised, frontend, and Chromium/Firefox/WebKit E2E.

**Deferred for this ₹0 demo, not DONE:** real B2 upload/download, versioning,
object lock, lifecycle and alerts; Neon Launch/PITR upgrade; and the PostgreSQL
18 Neon recovery rehearsal. The existing backup tooling and
`docs/PRODUCTION_BACKUP_PROPOSAL.md` /
`docs/NEON_RESTORE_REHEARSAL.md` remain optional future references. No
production backup was provisioned or verified. OPS-001 remains TODO; OPS-002
is DONE only for the approved isolated demo scope. Do not enable real
customer data, accept payments, or treat this demo as a commercial
production deployment.

## 16. Phase 11 — Final Release

### REL-001 — Documentation and Final Verification

Priority: P0

Dependencies: QA-001 and completion or explicit deferral of selected P1 tasks.

Implementation:

- Finalize README.md.
- Document actual technology versions and setup commands.
- Capture actual application screenshots.
- Record executed tests and coverage results.
- Document architectural trade-offs.
- Complete My AI Usage section.
- Verify preserved AI conversation records.
- Audit repository for secrets and generated files.
- Verify setup from a fresh clone.

Acceptance:

- Documentation matches the actual application.
- No planned feature is represented as completed.
- Known limitations and deferred enhancements are recorded.
- Fresh-clone setup succeeds.
- Human review is complete.

Status: REVIEW (2026-12-12). Original AI conversation preservation is
deferred by explicit project-owner decision; the requirement and approved
methods (exports, accessible share links, or complete verbatim transcripts)
remain intact. No record is verified as preserved. Preservation is not a
development, release-preparation or deployment gate; other acceptance
conditions and human review still require verification.

Owner decision (2026-12-13): **DONE — approved with documented preservation
exceptions.** The owner accepted the existing documentation, testing,
screenshots, fresh-clone verification and preserved OpenCode transcript, and
formally accepted that the complete ChatGPT transcript is not archived locally
(the shared conversation link is provided), that historical Copilot
conversations AI-004 and AI-005 are unavailable, and that missing historical
conversations must not be represented as preserved. Human review is recorded as
complete for the assessment scope.

Update (2026-12-13): the OpenCode session behind AI-002–AI-015 was exported
with the official CLI (OpenCode v2.5.1) and a redacted Markdown transcript is
published at `prompts/OpenCode/ses_d9c0eeb55ffeffh0765OqNOjjc.md` (2,677,441
bytes; SHA-256 `d117971fd026b4bf9e2ea87a4378bf7e33f943eda96e30b19ecdf85cff2dc82e`),
documented in `prompts/INDEX.md` Sections 18–19. The unredacted JSON originals
remain in a private owner archive outside the repository. The owner-supplied
ChatGPT share link is recorded as an access reference at
`prompts/ChatGPT/README.md`; it has been accessible when signed into ChatGPT,
and no complete ChatGPT transcript is archived. The Copilot sessions (AI-004,
AI-005) remain unpreserved. Human review of the published transcript and the
remaining records is required; REL-001 remains REVIEW and preservation is not
complete.

Independent release tasks completed on 2026-12-12:
- README finalized with actual versions, setup commands, screenshots, test and
  coverage results, trade-offs, AI usage, known limitations and deployment
  status. Screenshots are real captures at 1440×900 and 375×812, checked for
  non-blank pixel content.
- Fresh-clone verification: cloned `0025c89` from GitHub, `uv sync --locked`,
  `npm ci`, `.env` template copied, a brand-new `passora_rel001_verify` database
  migrated through 5 revisions to `8a4e61c0d2b7` (no drift), 285 backend and
  63 frontend tests passed, the production build passed, the backend started
  and served 14 OpenAPI operations, admin login and event retrieval worked,
  and the frontend dev server returned the application shell. The temporary
  database was left in local PostgreSQL because dropping it requires approval.
- Environment configuration: root, backend and frontend templates match the
  settings the application reads.
- Dependency audit: production frontend dependencies report 0 vulnerabilities;
  the full development tree reports 13 (11 moderate, 2 critical, in dev
  tooling) and is recorded as a limitation rather than silently ignored.
- Conversation preservation remains incomplete and owner-deferred, not a
  release gate. Do not represent missing records as preserved.

### REL-002 — Repository and Release Packaging

Priority: P0

Dependencies: REL-001.

Implementation:

- Verify final Git status.
- Review commit history and AI attribution.
- Verify required source code, tests, migrations, and documentation.
- Confirm remote repository accessibility.
- Create the approved final release tag.
- Generate and verify Git bundle.
- Generate source archive if requested.
- Record final release identifiers.

Acceptance:

- Final repository contains all permanent project assets.
- Working tree is clean.
- Git history preserves meaningful development milestones.
- Bundle verification succeeds.
- Release references are recorded.
- Human release approval is obtained.

Release tag:

    v1.0.0

Use the approved bundle filename and packaging commands from ENGINEERING.md.

Status: DONE (2026-12-12). UX-009 is approved and merged. The annotated tag
`v1.0.0` (object `0565d11089bb5533369866ad87876e87eff0f560`) points to
`86c6c42` and is published to origin; the verified bundle
`passora-v1.0.0.bundle` (9,051,544 bytes) remains a local release artifact.
Main CI passed on the release commit and on the documentation follow-ups.
Deployment and production backup infrastructure remain separate approvals.
The original checkout contains user-owned uncommitted documentation,
configuration and demo-source files; none were staged, discarded or included.

Earlier pre-packaging checks on merged `main` at `178db2f` recorded a clean
detached integration worktree, remote access at that commit, 214 tracked files
including 46 backend test files, 15 frontend test files, 5 versioned migrations
and both lockfiles, no tracked generated or credential filenames, and no
`v1.0.0` tag. A narrow tracked-text scan found six database URLs, classified as
README placeholders or test fixtures; this does not replace a full
history/secret review. Historical metadata still has 1 ChatGPT and 5 OpenCode
trailers with the disallowed `AI@users.noreply.github.com` address, plus 48
Copilot GitHub account trailers not verified under the current attribution
policy. History was preserved and disclosed without rewriting. The previously
outdated committed README and `prompts/INDEX.md` wording was corrected and
merged before packaging. Final bundle and fresh-clone verification are recorded
below.

Neon production safety integration (2026-12-12):

- Merged `feature/neon-production-safety` into `main` as merge commit
  `1b3b5a6b193b41d8d68977b9cebc0d304b2ddad7`, preserving six review commits:
  safety guard tests; explicit production configuration and migration guards;
  private image storage backend; administrator upload and signed-image
  display; Neon private `uploads` bucket policy; recovery and API/database
  documentation.
- Merge CI passed: backend and frontend jobs, run
  `48971454135`, head `1b3b5a6`. The first documentation CI run exposed an
  intermittent system-theme test race; `1800bc6` waits for the applied
  `data-theme` attribute without weakening the assertion. Main CI passed on
  `1800bc6`, run `48972126573`.
- Guards verified on the merge candidate: explicit `APP_ENV=production`
  selects `.env.production`; non-production database URLs must be loopback;
  remote migrations, cleanup and destructive operations require exact
  per-operation approvals; test cleanup requires a disposable loopback test
  database; Alembic refuses to use a direct URL with a different database
  identity.
- Signed image access requires authentication, returns 15-minute HTTPS URLs,
  never exposes `image_object_key`, and returns 404 for missing images.
  Replacement deletes the previous object only after commit; failed commits
  remove the new object; failed post-commit cleanup logs an orphan.
- Production read-only audit: revision `c1645f90d3e2`, nullable
  `events.image_object_key`, no schema drift, zero users/events/bookings,
  zero stored images, private `uploads` bucket, unsigned access `403`.
- Remaining blockers at merge: six-hour PITR only; empty unused public
  `passora-images` bucket; owner reconciliation of original-checkout files;
  release tag, bundle and deployment not yet authorized.
- Backup proposal prepared in detail (see `docs/NEON_OPERATIONS.md` and the
  itemized costs in `docs/PRODUCTION_BACKUP_PROPOSAL.md`): daily encrypted
  `pg_dump --format=custom` into independent private object storage outside the
  Neon production project, 30-day retention, monthly restore rehearsal, and
  failure alerting; alternatively a paid Neon plan with longer history plus
  weekly logical dumps. Scheduling, storage, alerting and the PostgreSQL 18
  Neon rehearsal are planned but not provisioned, and require owner approval,
  credentials and cost review. Until then production must hold no real
  customer data.

Original-checkout reconciliation and backup readiness (2026-12-12 follow-up):

- A safety backup was created outside the repository with `git-status.txt`,
  `tracked-changes.patch`, and copies of every modified and untracked file. The
  original checkout remains on `feature/final-ui-refinements`; no file was
  staged, discarded, or overwritten.
- Every tracked modification except `.env.example` duplicates work already
  merged into `main` (production guards, private image storage, and release
  documentation). Only the verified `.env.example` correction was applied:
  `VITE_API_BASE_URL=http://localhost:8000`, because frontend API paths already
  append `/api`.
- User-owned `docs/PASSORA_DEMO_INTEGRATION_PROMPT.md` and
  `docs/passora-demo-events.json` remain outside the release commit. The JSON is
  an earlier 60-event revision (84 image URLs, 42 source pages) superseded by
  `backend/seed/demo-events.json` (60 events, 86 image URLs, 43 source pages,
  four corrected images). Owner decision remains open on whether to retain the
  prompt and earlier source copy.
- Pexels licence terms permit free use without attribution; they prohibit
  selling unmodified copies and implying endorsement. All 86 canonical image
  URLs returned image bytes on 2026-12-12. Of 43 source pages, 21 returned
  `200` and 22 returned `403` bot-protection responses; browser spot-checks of
  blocked pages succeeded. Suitability and publication approval remain human
  review.
- `npm audit` reports 13 development-only advisories (11 moderate, 2 critical);
  `npm audit --omit=dev` is clean. `npm audit fix --force` would install Vitest
  4.1.12, `@vitest/coverage-v8` 5.1.2 and `typescript-eslint` 8.75.0; these are
  major upgrades requiring approval and regression testing.
- At the 2026-12-12 audit point, 236 commits across all refs were authored by
  Amit-Saw; 178 OpenCode trailers used `noreply@opencode.ai`; six legacy trailers (one
  ChatGPT, five OpenCode) use the prohibited
  `AI@users.noreply.github.com` address; 48 Copilot account trailers remain
  unverified. History is preserved and disclosed; no rewrite.
- Added `scripts/postgres_backup.py` and `scripts/postgres_restore_drill.py`
  with seven unit tests. Backup uses `pg_dump --format=custom`, `pg_restore
  --list` validation, AES-256-CBC with PBKDF2 210,000 iterations, a SHA-256
  sidecar, metadata, 30-day retention, and an optional success webhook. The
  drill is loopback-only, requires a `passora_restore_drill_` database name,
  verifies the checksum, restores with `--exit-on-error`, checks migration,
  table, row and inventory integrity, and can drop the disposable database.
- Drill on 2026-12-12: local `passora` database produced a 21,536-byte
  encrypted dump, restored into disposable `passora_restore_drill_20261212c` on
  port 5433, reporting revision `c1645f90d3e2`, 4 public tables, 61 events, 3
  users, 4 bookings, and 0 invalid inventory rows; the database was dropped. No
  production connection or data was used.
- Verification: 323 backend tests, 83 frontend tests, 94.07% frontend statement
  coverage and 84.90% branch coverage; Ruff, formatting and mypy pass. Main CI
  passed on `d4a10df` (run `48975012541`) and on the release commit `86c6c42`
  (run `48975198834`) before packaging.

Release packaging completed (2026-12-12):

- Annotated tag `v1.0.0`, message `Passora initial release`, object
  `0565d11089bb5533369866ad87876e87eff0f560`, points to commit
  `86c6c429bb4b2d9f295af74ae812644ef2e3f196`. It was created after CI run
  `48975198834` passed on that commit and was published to origin on
  2026-12-12; the remote tag object and target were verified.
- Git bundle `passora-v1.0.0.bundle`, created with
  `git bundle create passora-v1.0.0.bundle --all`: 9,051,544 bytes, SHA-256
  `459c197da31f284801f53cecf3e3c58c4cf6f86c8e3334e37ab732abd13e2c32`.
  `git bundle verify` and `git bundle list-heads` passed with 33 refs. A fresh
  clone reported `main` and the annotated tag at `86c6c42`, an identical tree,
  a clean `git fsck --full`, 228 tracked files, 6 migrations, and the ops
  scripts and tests. No demo-source files or tracked `.env` files were included.
- The tag is published; the bundle remains a verified local release artifact.
  No source archive, deployment, production backup provisioning, or production
  infrastructure change occurred.

REL-002 release checklist (2026-12-12 follow-up; evidence spans `086cae8`
through packaging; tag published and bundle verified):

- [x] Public `origin/main` accessible; clean integration worktree, tests,
  migrations and lockfiles present; separate UX-009 RED/GREEN commits retained.
- [x] Review reachable history without rewriting it. At the 2026-12-12 audit
  point, 236 commits across all refs were authored by Amit-Saw; 178 OpenCode
  trailers used the verified provider address; six older prohibited
  ChatGPT/OpenCode trailers and 48 unverified Copilot account trailers remain
  disclosed.
- [x] Scan 577 small text blobs in 1,822 reachable objects for private-key
  blocks, common provider/AWS tokens and PostgreSQL credential URLs. No
  unclassified matches or historical tracked `.env` paths; nine URL-bearing
  paths are examples or tests. This pattern scan cannot prove absence of all
  secret types; generated/credential file paths are not tracked.
- [x] Fresh public clone at `086cae8`: locked backend/frontend installs,
  Ruff, mypy, ESLint, TypeScript, database migrations (five revisions, no
  model drift) on new isolated local PostgreSQL databases, backend tests,
  81 frontend tests (94.25% statements, 84.89% branches), build, server
  smoke checks and administrator provisioning passed. Existing local Docker
  containers and development credentials supplied the databases; no
  production connection or infrastructure was used. Clone remained clean.
  The root `.env.example` correction described below was applied after this
  clone.
- [x] Reconcile the committed README and `prompts/INDEX.md` with approved
  owner-deferred conversation status, merged UI, current test results and
  known accessibility/E2E/coverage limitations in this clean worktree.
- [x] Verify main CI after the documentation update; passed on `1800bc6`
  (run `48972126573`) after fixing the system-theme test race.
- [x] Preserve the original checkout in an external safety backup and apply
  only the verified `.env.example` correction in this clean worktree; no
  user-owned file was staged or discarded.
- [ ] Owner: decide whether `docs/PASSORA_DEMO_INTEGRATION_PROMPT.md` and the
  earlier `docs/passora-demo-events.json` belong in the release; the canonical
  seed already contains the corrected 86-image dataset.
- [x] Audit Pexels licence and delivery (86/86 image URLs returned data) and
  npm advisories (13 development-only; production audit clean; major upgrades
  required for remediation).
- [ ] Owner: approve public demo-image publication, dependency remediation, and
  treatment of the six legacy and 48 unverified Copilot trailers. Published
  history must not be rewritten.
- [x] Encrypted backup/restore tooling and a disposable local drill verified
  archive integrity, migration revision, tables, rows and inventory. Production
  schedule, independent storage and failure alerting are not provisioned and
  require separate approval.
- [x] Create annotated tag `v1.0.0` at `86c6c42` and verify its target; create
  `passora-v1.0.0.bundle` with `--all`; verify the bundle and a fresh clone.
  Final `main` CI passed on `86c6c42` (run `48975198834`).
- [x] Publish the tag and release documentation; remote tag object and target
  verified. Main CI run `48983822603` passed on `3ed41af`.
- [ ] Owner: authorize the ₹0 demo deployment separately. Paid production
  backup infrastructure and Neon recovery rehearsal are deferred, not demo
  deployment gates. The conversation record requirement remains owner-deferred
  and not a release gate. QA-002 manual accessibility review remains
  outstanding and is not represented as complete.

## 17. Optional Backlog [P2]

| ID | Improvement | Dependency |
|---|---|---|
| OPT-001 | Representative load testing | Stable core product |
| OPT-002 | Search performance optimization | Measured query bottleneck |
| OPT-003 | Extended cross-browser testing | QA-002 |
| OPT-004 | Advanced accessibility audit | Stable frontend |
| OPT-005 | Extended operational monitoring | OPS-002 |
| OPT-006 | Automated deployment rollback | OPS-002 |

Do not implement P2 tasks unless sufficient time remains and approval is obtained.

## 18. Task Dependency Overview

    SET-001
       |
    SET-002
       |
    AUTH-001 -> AUTH-002 -> AUTH-003
       |
    AUTH-004 -> AUTH-005
       |
    EVT-001 -> EVT-002 -> EVT-003
       |
    EVT-004 -> EVT-005 -> EVT-006
       |
    BOOK-001 -> BOOK-002 -> BOOK-003
       |
    BOOK-004 -> BOOK-005
       |
    INV-001 -> INV-002 -> INV-003 -> INV-004
       |
    Backend completion gate
       |
    UI-001 -> UI-002
       |
       +-> UI-003 -> UI-004 -> UI-005
       |
       +-> UI-006 -> UI-007
       |
    QA-001
       |
       +-> Selected P1 enhancements
       |
       +-> QA-002
       |
       +-> OPS-001 -> OPS-002
       |
    REL-001 -> REL-002

SET-003 may be executed after SET-002 or consolidated into OPS-001.

The diagram represents dependencies, not authorization to execute multiple tasks simultaneously.

## 19. Time Management and Delivery Strategy

### Proposed Effort Estimates

These are planning estimates, not measured development durations.

| Workstream | Estimated focused hours |
|---|---:|
| Initialization and backend foundation | 2–3 |
| Authentication | 3–5 |
| Event management | 4–6 |
| Booking and cancellation | 4–6 |
| Inventory and concurrency | 3–5 |
| Customer frontend | 5–8 |
| Administrative frontend | 3–5 |
| Core verification and defect resolution | 3–5 |
| Final documentation and packaging | 2–3 |
| Total P0 effort | 29–46 |

Additional P1 effort:

| Enhancement | Estimated hours |
|---|---:|
| Idempotency | 2–3 |
| Public discovery | 1–2 |
| Pagination, metrics, and visual refinement | 2–4 |
| Operational enhancements | 2–3 |
| Automated E2E verification | 2–4 |
| Containers, CI, and deployment | 3–6 |
| Total P1 effort | 12–22 |

Actual effort depends on implementation speed, environment compatibility, defects, and review turnaround.

Do not assume AI-generated implementation eliminates verification effort.

### Proposed Delivery Schedule

Day 1:

- Initialize repository and environments.
- Complete authentication.
- Complete event management.
- Begin booking and cancellation.

Day 2:

- Complete booking and cancellation.
- Complete inventory and concurrency verification.
- Implement customer and administrative frontend.
- Begin core product audit.

Day 3:

- Complete remaining P0 verification.
- Resolve critical defects.
- Implement only feasible P1 enhancements.
- Finalize documentation and release packaging.

This schedule is an aggressive target and requires rebaselining against actual available working hours.

### Time Allocation Rules

- Protect final verification and release time.
- Reserve approximately 15–20% of available focused time for defects and integration issues.
- Re-estimate remaining work after each major checkpoint.
- Defer optional enhancements before compromising core verification.
- Avoid introducing new architectural complexity near release.
- Stop adding features when remaining time is needed for stabilization.

### Enhancement Selection Order

When time remains after P0 completion, recommended order:

    1. Critical automated E2E journeys
    2. Booking idempotency
    3. CI and reproducibility improvements
    4. Public discovery
    5. Live deployment, if feasible
    6. Operational enhancements
    7. Pagination and admin metrics
    8. Additional visual refinement

This ordering is proposed and may be adjusted through human approval.

## 20. TDD and Commit Milestones

Apply the TDD process defined in TESTING.md.

For behaviour-driven tasks:

    Write meaningful failing test
        -> Verify intended RED
        -> Authorized RED commit
        -> Implement minimum correct behaviour
        -> Verify GREEN
        -> Authorized GREEN commit
        -> Refactor when justified
        -> Verify regression tests
        -> Authorized REFACTOR commit, if applicable

A task may contain multiple TDD cycles.

Example: BOOK-002

    Cycle 1:
    Reject invalid ticket quantities.

    Cycle 2:
    Reject insufficient inventory.

    Cycle 3:
    Reject started and archived events.

    Cycle 4:
    Verify rollback and monetary overflow.

Do not create a separate commit for every function.

Commit coherent behavioural milestones.

Infrastructure and documentation tasks use meaningful verification-based commits rather than manufactured RED/GREEN cycles.

### Proposed Commit Volume

| Workstream | Estimated commits |
|---|---:|
| Initialization and foundation | 3–5 |
| Authentication | 10–15 |
| Event management | 12–18 |
| Booking and cancellation | 12–18 |
| Inventory and concurrency | 8–12 |
| Frontend | 12–20 |
| Verification and release | 5–10 |
| Estimated core total | 62–98 |

These numbers are not quotas.

The actual commit count must reflect genuine development history.

Preserve RED/GREEN history through non-squashed feature integration.

Follow the AI attribution and Git authorization policies in AGENTS.md and ENGINEERING.md.

## 21. Human Approval Checkpoints

### Before Starting Each Task

Confirm:

- Task identifier.
- Scope and priority.
- Relevant requirement references.
- Unresolved decisions.
- Required dependencies.
- Expected verification.
- Whether routine task commits are pre-authorized.

### During Implementation

Request approval before:

- Changing requirements or accepted behaviour.
- Modifying approved API contracts.
- Introducing unapproved dependencies.
- Making significant architectural changes.
- Changing existing test expectations.
- Performing destructive operations.
- Expanding the task scope.

Routine implementation and testing within an approved task do not require approval after every function.

### After Completing Each Task

Present:

- Implementation summary.
- Files changed.
- Actual test and quality-check results.
- Commits created or proposed.
- Known limitations.
- Relevant diff for review.

Wait for human review before marking the task DONE or starting the next task.

Pushes, merges, deployment, and release actions require explicit authorization.

## 22. Task Execution Prompt Template

Use the following structure when assigning a task to the coding agent.

    Implement task <TASK-ID> from docs/PLAN.md.

    Read AGENTS.md first.

    Review only the relevant sections of:
    - docs/REQUIREMENTS.md
    - docs/ARCHITECTURE.md
    - docs/DATABASE.md
    - docs/API_CONTRACT.md
    - docs/FRONTEND.md
    - docs/TESTING.md
    - docs/ENGINEERING.md

    Inspect existing implementation, tests, and Git status.

    Task scope:
    <approved task boundaries>

    Approved decisions:
    <applicable confirmed defaults>

    Commit authorization:
    <authorized or approval required>

    Follow genuine TDD for behaviour-driven changes.

    Implement the smallest maintainable solution.

    Execute relevant tests and quality checks.

    Do not modify unrelated functionality.

    Report actual results and stop for review.

    Do not begin the next task automatically.

Include only relevant document references in each actual task prompt.

## 23. Progress Tracker

### Foundation

| Task | Priority | Status |
|---|---|---|
| SET-001 | P0 | DONE |
| SET-002 | P0 | DONE |
| SET-003 | P1 | DONE |

### Backend

| Task | Priority | Status |
|---|---|---|
| AUTH-001 | P0 | DONE |
| AUTH-002 | P0 | DONE |
| AUTH-003 | P0 | DONE |
| AUTH-004 | P0 | DONE |
| AUTH-005 | P0 | DONE |
| EVT-001 | P0 | DONE |
| EVT-002 | P0 | DONE |
| EVT-003 | P0 | DONE |
| EVT-004 | P0 | DONE |
| EVT-005 | P0 | DONE |
| EVT-006 | P0 | DONE |
| BOOK-001 | P0 | DONE |
| BOOK-002 | P0 | DONE |
| BOOK-003 | P0 | DONE |
| BOOK-004 | P0 | DONE |
| BOOK-005 | P0 | DONE |
| INV-001 | P0 | DONE |
| INV-002 | P0 | DONE |
| INV-003 | P0 | DONE |
| INV-004 | P0 | DONE |

### Frontend

| Task | Priority | Status |
|---|---|---|
| UI-001 | P0 | DONE |
| UI-002 | P0 | DONE |
| UI-003 | P0 | DONE |
| UI-004 | P0 | DONE |
| UI-005 | P0 | DONE |
| UI-006 | P0 | DONE |
| UI-007 | P0 | DONE |
| UX-001 | P1 | DONE |
| UX-002 | P1 | DONE |
| UX-003 | P1 | DONE |
| UX-004 | P1 | DONE |
| UX-005 | P1 | DONE |
| UX-006 | P1 | DONE |
| UX-007 | P1 | DONE |
| UX-008 | P1 | DONE |
| UX-009 | P1 | DONE |

### Verification, Enhancements, and Release

| Task | Priority | Status |
|---|---|---|
| QA-001 | P0 | DONE |
| EXT-001 | P1 | DONE |
| EXT-002 | P1 | DONE |
| EXT-003 | P1 | DONE |
| EXT-004 | P1 | DONE |
| QA-002 | P1 | DONE |
| OPS-001 | P1 | DONE |
| OPS-002 | P1 | DONE |
| REL-001 | P0 | DONE |
| REL-002 | P0 | DONE |

### Progress Summary

| Category | Total | Completed |
|---|---:|---:|
| P0 tasks | 32 | 32 |
| P1 tasks | 17 | 17 |
| Planned implementation tasks | 49 | 49 |
| P2 backlog items | 6 | 0 |

P2 backlog items are excluded from the primary completion percentage.

Counts reconciled on 2026-12-13 against the status tables: REL-002 is DONE
(published `v1.0.0`); REL-001 is DONE with owner-approved preservation
exceptions (ChatGPT transcript not archived locally; Copilot AI-004/AI-005
unavailable; missing records not represented as preserved); QA-002 is DONE under the
owner-approved revised scope (automated E2E, axe, keyboard/focus and browser
verification; manual NVDA testing was not conducted); OPS-002, EXT-001–EXT-004
and OPS-001 are DONE.

The ₹0 demo re-scope completed OPS-002 for the isolated demo, and OPS-001's
container configuration is now implemented and verified locally. Backup-safety code and the demo
deployment are complete; paid backup/PITR and Neon PostgreSQL 18 rehearsal
remain explicitly DEFERRED operational enhancements, not completed OPS-002
acceptance criteria.

Update task counts when approved tasks are added, removed, or divided.

Do not calculate product readiness solely from completed task count.

## 24. Task Completion Record

Maintain concise records for completed tasks.

Template:

    Task ID:
    Status:
    Requirement references:
    Test scenario references:

    Implementation summary:
    Files changed:

    Verification:
    - Tests executed:
    - Passed:
    - Failed:
    - Skipped:
    - Coverage:
    - Quality checks:

    Commit references:
    AI contribution:
    Known limitations:
    Human review:
    Next eligible task:

Store detailed transient execution logs outside this document.

Keep PLAN.md focused on current progress, decisions, blockers, and concise completion evidence.

### UI-001 — Frontend Foundation

Status: DONE

Requirement references: UI-08, UI-09, UI-10.

Test scenario references: Initial frontend smoke tests and API client contract
tests.

Implementation summary:

- Initialized the React/TypeScript/Vite/Tailwind frontend with pinned,
  lockfile-managed dependencies.
- Added responsive application layout, semantic design tokens, shared UI
  primitives, landing page, routing, and not-found state.
- Added typed API/error handling, TanStack Query, MSW, and an in-memory
  authentication provider boundary.

Files changed:

- `frontend/`
- `.github/workflows/ci.yml`
- `README.md`
- `docs/PLAN.md`
- `prompts/INDEX.md`

Verification:

- Tests executed: 6
- Passed: 6
- Failed: 0
- Skipped: 0
- Coverage: 80.18% statements
- Quality checks: ESLint, Prettier, TypeScript, and production build pass
- Production dependency audit: 0 vulnerabilities
- Development dependency audit: 13 advisories; 2 critical labels and 11
  moderate, none exploitable in the project’s test/CI usage
- Security review: approved; major dependency remediation deferred

Commit references: `63207fa`, `2b13d9c`, and `7935ed7`. CI run:
`48798804375`.

AI contribution: Copilot SDK in VS Code; conversation preservation pending.

Known limitations:

- Authentication, event discovery, bookings, and administrative workflows
  remain intentionally unimplemented.
- Full frontend coverage and browser-based responsive/accessibility review
  remain part of later verification work.
- AI conversation preservation remains pending.

Human review: Pending.

Next eligible task: UI-002, only after explicit authorization.

## 25. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Inventory race conditions | Critical | Real PostgreSQL locking and concurrency tests |
| Transaction autobegin conflicts | High | Explicit session ownership and integration verification |
| Incorrect authorization | Critical | Centralized dependencies and ownership tests |
| Excessive implementation scope | High | P0-first execution and explicit task boundaries |
| AI-generated code defects | High | TDD, human diff review, and regression testing |
| Frontend/backend contract mismatch | High | Approved API schemas and integration tests |
| Database environment incompatibility | High | Early tool and migration verification |
| Insufficient delivery time | High | Rebaseline estimates and defer P1/P2 work |
| Hosting restrictions | Medium | Verify providers early; retain local reproducibility |
| Incomplete AI records | High | Preserve conversations throughout development |
| Misleading verification reports | High | Record actual results only |
| Flaky concurrency tests | High | Independent sessions and controlled synchronization |

Update this register only when a meaningful risk changes or a new risk is identified.

## 26. Decision Resolution Queue

Before affected implementation begins, resolve proposed defaults documented in:

- REQUIREMENTS.md: validation boundaries and lifecycle policies.
- ARCHITECTURE.md: supporting libraries and composition choices.
- DATABASE.md: session configuration, schema limits, and transaction strategy.
- API_CONTRACT.md: endpoint schemas, error mappings, and security defaults.
- FRONTEND.md: visual tokens, routes, and interaction defaults.
- TESTING.md: fixture isolation, test configuration, and execution timeouts.

Resolve foundation-critical decisions during SET-001.

Resolve remaining feature-specific decisions before their corresponding tasks.

Record approved decisions in the authoritative document rather than duplicating complete specifications here.

## 27. Release Readiness Checklist

### Functional

- [ ] Authentication and authorization verified.
- [ ] Event management verified.
- [ ] Search and discovery verified.
- [ ] Booking and cancellation verified.
- [ ] Customer frontend verified.
- [ ] Administrative frontend verified.

### Engineering

- [ ] Database migrations verified.
- [ ] Transaction rollback verified.
- [ ] Concurrency tests pass.
- [ ] Inventory consistency verified.
- [ ] Backend coverage threshold achieved.
- [ ] Frontend coverage measured.
- [ ] Applicable quality checks pass.
- [ ] Production frontend build succeeds.

### Delivery

- [ ] Fresh-clone setup verified.
- [ ] README reflects actual implementation.
- [ ] Application screenshots captured.
- [ ] Actual test results documented.
- [ ] AI conversation records preserved.
- [ ] AI attribution reviewed.
- [ ] Permanent test code committed.
- [ ] No secrets or unintended generated files tracked.
- [ ] Deferred enhancements documented.
- [ ] Repository accessibility verified.
- [ ] Git bundle generated and verified.
- [ ] Human release approval obtained.

## 28. Completion Principle

Deliver a complete, correct, maintainable core product before expanding optional functionality.

A feature is complete only when its behaviour, persistence, security, integration, tests, and documentation have been verified.

Preserve meaningful development history and make all implementation decisions understandable to the human owner.
