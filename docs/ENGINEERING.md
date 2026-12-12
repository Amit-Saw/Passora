# Passora — Engineering Standards and Operations

## 1. Engineering Philosophy

Passora prioritizes correctness, maintainability, simplicity, security, and reproducibility.

Engineering principles:

- Understand the behaviour before implementing it.
- Prefer explicit solutions over unnecessary abstractions.
- Keep business logic independent of transport and presentation.
- Develop incrementally through meaningful, verified changes.
- Preserve development history and implementation decisions.
- Treat tests and documentation as permanent project assets.
- Optimize only when supported by evidence.
- Maintain human ownership of technical decisions.

AGENTS.md governs agent behaviour and authorization.

ARCHITECTURE.md governs technical structure.

TESTING.md governs testing methodology and verification.

This document governs engineering execution and operational practices.

## 2. Coding Standards

### 2.1 SOLID Principles

Apply SOLID pragmatically rather than introducing unnecessary architectural complexity.

| Principle | Application in Passora |
|---|---|
| Single Responsibility | Routers handle HTTP concerns, services coordinate business operations, repositories handle persistence |
| Open/Closed | Introduce extension points when genuine variations exist, without modifying unrelated functionality |
| Liskov Substitution | Alternative implementations and test doubles preserve the expected dependency contract |
| Interface Segregation | Dependencies expose only operations required by their consumers |
| Dependency Inversion | Business services receive dependencies through explicit injection rather than constructing infrastructure internally |

Do not create an interface, abstract class, or factory for every implementation.

Introduce abstractions when they improve testability, separation, or meaningful extensibility.

### 2.2 Clean Code Principles

| Principle | Expected practice |
|---|---|
| KISS | Prefer the simplest correct implementation |
| DRY | Eliminate meaningful duplication without premature abstraction |
| YAGNI | Do not implement speculative functionality |
| Separation of Concerns | Keep unrelated responsibilities separate |
| Composition over Inheritance | Combine focused components instead of deep inheritance hierarchies |
| Fail Fast | Reject invalid input and configuration early |
| Least Privilege | Grant only required permissions |
| Explicit over Implicit | Make dependencies, side effects, and transaction boundaries understandable |

### 2.3 Naming

Backend:

- Modules and functions: snake_case.
- Classes and schemas: PascalCase.
- Constants: UPPER_SNAKE_CASE.
- Boolean names should communicate intent.
- Prefer domain terminology over generic names.

Examples:

    create_booking
    available_seats
    is_booking_eligible
    BookingService
    EventRepository

Frontend:

- Components and types: PascalCase.
- Functions and variables: camelCase.
- Hooks: use-prefixed camelCase.
- Constants: UPPER_SNAKE_CASE where appropriate.

Examples:

    EventCard
    BookingSummary
    useEventDetails
    handleCancellation
    selectedQuantity

Avoid unexplained abbreviations, generic names such as data1 or manager2, and misleading terminology.

### 2.4 Functions and Classes

- Keep functions focused on one coherent operation.
- Prefer guard clauses over deeply nested conditions.
- Make important dependencies explicit.
- Avoid hidden global mutable state.
- Use descriptive parameters and return types.
- Separate validation, orchestration, and persistence responsibilities.
- Avoid unnecessary wrapper functions.
- Extract repeated logic when its purpose is clearly shared.

Do not enforce arbitrary function-length or class-length limits.

Evaluate readability and responsibility instead.

### 2.5 Comments and Documentation

Comments should explain:

- Why a non-obvious decision exists.
- Important business constraints.
- Transaction and locking considerations.
- Security-sensitive behaviour.
- External integration limitations.

Avoid comments that simply repeat the code.

Public functions and classes should receive concise docstrings when their contracts are not self-evident.

Keep comments synchronized with implementation.

Do not retain commented-out implementations or obsolete debugging code.

## 3. Backend Engineering Standards

### Python

Use:

- Python type annotations.
- PEP 8 conventions.
- Ruff for linting and formatting.
- Mypy for static type checking.
- Pydantic for request and configuration validation.
- Explicit SQLAlchemy session boundaries.

Requirements:

