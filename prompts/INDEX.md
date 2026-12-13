# Passora — AI Conversation Index

## 1. Purpose

This directory preserves the AI conversations associated with the planning, implementation, testing, debugging, documentation, and maintenance of Passora.

The objectives are to:

- Maintain transparency regarding AI-assisted development.
- Preserve original conversations and technical discussions.
- Establish traceability between AI assistance, implementation tasks, and Git commits.
- Support human review of technical decisions.
- Document the evolution of the project.

This index provides navigation and metadata. It does not replace original conversation records.

AI governance and commit attribution requirements are defined in AGENTS.md and docs/ENGINEERING.md.

## 2. AI Tools

| Tool | Intended responsibility | Status |
|---|---|---|
| ChatGPT | Requirements analysis, planning, architecture, documentation, and technical discussions | Used |
| OpenCode with OpenAI GPT-6 Astra | Repository baseline review and configuration/documentation assistance | Used |
| OpenCode with OpenAI GPT-6 Sol | Inventory implementation and concurrency/integrity verification | Used |
| Copilot SDK in VS Code | UI-001 frontend foundation implementation and verification | Used |
| Copilot SDK in VS Code | UI-002 authentication interface implementation and verification | Used |

Add other AI tools only when they are actually used.

## 3. Directory Organization

Organize conversations by development session or meaningful workstream.

Proposed structure:

    prompts/
    ├── INDEX.md
    ├── 001-project-planning/
    ├── 002-project-initialization/
    ├── 003-backend-foundation/
    ├── 004-authentication/
    ├── 005-event-management/
    ├── 006-booking/
    ├── 007-cancellation/
    ├── 008-inventory-concurrency/
    ├── 009-customer-frontend/
    ├── 010-admin-frontend/
    ├── 011-testing-verification/
    ├── 012-enhancements/
    ├── 013-infrastructure-deployment/
    └── 014-release-review/

Create directories only when corresponding conversation records exist.

Do not create empty directories or fabricated session records.

Multiple sessions may belong to the same workstream.

Preserve original exported filenames and formats where practical.

## 4. Session Identification

Assign each actual AI session a unique identifier.

Format:

    AI-001
    AI-002
    AI-003

Identifiers remain unchanged after assignment.

A session may cover multiple related tasks, provided its scope remains understandable.

Suggested session title format:

    <Task ID> — <Development objective>

Examples:

    AUTH-001 — User registration implementation
    BOOK-001 — Atomic booking creation
    INV-003 — Concurrent reservation verification
    UI-004 — Event details and reservation interface

These are naming examples, not completed sessions.

Avoid opening unnecessary new conversations for individual functions or minor corrections within the same task.

Start a new session when moving to a substantially different workstream or when existing context becomes unnecessarily large.

## 5. Conversation Register

