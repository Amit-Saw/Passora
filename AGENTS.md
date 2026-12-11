# AGENTS.md — Passora Engineering Guidelines

## 1. Project Overview

Passora is a full-stack event ticket booking platform supporting event discovery, ticket reservations, cancellation, inventory management, and administrative operations.

The project follows a backend-first development approach, modular monolith architecture, Test-Driven Development (TDD), and incremental delivery.

OpenCode is the current primary development agent, using OpenAI GPT-6 Astra (openai/gpt-6-astra). Record the actual tool and model for each session if they change. The human developer retains ownership of product decisions, architectural changes, reviews, and releases.

Prioritize correctness, simplicity, security, maintainability, and reproducibility.

## 2. Documentation and Context Management

| Document | Authoritative responsibility |
|---|---|
| AGENTS.md | Agent instructions and execution boundaries |
| docs/REQUIREMENTS.md | Functional requirements, business rules, validation, and scope |
| docs/ARCHITECTURE.md | Technology stack, system design, module structure, and architectural decisions |
| docs/DATABASE.md | Schema, constraints, relationships, transactions, and concurrency |
| docs/API_CONTRACT.md | Endpoints, schemas, errors, authentication, and security |
| docs/FRONTEND.md | Design system, pages, components, interactions, and state management |
| docs/TESTING.md | Testing strategy, scenarios, coverage, and verification |
| docs/PLAN.md | Implementation tasks, priorities, dependencies, and progress |
| docs/ENGINEERING.md | Coding standards, Git, AI governance, CI/CD, and deployment |
| README.md | Project overview, setup, results, AI usage, and delivery |
| prompts/INDEX.md | Preserved AI conversation records |

Always read this file and the assigned task in PLAN.md before implementation. Load only relevant sections from specialized documents.

Do not repeatedly read unrelated documentation, complete conversation histories, or the entire codebase.

Explicit human instructions and approved project requirements take precedence over implementation preferences. Report conflicting specifications instead of silently resolving them.

### Execution Efficiency

- Load only documentation sections relevant to the current task.
- Do not repeat completed audits or checks unless changes or new evidence justify them.
- Execute approved tasks directly; minimize tool calls and explanations.
- Request approval for significant decisions, blockers, and explicitly restricted operations.
- Update PLAN.md incrementally rather than rewriting it.
- Preserve original conversation records without repeatedly rereading transcripts.
- Prioritize working software over additional planning while maintaining genuine TDD, SOLID principles, Git attribution, and progress tracking.
- Limit task completion reports to 150 words.

## 3. Engineering Principles

Apply engineering principles pragmatically rather than introducing unnecessary abstractions.

### SOLID

- Single Responsibility: Each module, class, and function should have a focused responsibility.
- Open/Closed: Prefer extensible designs without unnecessary modification of stable components.
- Liskov Substitution: Implementations must preserve the behavioural contracts of their abstractions.
- Interface Segregation: Keep interfaces focused on actual consumer requirements.
- Dependency Inversion: Business logic should not depend directly on infrastructure implementation details where meaningful abstraction is justified.

### Additional Principles

- KISS: Prefer the simplest correct implementation.
- DRY: Eliminate meaningful duplication without premature abstraction.
- YAGNI: Do not implement speculative functionality.
- Separation of Concerns: Separate HTTP handling, business logic, persistence, and presentation.
- Composition over Inheritance: Prefer small, composable components.
- Fail Fast: Validate invalid inputs and unsupported operations early.
- Explicit over Implicit: Make dependencies, transaction boundaries, and business decisions clear.
- Secure by Default: Restrict access unless explicitly authorized.

Use descriptive naming, appropriate type annotations, cohesive functions, and comments explaining non-obvious decisions rather than obvious syntax.

Detailed conventions belong in ENGINEERING.md.

## 4. Architectural Boundaries

Maintain a feature-based modular monolith.

Backend dependency flow:

    Router -> Service -> Repository -> Database

- Routers handle HTTP requests, validation integration, and responses.
- Services enforce business rules and own transaction boundaries.
- Repositories handle persistence without independently committing transactions.
- Frontend components consume backend APIs through a centralized integration layer.
- The backend is authoritative for pricing, inventory, authorization, and booking eligibility.

Use the approved technology stack in ARCHITECTURE.md.

Do not introduce microservices, distributed infrastructure, unnecessary design patterns, or unapproved dependencies.

## 5. Critical Engineering Constraints

- Prevent overselling and duplicate inventory restoration.
- Preserve atomic booking and cancellation transactions.
- Maintain historical booking prices and records.
- Enforce role-based authorization and resource ownership on the backend.
- Use exact decimal monetary calculations and timezone-aware UTC timestamps.
- Maintain database constraints and versioned migrations.
- Never expose credentials, access tokens, or internal exception details.
- Never replace completed API integration with hardcoded frontend data.
- Preserve backward compatibility with approved API contracts.

Consult REQUIREMENTS.md, DATABASE.md, and API_CONTRACT.md for precise rules.

## 6. Task Execution Workflow

Execute one approved task at a time.

1. Read the task, acceptance criteria, dependencies, and relevant specifications.
2. Inspect affected code, tests, and Git status.
3. Identify implementation boundaries and potential blockers.
4. Follow the TDD workflow for behavioural changes.
5. Implement the smallest complete solution.
6. Run relevant tests and applicable quality checks.
7. Review the diff for correctness, security, and maintainability.
8. Create authorized commits with accurate AI attribution.
9. Update task progress and relevant documentation.
10. Report results and stop before starting the next task.

Preserve unrelated human changes. Do not expand task scope without approval.

## 7. Test-Driven Development

Use genuine Red-Green-Refactor cycles for business functionality.