- Use Decimal for monetary calculations.
- Use timezone-aware datetime values.
- Avoid broad exception handling without a clear purpose.
- Translate expected domain failures through centralized error handling.
- Preserve exception causes for internal diagnostics.
- Never expose internal exceptions to API consumers.
- Keep routers free from business orchestration.
- Keep repository operations free from independent transaction commits.

Use typed dependency contracts where they provide meaningful value.

Do not use Any merely to suppress type-checking errors.

### Backend Quality Commands

From backend/:

    uv run ruff check .
    uv run ruff format --check .
    uv run mypy app
    uv run pytest

Apply formatting when necessary:

    uv run ruff format .

Exact configuration and exclusions must be defined in pyproject.toml.

## 4. Frontend Engineering Standards

Use:

- TypeScript with strict checking.
- Functional React components.
- Feature-oriented organization.
- ESLint and Prettier.
- Semantic HTML.
- Tailwind and shared design tokens.

Requirements:

- Avoid unnecessary use of any.
- Keep server state in TanStack Query.
- Keep authentication state in its designated provider.
- Keep transient interaction state local.
- Centralize HTTP request handling.
- Separate API response types from presentation-specific models where necessary.
- Avoid business-critical decisions based exclusively on frontend state.
- Use stable resource identifiers as React list keys.
- Clean up subscriptions and asynchronous effects.
- Avoid unnecessary useEffect, memoization, and global state.

Do not introduce Redux or another global state framework without an approved requirement.

### Frontend Quality Commands

From frontend/:

    npm run lint
    npm run format:check
    npm run typecheck
    npm run test
    npm run build

Configure corresponding package.json scripts during frontend initialization.

## 5. Dependency Management

### Approved Runtime Baseline

| Component | Target version |
|---|---|
| Python | 3.12 |
| Node.js | 24 LTS (demo build baseline; previously 20.17.0) |
| PostgreSQL | 17 |
| Python package manager | uv |
| JavaScript package manager | npm |

Verify compatibility before locking actual versions. Selected frontend pins are
recorded in ARCHITECTURE.md Section 2.

Record installed and verified versions in README.md.

### Backend Dependencies

Maintain:

    backend/pyproject.toml
    backend/uv.lock

Use:

    uv sync --locked

Separate production dependencies from development and testing dependencies.

### Frontend Dependencies

Maintain:

    frontend/package.json
    frontend/package-lock.json

Use:

    npm ci

Commit both dependency manifests and lockfiles.

### Dependency Approval

Before introducing a new dependency, evaluate:

- Whether an existing dependency already solves the problem.
- Maintenance status.
- Security considerations.
- License compatibility.
- Runtime and bundle impact.
- Integration complexity.

Obtain approval for unapproved dependencies.

Avoid unnecessary package upgrades during unrelated feature work.

Do not apply automatic breaking dependency upgrades without reviewing their consequences.

Use available dependency security checks and document meaningful unresolved findings.

## 6. Git Repository Strategy

Repository name:

    Passora

Approved repository: https://github.com/Amit-Saw/Passora.git.
Local initialization on main and origin configuration are authorized for SET-001.
Commits and pushes require separate authorization.

Do not copy another application's implementation or development history.

### Branching Model

    main
      |
      +-- feature/authentication
      +-- feature/event-management
      +-- feature/booking
      +-- feature/inventory
      +-- feature/customer-ui
      +-- feature/admin-ui
      +-- chore/ci-configuration
      +-- fix/booking-validation

Use short-lived branches representing coherent tasks or approved workstreams.

Main must contain reviewed, passing functionality.

Feature branches may temporarily contain genuine RED commits.

Do not merge a branch while its final state contains failing required tests.

Apply the endpoint protection gates in PLAN.md Section 1 before integration into
main. Incremental task milestones on feature branches do not waive those gates.

### Branch Integration

Use merge commits to preserve meaningful development history.

Do not squash genuine TDD milestones.

Do not rewrite existing shared history without explicit approval.

Illustrative workflow:

    git switch main
    git pull --ff-only origin main
    git switch -c feature/booking

    # Implement authorized TDD milestones.

    git status
    git diff
    git log --oneline

After review and authorization:

    git push -u origin feature/booking

Create and review the pull request.

Merge using the merge-commit strategy after applicable checks pass.