| Session ID | Tool | Topic | Task references | Record | Status |
|---|---|---|---|---|---|
| AI-001 | ChatGPT | Complete project planning and consolidated documentation | SET-001 | Share URL supplied; accessible when signed into ChatGPT; complete export pending | PENDING |
| AI-002 | OpenCode with OpenAI GPT-6 Astra | Repository baseline inspection, approved Git initialization, and documentation corrections | SET-001 | Exported 2026-12-13; see Section 18 | PENDING |
| AI-003 | OpenCode with OpenAI GPT-6 Sol | Inventory capacity, concurrency, and P0 backend readiness audit | INV-001–INV-004; Backend Completion Gate | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc; exported 2026-12-13; see Section 18 | PENDING |
| AI-004 | Copilot SDK in VS Code | UI-001 frontend foundation, tests, CI integration, and task tracking | UI-001 | Session 4f710ef6-7d7c-4dac-8adb-ac1c3d8af035; complete original export pending | PENDING |
| AI-005 | Copilot SDK in VS Code | UI-002 authentication interface, route guards, session handling, and TDD | UI-002 | Session 4f710ef6-7d7c-4dac-8adb-ac1c3d8af035; complete original export pending | PENDING |
| AI-006 | OpenCode with OpenAI GPT-6 Sol | Fictional demo catalogue metadata, seed, UI and verification | DEMO-001 | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-007 | OpenCode with SubQ Savant 1.4 Free | Frontend completion gate, P0 product audit, and release verification | Frontend Completion Gate; QA-001; REL-001 | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-008 | OpenCode with OpenAI GPT-6 Sol | UX redesign, final UI refinements, release readiness and fresh-clone validation | UX-001–UX-009; REL-002 | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-009 | OpenCode with DeepSeek V4.1 Flash Free | Original-checkout reconciliation, encrypted PostgreSQL backup/restore tooling and drill, dependency/licence/attribution review, final release documentation, and v1.0.0 tag/bundle packaging | REL-002; QA-002 readiness | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-010 | OpenCode with SubQ Savant 1.4 Free | Release publication verification, Playwright E2E and automated accessibility suite, and production backup/rehearsal planning | REL-002; QA-002; OPS-002 readiness | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-011 | OpenCode with OpenAI GPT-6 Sol (openai/gpt-6-sol) | Backup-safety RED/GREEN tests, off-site verification and retention, non-production restore procedure correction | OPS-002 readiness | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-012 | OpenCode with SubQ Savant 1.4 Free | ₹0 demo re-scope, Node 24 frontend/CI baseline, free-host configuration and local verification | OPS-002 preparation | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-013 | OpenCode with OpenAI GPT-6 Sol (openai/gpt-6-sol) | Isolated demo credential rotation, guarded remote seed RED/GREEN, Render and Neon configuration, live API QA, Vercel MFA blocker | OPS-002 deployment | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-014 | OpenCode with DeepSeek V4.1 Flash Free | Final live demo browser/API verification, QA cleanup, PR integration and Render/Vercel commit reconciliation | OPS-002 deployment | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |
| AI-015 | OpenCode with SubQ Savant 1.4 Free | Final assessment verification: local backend/frontend checks, live smoke tests with disposable accounts and cleanup, axe scans, keyboard/dialog observation, screenshots, documentation reconciliation and submission audit | OPS-002 completion; QA-002; REL-001 | OpenCode session ses_d9c0eeb55ffeffh0765OqNOjjc (continuation); exported 2026-12-13; see Section 18 | PENDING |

Release audit note (2026-12-12): no original export, accessible share link, or
complete verbatim transcript has been verified for AI-001–AI-009. Those three
remain the approved preservation methods. By explicit project-owner decision,
conversation preservation is DEFERRED, not complete, and must not block
development, release preparation, or deployment. Nothing was fabricated to
fill the gap. Other release gates and human approvals remain in force.

Preservation update (2026-12-13): the OpenCode session underlying AI-002?AI-015
was exported with the official CLI and a redacted Markdown transcript is
published at `prompts/OpenCode/ses_d9c0eeb55ffeffh0765OqNOjjc.md` (see
Section 18). The ChatGPT share link is recorded as an access reference only
(Section 19), and the Copilot sessions remain unpreserved.
These records still require owner review; nothing was marked verified.

Legacy attribution audit (2026-12-12): at the audit point, all 236 commits
across all refs retained Amit-Saw as author. 178 OpenCode trailers used the
verified `noreply@opencode.ai` address. Six older trailers (one ChatGPT, five OpenCode)
use the prohibited `AI@users.noreply.github.com` address; 48 Copilot
GitHub-account trailers have not been verified against the current
provider-controlled identity policy. Do not rewrite published history; owner
review remains open and the limitation is disclosed in README.md.

Release packaging evidence (2026-12-12): annotated tag `v1.0.0` object
`0565d11089bb5533369866ad87876e87eff0f560` points to commit `86c6c42`.
`passora-v1.0.0.bundle` is 9,051,544 bytes with SHA-256
`459c197da31f284801f53cecf3e3c58c4cf6f86c8e3334e37ab732abd13e2c32`; bundle
verification, 33 refs, a fresh clone and `git fsck --full` passed. Final CI run
`48975198834` passed on `86c6c42`. The tag is published; the bundle remains a
local verified artifact. Post-release documentation has been pushed and CI has
passed on the documentation follow-ups.

QA-002 E2E integration (2026-12-12): the Playwright suite now runs in GitHub
Actions as a Chromium/Firefox/WebKit matrix against a disposable PostgreSQL
service. Main CI run `48982026324` passed every job on `b90be0a`. Manual NVDA
screen-reader testing was not conducted; the project owner removed it from the
assessment scope on 2026-12-13 in favour of automated axe scans, keyboard/focus
verification and browser checks.