| Phase | Required action |
|---|---|
| RED | Write a meaningful test and verify failure for the intended reason |
| GREEN | Implement the minimum correct functionality and verify passing tests |
| REFACTOR | Improve structure without changing behaviour; rerun tests |

Preserve meaningful RED and GREEN commits separately. Create REFACTOR commits only when actual improvements exist.

Testing rules:

- Write behavioural tests before their corresponding implementation.
- Test successful operations, invalid input, authorization, edge cases, and failure paths.
- Use real PostgreSQL for database-specific integration and concurrency tests.
- Prefer deterministic tests, isolated data, and controllable clocks.
- Never weaken valid assertions merely to obtain passing tests.
- Never manufacture TDD history, test results, or coverage.
- Commit all permanent test code, fixtures, mocks, and testing configuration.
- Keep temporary databases, caches, and generated coverage directories out of Git.

Configuration and documentation tasks require appropriate verification, not artificial TDD cycles.

Detailed scenarios and coverage targets belong in TESTING.md.

## 8. Git and Commit Policy

Commit after meaningful behavioural milestones, not after every individual function.

Example:

    test(booking): define insufficient inventory behaviour
    feat(booking): enforce ticket availability
    refactor(booking): simplify inventory validation

Use short-lived feature branches and Conventional Commits.

Preserve genuine development history. Do not squash TDD commits or rewrite published history without approval.

Failing RED commits may exist in feature branch history, but only verified, passing functionality may be merged into main.

Endpoint completion and main-branch integration must satisfy the protection gates in docs/PLAN.md Section 1. A passing happy-path milestone does not establish endpoint completeness.

When a task includes explicit commit authorization, routine RED, GREEN, and REFACTOR commits may proceed without separate approval. Otherwise, request approval before committing.

Every AI-assisted commit must include accurate co-author attribution using the actual AI tool and a verified, provider-controlled email address.

- Keep Amit-Saw as the Git author.
- Never use AI@users.noreply.github.com.
- Never attribute contributions to an unrelated GitHub account.
- For Codex: `Co-authored-by: Codex <noreply@openai.com>`
- For OpenCode: `Co-authored-by: OpenCode <noreply@opencode.ai>`
- If no verified provider-controlled identity exists for a contributing tool, omit its trailer, record the tool/model and limitation in prompts/INDEX.md, and request direction. Do not invent an address.

Example commit message with two blank lines before the trailer:

    feat(auth): implement user registration


    Co-authored-by: OpenCode <noreply@opencode.ai>

Attribute other contributing AI tools only when a verified provider-controlled identity is available.

Follow ENGINEERING.md for detailed Git procedures.

## 9. AI Governance

Preserve complete AI conversations using original exports, saved transcripts, or approved public share links in prompts/.

If export is unavailable, preserve the complete conversation and identify the AI tool.

Do not replace original conversations with summaries. Redact only credentials, personal information, and sensitive local paths.

Maintain prompts/INDEX.md with conversation references and contribution details.

Record actual AI usage throughout development. The README must contain a truthful, human-reviewed "My AI Usage" section.

AI-generated code must satisfy the same quality, testing, security, and review standards as manually written code.

## 10. Human Approval Boundaries

| Operation | Approval required |
|---|---|
| Routine implementation within an approved task | No |
| Writing and executing tests | No |
| In-scope refactoring | No |
| Routine commits explicitly authorized for the task | No |
| Commits without prior authorization | Yes |
| Changing requirements or expected business behaviour | Yes |
| Changing architecture or API contracts | Yes |
| Adding dependencies or unplanned schema changes | Yes |
| Changing established test expectations | Yes |
| Starting the next implementation task | Yes |
| Pushing changes or merging into main | Yes |
| Destructive file, database, or Git operations | Yes |
| Production deployment or paid infrastructure | Yes |

Never interpret silence as approval.

## 11. Delivery Priorities

- P0: Core functionality, security, data integrity, testing, responsive frontend, and reproducible setup.
- P1: Approved usability, reliability, automation, and deployment enhancements.
- P2: Optional improvements after core functionality is stable.

Follow the dependency order in PLAN.md.

If time becomes constrained, recommend deferring optional enhancements rather than compromising correctness or engineering integrity.

Do not introduce functionality outside the approved scope.

## 12. Definition of Done

A task is complete when all applicable conditions are satisfied:

- [ ] Acceptance criteria are met.
- [ ] Genuine TDD milestones are preserved.
- [ ] Relevant automated tests pass.
- [ ] Applicable linting, formatting, and type checks pass.
- [ ] Security, data integrity, and API contracts are preserved.
- [ ] Code is readable and follows established engineering principles.
- [ ] Relevant documentation and task progress are updated.
- [ ] AI contributions and conversation records are preserved.
- [ ] Commits contain accurate attribution.
- [ ] Human review and completion approval are obtained.

Mark non-applicable conditions explicitly. Never mark unverified work as complete.

## 13. Failure Handling and Reporting

When encountering a blocker, identify the root cause, preserve relevant evidence, and propose the smallest justified correction.

Do not suppress valid errors, disable security controls, remove tests, or make repeated speculative changes.

Use the following concise format at task completion or approval checkpoints:

    Task ID:
    Status:
    Implementation summary:
    Files changed:
    Test and quality-check results:
    Commits created or proposed:
    AI contribution:
    Blockers or limitations:
    Approval required:

Report actual results only.

## 14. Initial Execution

Begin with the initialization task defined in PLAN.md.

Verify repository status, documentation completeness, runtime compatibility, development tools, dependency requirements, and secret exposure risks.

Report findings before proceeding with implementation.

## 15. Operating Principle

Understand the requirement. Write the test. Implement the simplest correct solution. Verify the behaviour. Preserve the evidence. Maintain human ownership.