If integrating locally is explicitly approved:

    git switch main
    git merge --no-ff feature/booking

Do not execute pushes or merges without authorization.

## 7. Commit Conventions

Use Conventional Commits.

Format:

    type(scope): concise description

| Type | Purpose |
|---|---|
| feat | New functionality |
| fix | Behaviour correction |
| test | New or improved tests |
| refactor | Behaviour-preserving structural improvement |
| docs | Documentation |
| chore | Repository maintenance |
| build | Build or dependency configuration |
| ci | Continuous integration configuration |
| perf | Verified performance improvement |
| style | Formatting-only changes |

Examples:

    test(auth): define duplicate email rejection
    feat(auth): enforce normalized email uniqueness
    test(booking): define insufficient inventory behaviour
    feat(booking): enforce available seat validation
    refactor(events): simplify event search composition
    fix(inventory): prevent concurrent seat restoration
    docs(readme): document local setup
    ci(backend): configure PostgreSQL integration tests

### Commit Quality

Each commit should:

- Represent one meaningful change.
- Have a descriptive message.
- Avoid unrelated modifications.
- Preserve required AI attribution.
- Contain only intentionally staged files.
- Reflect actual development activity.

Do not commit after every function.

Do not combine an entire workstream into one oversized commit.

Do not create artificial commits to meet a numerical target.

### Before Committing

Review:

    git status --short
    git diff
    git diff --cached
    git diff --cached --check

Stage specific files where practical.

Avoid blindly staging unrelated changes.

Never commit credentials, generated dependencies, temporary databases, or sensitive logs.

## 8. TDD History Preservation

Follow the detailed TDD process in TESTING.md.

Expected history:

    test(booking): define successful reservation behaviour
    feat(booking): persist reservation and deduct inventory
    test(booking): define insufficient inventory rejection
    feat(booking): reject unavailable ticket quantities
    refactor(booking): simplify reservation orchestration

RED commits must represent genuinely executed failing behaviour tests.

GREEN commits must contain the implementation that satisfies those tests.

REFACTOR commits are required only when meaningful structural improvements occur.

Do not:

- Manufacture historical RED commits.
- Backdate commits.
- Rewrite development history to simulate TDD.
- Remove valid tests to obtain passing results.
- Squash meaningful test-first development history.
- Represent planned tests as executed tests.

Commit permanent tests, fixtures, factories, mocks, and testing configuration.

Generated test reports are handled according to TESTING.md.

## 9. AI Co-Author Attribution

Every commit containing AI-assisted work must include accurate co-author attribution using the actual AI tool and a verified, provider-controlled email address.

This applies to:

- Application implementation.
- Tests and fixtures.
- Boilerplate generation.
- Documentation.
- Debugging and defect correction.
- Refactoring.
- Configuration.
- CI/CD workflows.

Git author and co-author rules:

- Keep Amit-Saw as the Git author.
- AI tools appear only as co-authors.
- Never use AI@users.noreply.github.com.
- Never attribute contributions to an unrelated GitHub account.

Verified co-author identities:

| AI tool | Co-author trailer |
|---|---|
| Codex | `Co-authored-by: Codex <noreply@openai.com>` |
| OpenCode | `Co-authored-by: OpenCode <noreply@opencode.ai>` |

Record the actual model in prompts/INDEX.md. Do not attribute OpenCode assistance to
Codex. Attribute Codex only if it actually contributes in a separate recorded session.

ChatGPT has no approved verified co-author identity. If it materially contributes,
omit its trailer, record the limitation in prompts/INDEX.md, and request direction.

If any contributing tool has no verified provider-controlled identity, omit its
trailer, record the tool/model and limitation in prompts/INDEX.md, and request
direction. Do not invent an address or reuse another tool's identity.

When multiple AI tools materially contribute, include only their verified trailers.

### Commit Message Format

Preserve two empty lines before the co-author trailer block.

Illustrative commit message:

    feat(booking): implement atomic ticket reservation


    Co-authored-by: OpenCode <noreply@opencode.ai>

A commit body may be included when useful:

    feat(booking): implement atomic ticket reservation

    Persist confirmed reservations and update available seats
    within one service-owned transaction.


    Co-authored-by: OpenCode <noreply@opencode.ai>