### AI-006 — Fictional Demo Catalogue

Tool: OpenCode. Model: OpenAI GPT-6 Sol (openai/gpt-6-sol).
Session: ses_d9c0eeb55ffeffh0765OqNOjjc (continuation), 2026-12-11–12.
Contribution: DEMO-001 schema/migration, explicit seed, React presentation,
test-first implementation, image/link validation, documentation.
Feature branch commits: e30d620 (backend RED), 1eb28bc (backend GREEN),
a15aea2 (frontend RED), 3fec5b1 (frontend GREEN), d3368c7 (seed
safety/regressions), and the documentation commit following this entry.
Corrective RED/GREEN commits on `feature/demo-catalogue`: 24227da
(image relevance RED), 196d34d (CI-environment seed-test GREEN), 50bed16
(verified image GREEN). The first CI run 48851725143 failed four seed
tests; the corrective run passed.
Corrective code CI run 48853727910 passed on `50bed16`, including both
backend and frontend jobs. Documentation-only follow-up is pending CI.
Human-approved category-level reuse led to main integration at
`9227d63` after feature CI run 48856256431 passed.
Main CI run 48856771018 passed on documentation commit 598d4ee. The
explicit local development seed command inserted 0 because all 60
matching demo records already existed; no production data was touched.
Original conversation export is pending; this entry is not a substitute.

### AI-003 — Inventory and Concurrency

Tool: OpenCode. Model: OpenAI GPT-6 Sol (openai/gpt-6-sol).
Session: ses_d9c0eeb55ffeffh0765OqNOjjc, 2026-12-11.
Contribution: INV-001–INV-004 implementation, PostgreSQL-backed tests,
versioned capacity constraint, P0 backend readiness audit and test-first
corrections, verification, and task progress.
Commits on `feature/inventory-gates`: 64dcda3, 5212b8b, 4d4df87,
b1cbd14, 470929b, 7cd2d48, 3262401, 5a8f7ac, 86b9f41,
a9f4483, 9fea3e9.
Backend audit TDD and correction commits: 2e58881 through dae72fd on the
same feature branch; see Git history for the intervening RED/GREEN milestones.
Human-approved merge commit: 8bb5bf3 (`feature/inventory-gates` into main);
main CI run 48794444520 passed.
The complete original conversation export/share link is not yet available;
this index entry is metadata, not a substitute for that record. Redaction and
human review are pending.

### AI-001 — Project Planning and Documentation

Tool: ChatGPT

Session period: December 2026.

Scope:

- Functional requirements and business rules.
- Technology stack selection.
- Backend and frontend architecture.
- Database schema and transaction management.
- Authentication and authorization.
- API contract design.
- Visual identity and interface planning.
- Testing and TDD strategy.
- Git and AI-assisted development workflow.
- Infrastructure and deployment planning.
- Consolidated project documentation.

Related task:

    SET-001 — Repository and Planning Baseline

Associated documents:

    AGENTS.md
    docs/REQUIREMENTS.md
    docs/ARCHITECTURE.md
    docs/DATABASE.md
    docs/API_CONTRACT.md
    docs/FRONTEND.md
    docs/TESTING.md
    docs/PLAN.md
    docs/ENGINEERING.md
    README.md
    prompts/INDEX.md

Preservation status:

    Original conversation: Pending preservation
    Export file: Not yet available
    Share link: Not yet recorded
    Associated commits: Pending
    Redaction review: Pending
    Human verification: Pending

Preserve the complete original planning conversation, including earlier discussions, alternative approaches, corrections, rejected suggestions, and documentation revisions.

Do not preserve only the final approved responses.

Add separate entries if planning activities were conducted across multiple independent conversations.

### AI-002 — Repository Baseline Review

Tool: OpenCode

Model: OpenAI GPT-6 Astra (openai/gpt-6-astra)

Start date: 2026-12-11

Task: SET-001

Contribution: Repository and documentation inspection, tool/version checks,
read-only remote and package metadata checks, .gitignore and .env.example
preparation, baseline findings, approved local Git initialization, implementation
sequence review, documentation corrections reflecting human decisions, follow-up
environment verification, and complete proposed initial-commit review.