Use a commit-message file or editor when necessary to preserve the required formatting.

Example:

    git commit --cleanup=verbatim -F /path/to/commit-message.txt

The temporary message file must not be committed.

### Attribution Verification

Inspect the resulting commit:

    git log -1 --format='%an <%ae>%n%B'

Review historical attribution before release. Reject commits that use
AI@users.noreply.github.com, unverified addresses, or an unrelated GitHub account.

A local commit-message helper may be introduced to reduce accidental omissions.

Any helper must preserve accurate attribution rather than automatically claiming AI involvement in every commit.

Do not misattribute human-only work.

## 10. AI Conversation Preservation

Maintain complete AI conversation records under:

    prompts/

Use prompts/INDEX.md as the navigation and traceability document.

Preserve every relevant AI session through:

- Original conversation exports.
- Original saved conversation files.
- Accessible public conversation share links.

Do not replace full conversations with summaries.

Do not rewrite, selectively remove, or reorganize conversation content to improve its appearance.

Permitted redactions:

- Credentials and tokens.
- Personal information.
- Sensitive local filesystem paths.

If a tool cannot export or share its conversation, preserve the complete available conversation verbatim and identify the tool.

Organize records by feature or development milestone.

Example:

    prompts/
    |-- INDEX.md
    |-- 001-project-planning/
    |-- 002-backend-foundation/
    |-- 003-authentication/
    |-- 004-event-management/
    |-- 005-booking/
    |-- 006-inventory/
    |-- 007-frontend/
    `-- 008-release-verification/

Directory names are organizational suggestions.

Preserve original export formats and filenames where practical.

Do not convert exported records into rewritten Markdown summaries.

Review records for sensitive information before publishing.

### AI Usage Documentation

README.md must contain a section titled:

    My AI Usage

Document:

- AI tools actually used.
- Development activities supported by AI.
- Representative implementation decisions.
- Human review and verification performed.
- Incorrect or unsuitable AI suggestions encountered.
- How those suggestions were corrected.
- Lessons learned and limitations.

Do not invent AI mistakes, contributions, or reflections.

Maintain concise usage notes during development to support an accurate final account.

## 11. Human Review and Approval

Follow the authorization boundaries defined in AGENTS.md.

### Task-Level Workflow

    Approve task and scope
        -> Confirm applicable decisions
        -> Authorize routine commits if desired
        -> Implement and verify
        -> Review changes and results
        -> Approve completion
        -> Approve integration when applicable

Routine coding, testing, and in-scope refactoring may proceed within an approved task.

Routine commits may proceed only when explicitly pre-authorized for that task.

### Review Checklist

Before approving a change, verify:

- Implementation matches the approved requirement.
- Code is understandable and appropriately structured.
- Tests verify meaningful behaviour.
- Security and authorization boundaries are preserved.
- Transaction ownership remains correct.
- No unrelated changes are introduced.
- New dependencies are approved.
- Documentation remains accurate.
- AI contributions are attributed.
- Known limitations are disclosed.

The human owner must understand the implementation sufficiently to explain its behaviour and major trade-offs.

AI review supplements human review; it does not replace it.

## 12. Environment Configuration

Maintain three isolated environments.

| Environment | Purpose |
|---|---|
| Development | Local implementation and manual testing |
| Test | Automated verification and isolated test data |
| Production | Deployed application |

Use Pydantic Settings for backend configuration.

Validate required settings during startup.

Fail safely when critical configuration is missing.

### Backend Configuration

Backend environment variable names (canonical JWT names approved in API_CONTRACT.md):

    APP_ENV
    DATABASE_URL
    TEST_DATABASE_URL
    JWT_SECRET
    JWT_ALGORITHM
    ACCESS_TOKEN_EXPIRE_MINUTES
    CORS_ALLOWED_ORIGINS
    LOG_LEVEL

Additional P1 configuration:

    RATE_LIMIT_ENABLED
    RATE_LIMIT_MAX_REQUESTS
    RATE_LIMIT_WINDOW_SECONDS

Exact values and parsing rules must follow API_CONTRACT.md.

### Frontend Configuration

    VITE_API_BASE_URL

Only public configuration may use the VITE_ prefix.

Vite environment variables are included in the browser-facing application.

Never place secrets in frontend environment variables.

### Environment Files

Maintain safe templates:

    .env.example
    backend/.env.example
    frontend/.env.example

The root template supports shared Docker Compose configuration where applicable.

Credentials and secrets in committed templates must be placeholders only.
Non-secret configuration may contain the approved local values.

Create application-specific examples when their applications are initialized;
do not create empty application directories during SET-001.

Never commit actual environment files containing credentials.

Production secrets must be supplied through the hosting provider's environment configuration.

## 13. Git Ignore and Repository Hygiene

Exclude:

    .env
    .env.*
    !.env.example

    .venv/
    __pycache__/
    *.py[cod]
    .pytest_cache/
    .mypy_cache/
    .ruff_cache/

    node_modules/
    dist/
    coverage/

    reports/
    playwright-report/
    test-results/

    *.log
    *.dump
    *.bundle

    .idea/
    .DS_Store
    Thumbs.db

Adjust patterns to the actual repository structure.

Explicitly preserve required files that would otherwise match broad ignore rules.

Commit:

- Application source code.
- Permanent tests.
- Dependency manifests and lockfiles.
- Alembic migrations.
- Environment examples.
- Docker configuration.
- CI workflows.
- Project documentation.
- Approved application screenshots.
- Preserved AI conversation records.

Do not ignore migration files, test source code, or required build configuration.

## 14. Local Development Infrastructure

### P0 Development Model

Run PostgreSQL through Docker Compose.

Run backend and frontend natively during development.

    Developer machine
        |
        +-- FastAPI development server
        +-- Vite development server
        +-- Docker PostgreSQL development database
        `-- Docker PostgreSQL test database