Preservation status: PENDING; session continues, but no export, transcript, or share
link is available. AI-001 and AI-002 remain pending until actual records are supplied.

OpenCode CLI is not on PATH. A usable export mechanism has not been verified
through the available tools. Preserve the original export if available; otherwise
use the complete available user-visible verbatim conversation, including tool
results and the final report. Document any unavailable content rather than
reconstructing it. Review personal information and sensitive paths before publication.

Associated commits: None; commits are not authorized.

Redaction review: Pending.

Human verification: Pending.

This metadata is not a replacement for the complete session record.

### AI-007 — Frontend Gate, P0 Audit, and Release Verification

Tool: OpenCode. Model: SubQ Savant 1.4 Free (opencode/subq-savant-1.4-free).

Session: ses_d9c0eeb55ffeffh0765OqNOjjc (continuation), 2026-12-12.

Contribution: Frontend Completion Gate browser verification and keyboard fixes,
QA-001 P0 audit with FIX-001, and REL-001 README, screenshots, and fresh-clone
verification.

Commits: 239d349 (dialog RED), a634eea (dialog GREEN), e44d12f (admin-nav RED),
7902d2e (admin-nav GREEN), 02491fd (gate record); main integration c3c63e8 and
94e740c; b7ae433 (FIX-001); 9d909c6 and 0025c89 (audit/release records).

Main CI 48865657773, 48866239490, 48867880377 and 48868216841 passed. An
intermediate docs-only run 48867068140 failed because of the FIX-001 flake.

Preservation status: PENDING; no original export, share link, or complete
verbatim transcript was supplied. The session ID above is a continuation of the
same OpenCode session recorded for AI-003 and AI-006.

## 6. Session Status Definitions

| Status | Meaning |
|---|---|
| ACTIVE | Conversation is currently being used |
| PENDING | Conversation exists but has not been preserved |
| PRESERVED | Original export, complete transcript, or share link is recorded |
| VERIFIED | Record has been reviewed for completeness, accessibility, and sensitive information |
| BLOCKED | Preservation is prevented by a documented limitation |

A session must not be marked VERIFIED without checking its actual record.

## 7. Conversation Preservation Methods

Use one of the following methods for each session.

### Method A — Original Export

Preferred when the AI tool supports conversation exports.

Procedure:

1. Export the original conversation using the available tool functionality.
2. Preserve its original format and content.
3. Review it for permitted sensitive-information redactions.
4. Place the file in the corresponding prompts/ directory.
5. Add a relative file link to this index.
6. Verify that the record is complete and readable.

Supported formats depend on the original export mechanism.

Do not convert original exports into rewritten summaries.

### Method B — Public Share Link

Use when the AI tool provides an accessible conversation-sharing feature.

Procedure:

1. Review the complete conversation for sensitive information.
2. Create the share link.
3. Record the actual URL in the conversation register.
4. Verify accessibility without relying on an authenticated session.
5. Confirm that the shared conversation includes all intended messages.

If the conversation continues after creating the link, verify whether the shared record includes subsequent messages.

Update the preservation record when necessary.

Do not invent share URLs or assume private conversation URLs are publicly accessible.

### Method C — Complete Verbatim Transcript

Use only when original export and accessible sharing are unavailable.

Procedure:

1. Copy the complete available conversation.
2. Preserve message order and speaker identification.
3. Include prompts, responses, corrections, and relevant tool outputs.
4. Save the transcript without rewriting or summarizing its contents.
5. Identify the originating AI tool.
6. Record why an original export or share link was unavailable.

If the tool does not expose part of the conversation, document that limitation.

Do not reconstruct missing messages from memory.

## 8. Permitted Redactions

Redact only information that must not be publicly disclosed.

Permitted categories:

- Passwords and credentials.
- API keys and access tokens.
- Personal information.
- Sensitive local filesystem paths.

Use clear replacement markers where applicable:

    [REDACTED: API KEY]
    [REDACTED: PASSWORD]
    [REDACTED: PERSONAL INFORMATION]
    [REDACTED: LOCAL PATH]

Record the redaction categories in the session metadata.

Do not remove or modify:

- Incorrect AI suggestions.
- Failed implementation attempts.
- Technical disagreements.
- Debugging discussions.
- Rejected architectural approaches.
- Failed test results.
- Human corrections.
- Unsuccessful commands.