Use separate databases and credentials for development and automated testing.

Approved local ports:

| Service | Port |
|---|---:|
| Frontend | 5173 |
| Backend | 8000 |
| Development PostgreSQL | 5432 |
| Test PostgreSQL | 5433 |

Request approval for port changes needed to resolve local conflicts.

### Intended Startup Commands

From repository root:

    docker compose up -d postgres postgres-test

From backend/:

    uv sync --locked
    uv run alembic upgrade head
    uv run uvicorn app.main:app --reload

From frontend/:

    npm ci
    npm run dev

Service names and commands must be verified against actual configuration.

Document the test database migration procedure separately.

Do not run development migrations against the test or production database accidentally.

### Data Persistence

Use a named Docker volume for development PostgreSQL data.

Test data must remain isolated and disposable.

Do not remove persistent development volumes without explicit approval.

The following command is destructive:

    docker compose down -v

Use it only after confirming the affected environment and obtaining authorization.

## 15. Full-Stack Docker Configuration [P1]

Target files:

    backend/Dockerfile
    backend/.dockerignore
    frontend/Dockerfile
    frontend/.dockerignore
    compose.yaml

### Backend Container

- Use an appropriate Python 3.12 base image.
- Install locked production dependencies.
- Exclude development caches and local credentials.
- Run the application as a non-root user.
- Configure the application host and port.
- Provide health checks where appropriate.
- Avoid embedding database credentials in the image.

### Frontend Container

Use a multi-stage build:

    Node build stage
        -> Install locked dependencies
        -> Build production assets
        -> Static web server runtime

A lightweight Nginx runtime is the proposed default.

Configure SPA route fallback so direct navigation to frontend routes works.

### Docker Compose

Services:

    postgres
    postgres-test
    backend
    frontend

Requirements:

- Isolated test database.
- Named development data volume.
- Explicit environment configuration.
- Appropriate health checks.
- Database readiness before dependent operations.
- Controlled migration execution.
- No unnecessary publicly exposed database ports in production.

Use Compose profiles or equivalent configuration to distinguish native development from full-stack container execution.

### Container Verification

    docker compose config
    docker compose build
    docker compose up -d
    docker compose ps
    docker compose logs

Verify actual application connectivity and workflows.

Do not treat successful container startup alone as proof of functional correctness.

## 16. Continuous Integration [P1]

Use GitHub Actions.

Proposed workflow files:

    .github/workflows/ci.yml
    .github/workflows/deploy.yml