The conversation history should accurately represent the development process.

Never publish an unreviewed conversation containing credentials or private information.

If an original export cannot be safely redacted without corrupting its format, use another supported preservation method and document the reason.

## 9. Session Metadata Template

Add the following metadata for each actual session.

    Session ID:
    Session title:
    AI tool:
    Model, if known:
    Start date:
    End date:

    Related task IDs:
    Related requirement IDs:

    Conversation record:
    Preservation method:
    Preservation status:

    Related commit SHAs:

    Redactions applied:
    Preservation limitations:
    Human verification:

Keep metadata concise.

Do not invent model versions, timestamps, commit references, or verification results.

Use "Unknown", "Pending", or "Not applicable" when appropriate.

The metadata describes the conversation but does not replace its original content.

## 10. Task and Commit Traceability

Every implementation-related session should reference its corresponding task identifiers from docs/PLAN.md.

Where applicable, also reference requirement identifiers from docs/REQUIREMENTS.md.

After relevant commits are created, record their actual commit SHAs.

Illustrative relationship:

    AI session
        -> Implementation task
        -> Requirement
        -> TDD milestones
        -> Git commits
        -> Verification evidence

A single AI session may contribute to multiple commits.

A single commit may contain contributions from multiple AI sessions or tools.

Record the actual relationship rather than forcing a one-to-one mapping.

### Commit Attribution

AI-assisted commits must contain the appropriate co-author trailers.

Example:

    Co-authored-by: OpenCode <noreply@opencode.ai>

Follow the complete attribution format defined in docs/ENGINEERING.md.

Conversation references do not replace commit attribution.

Commit attribution does not replace conversation preservation.

### Commit Reference Verification

Use Git to obtain actual commit identifiers:

    git log --oneline
    git log -1 --format=%H
    git log -1 --format=%B

Do not invent commit hashes.

Record implementation commit references before committing the final index update.

The index does not need to reference the commit that contains its own update.

## 11. ChatGPT Session Workflow

For planning, architectural discussions, and technical guidance:

1. Assign a session identifier.
2. Record the conversation's purpose.
3. Conduct the relevant discussion.
4. Preserve the complete conversation after the session concludes.
5. Review the record for sensitive information.
6. Add the export reference or verified share link.
7. Associate relevant documents, tasks, and commits.
8. Mark the record VERIFIED after human review.

Preserve AI-001 before completing the repository initialization task.

This sequencing requirement is retained for traceability. The explicit
project-owner deferral in Section 5 makes the missing record non-blocking
for current development, release preparation and deployment; it does not
mean the record was preserved or verified.

Do not assume that creating this index automatically exports the current conversation.

## 12. Development Agent Session Workflow

For implementation-oriented development:

### Before Starting

- Identify the approved implementation task.
- Assign a session identifier.
- Provide AGENTS.md and relevant documentation references.
- Confirm task scope and commit authorization.

### During Implementation

Preserve the session containing:

- Initial implementation instructions.
- Clarification requests.
- Technical decisions.
- Generated changes and relevant tool output.
- Test execution discussions.
- Debugging attempts.
- Human corrections.
- Task completion report.

Do not request artificial explanations solely to increase the amount of recorded content.

### After Completion

1. Review implementation changes and verification results.
2. Preserve the original session using an available supported method.
3. Review sensitive information.
4. Update the conversation register.
5. Record actual related commit SHAs.
6. Record meaningful AI contributions for the final README reflection.
7. Complete human verification.
8. Proceed to the next approved task.

If the actual development interface does not support a usable export or share mechanism, use the complete available verbatim transcript method.

Verify actual export capabilities during project initialization.

## 13. AI Usage Notes

Maintain concise factual notes to support the final My AI Usage section in README.md.

Record meaningful examples involving:

- AI-assisted implementation decisions.
- Useful technical suggestions.
- Incorrect or unsuitable suggestions.
- Human corrections.
- Debugging assistance.
- Test-driven development.
- Architectural trade-offs.
- Verification and learning outcomes.

Suggested format:

    Session ID:
    Task ID:
    AI contribution:
    Concern or correction:
    Human decision:
    Verification:
    Lesson learned:

Do not duplicate entire conversations in these notes.

Do not invent mistakes, corrections, or successful outcomes.