The deployment workflow is optional and depends on hosting integration.

### CI Triggers

- Pull requests targeting main.
- Pushes to main.
- Manual execution when useful.

Do not expose production secrets to untrusted pull-request workflows.

### Backend Job

    Checkout repository
        -> Configure Python and uv
        -> Install locked dependencies
        -> Start PostgreSQL service
        -> Apply test migrations
        -> Run Ruff lint
        -> Run Ruff formatting check
        -> Run Mypy
        -> Run Pytest
        -> Generate coverage and test reports

Execute real PostgreSQL integration and concurrency tests.

Use dedicated test configuration.

### Frontend Job

    Checkout repository
        -> Configure Node.js
        -> Install locked dependencies
        -> Run ESLint
        -> Run Prettier check
        -> Run TypeScript checks
        -> Run Vitest
        -> Generate coverage
        -> Build production assets

### E2E Job

Execute when Playwright integration is available.

    Prepare isolated PostgreSQL
        -> Apply migrations
        -> Seed required test data
        -> Start backend
        -> Start frontend
        -> Verify readiness
        -> Execute Playwright journeys
        -> Upload applicable reports and failure artifacts

### CI Quality Gates

Required jobs must fail when their checks fail.

Do not use continue-on-error to hide required verification failures.

Coverage gates should be introduced progressively during development.

Before release:

- Backend statement coverage must meet the approved 85% threshold.
- Frontend coverage should meet the 75% target.
- Critical service coverage should approach or exceed 95%.

Any decision to make frontend coverage a strict merge-blocking threshold requires confirmation.

Configure branch protection and required status checks where supported.

CI artifacts may contain generated test reports, coverage reports, and Playwright failure evidence.

Do not publish artifacts containing secrets or sensitive data.

### CI Security

- Use minimum necessary workflow permissions.
- Prefer trusted GitHub Actions.
- Pin third-party actions to reviewed immutable commit SHAs where practical.
- Do not print secrets.
- Avoid unsafe execution of untrusted pull-request content.
- Review workflow changes before merging.

## 17. Deployment Strategy [P1]

Approved target hosting architecture:

| Component | Target provider |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| PostgreSQL | Neon |
| Source repository | GitHub |

These providers are selected targets, not provisioned infrastructure.

Verify current availability, supported runtimes, pricing, and resource limitations before deployment.

Target zero hosting cost where feasible.

Do not provision paid resources without explicit approval.

### Deployment Topology

    Browser
       |
       | HTTPS
       v
    Vercel frontend
       |
       | HTTPS REST API
       v
    Render backend
       |
       | Encrypted database connection
       v
    Neon PostgreSQL

Production configuration must remain separate from development and test environments.

### Deployment Preconditions

- Reviewed main branch.
- Required CI checks pass when CI is implemented.
- Production build succeeds.
- Database migrations are verified.
- Production secrets are configured.
- Explicit CORS origins are configured.
- Hosting costs and limitations are approved.
- Rollback approach is understood.
- Human deployment approval is obtained.

Do not enable unrestricted automatic production deployment from unreviewed branches.

### Deployment Sequence

1. Provision approved PostgreSQL environment.
2. Configure secure database connectivity.
3. Configure backend environment variables.
4. Execute approved database migrations.
5. Deploy the backend.
6. Verify backend readiness.
7. Configure frontend API base URL.
8. Deploy the frontend.
9. Verify frontend HTTPS and SPA routing.
10. Verify production CORS configuration.
11. Execute approved production smoke tests.
12. Record verified deployment URLs.

Use a dedicated migration step rather than allowing every application instance to run migrations independently.

### Production Smoke Tests

Verify:

- Frontend loads successfully.
- Backend is reachable.
- Registration and login operate.
- Protected endpoints reject unauthorized requests.
- Event discovery works.
- Booking and cancellation operate using controlled demo data.
- Administrative access remains restricted.
- No sensitive errors are exposed.

Do not perform destructive testing against real production data.

## 18. Database Migration Operations

Alembic is the authoritative schema migration mechanism.

Every approved schema change requires a migration.

Typical development commands:

    uv run alembic revision --autogenerate -m "description"
    uv run alembic upgrade head
    uv run alembic current
    uv run alembic history

Review autogenerated migrations before execution.

Check:

- Data type changes.
- Constraints and indexes.
- Existing data compatibility.
- Potential data loss.
- Upgrade ordering.
- Rollback implications.

Do not use ORM create_all as a replacement for production migrations.

### Production Migration Rules

- Verify the target database.
- Review migration SQL and expected impact.
- Confirm backup or recovery availability.
- Execute migrations once through a controlled process.
- Verify the resulting schema revision.
- Stop deployment if migration execution fails.

Never run an unreviewed destructive migration against production.

## 19. Operational Health and Observability [P1]

### Health Endpoints

Implement the approved liveness and readiness contracts.

Liveness:

- Indicates whether the application process is responsive.
- Does not depend on database connectivity.

Readiness:

- Indicates whether the application can serve requests.
- Verifies required database connectivity.
- Returns safe failure information.

Do not expose credentials, connection strings, or internal infrastructure details.

### Structured Logging

Include where applicable:

- Timestamp.
- Log level.
- Request identifier.
- HTTP method.
- Route template.
- Response status.
- Request duration.
- Safe operation context.

Use structured JSON logs in production where supported.

Development logs may remain human-readable.

Do not log:

- Passwords.
- Password hashes.
- Authorization headers.
- JWT access tokens.
- Database credentials.
- Complete sensitive request bodies.
- Unnecessary personal information.

### Monitoring

Initially use hosting-provider logs and available operational metrics.

Monitor:

- Application availability.
- HTTP 5xx errors.
- Request latency.
- Database connectivity failures.
- Unexpected transaction failures.
- Authentication abuse indicators.

Do not introduce external monitoring infrastructure without a demonstrated need.

## 20. Demo Data and Administrator Provisioning

Use the approved secure administrator CLI.

Do not embed a permanent administrator password in source code.

Supply credentials through secure interactive input or approved environment configuration.

Demo data seeding [P1] should:

- Be explicitly invoked.
- Be repeatable without unintended duplicates.
- Use synthetic users and events.
- Generate future event dates.
- Preserve inventory consistency.
- Avoid destructive replacement of existing data.

Do not automatically seed production on every application startup.

Publicly shared demo credentials require explicit approval and an appropriate isolation strategy.

## 21. Security Hygiene

### Secrets

- Keep credentials outside source code.
- Use strong environment-provided JWT secrets.
- Maintain separate credentials for each environment.
- Restrict production database access.
- Review Git changes for accidental secret exposure.
- Review AI transcripts before publishing.

If a secret is accidentally committed:

1. Stop further publication.
2. Revoke or rotate the exposed credential.
3. Identify affected commits and artifacts.
4. Request approval for any history remediation.
5. Verify that replacement credentials are not exposed.

Deleting a secret from the latest commit does not remove it from previous history.

### Application Security

Follow API_CONTRACT.md for authentication and authorization requirements.

Engineering verification must additionally ensure:

- Parameterized database operations.
- Safe error handling.
- Explicit CORS configuration.
- HTTPS in deployed environments.
- Validated configuration.
- No production debug behaviour.
- No unnecessary public database access.
- No credentials embedded in container images.
- Appropriate dependency security review.

Do not expose internal administrative or diagnostic functionality unnecessarily.

## 22. Rollback and Incident Handling

### Application Rollback

If a deployment introduces a serious defect:

1. Identify the affected deployment.
2. Stop further rollout.
3. Review logs and verification evidence.
4. Confirm database compatibility with the previous application version.
5. Restore the previous verified application deployment when safe.
6. Verify critical workflows.
7. Record the incident and corrective action.

### Database Rollback

Database rollback is not equivalent to application rollback.

Before downgrading a migration, evaluate:

- Whether downgrade is implemented.
- Whether existing data would be lost.
- Whether the previous application supports the current schema.
- Whether a verified backup is available.
- Whether a corrective forward migration is safer.

Prefer compatible forward corrections when appropriate.

Do not execute destructive downgrades without explicit approval.

### Incident Record

    Incident:
    Affected version:
    Observed symptoms:
    Root cause:
    Impact:
    Corrective action:
    Verification:
    Remaining limitations:

Record actual incidents only.

Do not manufacture operational history.

## 23. Release Preparation

Follow REL-001 and REL-002 in PLAN.md.

### Repository Audit

Execute:

    git status --short
    git log --oneline --graph --all
    git log --format=full
    git ls-files

Verify:

- Working tree is clean.
- Required files are committed.
- Permanent test code is present.
- Meaningful TDD history is preserved.
- AI attribution is accurate.
- No secrets or unintended generated files are tracked.
- Documentation reflects actual functionality.

Review the full history for accidental credential exposure where practical.

### Fresh-Clone Verification

Clone the repository into a separate clean directory.

Verify:

- Dependency installation from lockfiles.
- Environment setup using examples.
- PostgreSQL startup.
- Database migrations.
- Administrator provisioning.
- Backend startup.
- Frontend startup.
- Test execution.
- Production build.

Do not rely on undocumented local files or pre-existing database state.

Record any platform-specific setup limitations.

### Release Tag

Proposed initial release:

    v1.0.0

After human approval:

    git tag -a v1.0.0 -m "Passora initial release"

Push the tag only after authorization:

    git push origin v1.0.0

Do not tag an unverified release candidate as a completed production release.

## 24. Final Release Packaging

### Public Repository

Verify that the intended repository:

- Is accessible to its intended audience.
- Contains the final source code.
- Contains complete tests and migrations.
- Contains setup documentation.
- Contains required AI conversation records.
- Preserves meaningful Git history.

Confirm remote configuration:

    git remote -v

### Git Bundle

Create the bundle after all required changes have been committed.

Use the approved full-name filename.

Example command:

    git bundle create <full-name>.bundle --all

Verify:

    git bundle verify <full-name>.bundle

List included references:

    git bundle list-heads <full-name>.bundle

Perform an additional clone verification where practical:

    git clone <full-name>.bundle passora-bundle-check

A Git bundle includes committed Git objects and references.

It does not include uncommitted changes, ignored local files, or external services.

Do not commit the generated bundle into its own repository.

### Source Archive

If requested, create a clean source archive from the approved release reference.

Example:

    git archive \
        --format=zip \
        --prefix=passora/ \
        --output=passora-v1.0.0.zip \
        v1.0.0

A source archive does not preserve Git history and is not a replacement for a Git bundle.

### Final Release Record

    Repository URL:
    Release tag:
    Final commit SHA:
    Git bundle filename:
    Bundle verification result:
    Source archive, if generated:
    Frontend deployment URL, if deployed:
    Backend deployment URL, if deployed:
    Test summary:
    Known limitations:
    Human release approval:

Populate only with verified values.

## 25. Proposed Defaults Requiring Confirmation

| Item | Proposed default |
|---|---|
| Backend formatting | Ruff formatter |
| Python line length | 88 characters |
| Frontend formatting | Prettier |
| Frontend indentation | Two spaces |
| Remaining environment parsing/defaults | Section 12; JWT names already approved |
| Environment template layout | Root and application-specific examples |
| Full-stack frontend container | Nginx static runtime |
| Compose service names | postgres, postgres-test, backend, frontend |
| CI workflow organization | One CI workflow with separate jobs |
| Dependency caching | Lockfile-based CI caching |
| Production logging | Structured JSON |
| Deployment execution | Explicitly approved release |
| Release tag | v1.0.0 |
| Bundle filename | Approved full-name format |

Runtime compatibility, hosting availability, costs, and exact configuration must be verified during implementation.

These defaults must not silently override approved requirements.

## 26. Engineering Definition of Done

Engineering work is complete when:

- Code follows approved architectural boundaries.
- SOLID and clean code principles are applied pragmatically.
- Required tests and quality checks pass.
- Meaningful Git history is preserved.
- AI contributions are accurately attributed.
- Complete AI conversation records are maintained.
- Dependencies and runtime configuration are reproducible.
- No secrets are committed.
- Database migrations are verified.
- Fresh-clone setup succeeds.
- Applicable CI and deployment checks pass.
- Known limitations are documented.
- Release artifacts are verified.
- Human approval is obtained.

A maintainable, understandable, and verifiable implementation takes precedence over unnecessary architectural sophistication.