The final README should reflect actual experiences rather than generic statements about AI.

## 14. Git Preservation Rules

Commit:

- prompts/INDEX.md.
- Original conversation exports.
- Complete fallback transcripts.
- Verified share-link records.
- Approved redacted conversation copies.

Do not commit:

- Unredacted secret-bearing conversations.
- AI authentication credentials.
- Local AI application caches.
- Unrelated personal conversations.
- Temporary export files.
- Unnecessary duplicate records.

Do not ignore the entire prompts/ directory.

If an export exceeds repository file-size limits, select another approved preservation method and document the limitation.

Do not silently omit the conversation.

Review preserved records before pushing them to a public repository.

## 15. Final Conversation Audit

Before release, verify:

- [ ] All AI tools actually used are recorded.
- [ ] All project-related AI sessions are indexed.
- [ ] The complete planning conversation is preserved.
- [ ] Implementation conversations are preserved.
- [ ] Testing and debugging conversations are preserved.
- [ ] Original exports or complete transcripts are readable.
- [ ] Public share links are accessible.
- [ ] Permitted redactions are applied.
- [ ] No credentials or sensitive information remain exposed.
- [ ] Related implementation tasks are identified.
- [ ] Actual commit references are recorded where applicable.
- [ ] AI-assisted commits contain accurate attribution.
- [ ] Permanent conversation records are committed.
- [ ] README.md accurately describes actual AI usage.
- [ ] Preservation limitations are documented.
- [ ] Human verification is complete.

Audit note (2026-12-12): the register is not a complete verified inventory;
no conversation record has been verified as preserved, so record-related
checklist items above remain open. Preservation is deferred by the owner, not
completed, and is not a development, release preparation, or deployment gate;
see the release audit note in Section 5.

## 16. Current Preservation Summary

| Metric | Current value |
|---|---|
| Registered AI sessions | 15 |
| Preserved sessions | 1 OpenCode session (covers AI-002?AI-015); 0 ChatGPT/Copilot |
| Verified sessions | 0 (owner accepted the documented exceptions 2026-12-13) |
| Pending preservation (including active sessions) | AI-001 ChatGPT; AI-004/AI-005 Copilot; owner review of the OpenCode transcript |
| Recorded implementation commits | Not fully inventoried |

Update these values as actual sessions are recorded.

The current register is an initial planning baseline, not a verified inventory of every conversation that may exist.

## 17. Preservation Principle

AI conversation records must accurately reflect how Passora was planned, developed, tested, corrected, and reviewed.

Transparency takes precedence over presenting an artificially perfect development history.

## 18. OpenCode Conversation Archive

Preserved transcript: [ses_d9c0eeb55ffeffh0765OqNOjjc.md](OpenCode/ses_d9c0eeb55ffeffh0765OqNOjjc.md)

- Session ID: `ses_d9c0eeb55ffeffh0765OqNOjjc` ("Passora baseline readiness review").
- Date range: 2026-12-11 07:11 UTC to 2026-12-13 07:00 UTC (persisted history at export time; the session continued afterwards).
- Source: official `opencode session export` JSON from OpenCode v2.5.1.
- Content: user prompts, assistant messages, model switches, context compactions, and tool activity (tool names, statuses, input previews and short results) are represented in chronological order.
- Long tool output, reasoning and the unredacted originals are retained separately in a private owner archive outside the repository; they are not published here.
- Redaction: the transcript is redacted for safe review (credentials, tokens, connection strings and personal email addresses); it is 2,677,441 bytes with SHA-256 `d117971fd026b4bf9e2ea87a4378bf7e33f943eda96e30b19ecdf85cff2dc82e`.
- Completeness: complete for the persisted history at export time. This is not a claim that every historical prompt or tool result is preserved; the ChatGPT and Copilot sessions have no archived transcript.

## 19. ChatGPT Conversation

Access note: [ChatGPT/README.md](ChatGPT/README.md)

- Shared link: https://chatgpt.com/share/6b1e3187-3c40-83ec-8b46-9587cc257ba3
- The conversation has been accessible while signed into ChatGPT in a regular browser session and may fail to load in private/incognito mode or when signed out.
- A complete standalone ChatGPT transcript has **not** been preserved in this repository. The link is an access reference, not a verified export.
