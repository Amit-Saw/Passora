# Production Readiness and Deployment Authorization Checklist

Status: **not authorized for deployment.** This document separates verified
technical work from actions only a human can complete. Nothing here provisions
infrastructure or authorizes a deploy. Evidence date: 2026-12-12.

Scope note: This is the **commercial-production** checklist, not a claim that
the ₹0 portfolio demo meets production recovery objectives. The owner has
deferred paid backup infrastructure, a longer PITR window and the PostgreSQL
18 Neon recovery rehearsal for the demo; see `docs/PLAN.md` OPS-002 for its
separate scope and pending authorization. Unchecked production gates remain
unchecked.

## 1. Completed technical work (verified)

- [x] Backend and frontend implemented as a modular monolith with role-based
      authorization, resource ownership, atomic booking/cancellation and
      historical booking prices.
- [x] Six versioned migrations reach `c1645f90d3e2`; Alembic reports no model
      drift (verified in earlier tasks).
- [x] Production safety guards: explicit `APP_ENV=production`, loopback checks
      for non-production databases, per-operation approval for remote
      migrations and destructive actions, and Alembic identity checks.
- [x] Private image storage: authenticated signed URLs, `image_object_key`
      never exposed, commit/cleanup ordering tested.
- [x] 326 backend tests pass (unit, integration, concurrency) including the
      `/health` readiness contract; Ruff, formatting and mypy pass.
- [x] 83 frontend tests pass; ESLint, TypeScript and the production build pass.
- [x] 24 Playwright E2E checks pass across Chromium, Firefox and WebKit: E2E-01
      through E2E-05 plus axe accessibility scans. CI matrix is green.
- [x] Two contrast defects found by axe were fixed (inactive booking tabs and
      the cancellation dialog ticket count).
- [x] Main CI passes on published main (`3ed41af`, run `48983822603`), including
      the three E2E browser jobs. Newer local commits await a CI run.
- [x] Annotated tag `v1.0.0` (object `0565d110`) targets `86c6c42`; the verified
      bundle is 9,051,544 bytes with SHA-256 `459c197d…e2c32`. The tag is
      published; both remain unchanged.
- [x] Encrypted backup and restore tooling exists and passed a disposable local
      PostgreSQL 17 drill: revision verified, 4 tables, 61 events, 3 users,
      4 bookings, 0 invalid inventory rows, drill database dropped.
- [x] Backup/rehearsal plans, Option A review, NVDA guide and screen-reader
      checklist are documented.

## 2. Mandatory human actions

These cannot be completed by an AI agent:

- [ ] **NVDA screen-reader session.** Not conducted. A human must run
      `docs/NVDA_SESSION_GUIDE.md` and record findings in
      `docs/SCREEN_READER_CHECKLIST.md`. No pass may be claimed without it.
- [ ] **Repository license decision.** The repository currently has no LICENSE
      file. The owner must choose proprietary or an open-source license.
- [ ] **Pexels image publication approval.** Terms permit free use, but the
      owner must approve publishing the demo imagery and confirm per-photo
      suitability.
- [ ] **Demo-source file decision.** Whether `docs/PASSORA_DEMO_INTEGRATION_PROMPT.md`
      and the earlier `docs/passora-demo-events.json` belong in the project.
- [ ] **Dependency remediation decision.** 13 development-only npm advisories
      remain; production audit is clean. Approve or defer the major upgrades.
- [ ] **Legacy attribution decision.** Six prohibited `AI@users.noreply.github.com`
      trailers and 48 unverified Copilot account trailers remain disclosed in
      preserved history. History must not be rewritten without explicit approval.
- [ ] **Backup option and budget approval.** Choose Option A, B or C from
      `docs/PRODUCTION_BACKUP_PROPOSAL.md`.
- [ ] **Neon plan decision.** Free provides six-hour PITR; Launch provides up to
      seven days and costs usage-based (~$21/month in the small scenario with
      storage).
- [ ] **Hosting cost and account approval.** Render and Vercel accounts, plans
      and regions.
- [ ] **Final deployment authorization.** Explicit approval of the deploy.

## 3. Deployment prerequisites

### Backups

- [ ] Backup option approved and funded.
- [ ] Daily encrypted backup scheduled and running.
- [ ] Off-project private bucket (separate provider/account) with versioning,
      object lock, lifecycle and least-privilege credentials.
- [ ] Heartbeat dead-man's switch and failure alerts tested.
- [ ] Passphrase stored separately with a second custodian or sealed copy.
- [ ] Monthly restore drill scheduled and owned.

Current state: tooling and plans only; **not provisioned**.

### Database recovery

- [ ] Recovery objectives documented (RPO 24h dumps + PITR; RTO 4h target).
- [ ] Neon plan chosen with an adequate PITR window (Launch: up to 7 days).
- [ ] PostgreSQL 18 restore rehearsal completed on non-production Neon
      resources (`docs/NEON_RESTORE_REHEARSAL.md`) with recorded evidence.
- [ ] Restore duration measured at realistic data size.
- [ ] Recovery runbook reviewed and a second responder identified.

Current state: six-hour PITR only; PostgreSQL 17 local drill passed; PostgreSQL
18 Neon rehearsal **not executed**.

### Licensing

- [ ] Repository LICENSE file added or a proprietary decision recorded.
- [ ] Pexels publication approved; source/credit fields preserved.
- [ ] Third-party dependency licenses inventoried and accepted.
- [ ] No unlicensed fonts, icons, images or code in the deployed build.

Current state: no repository LICENSE; Pexels approval pending.

### Secrets

- [ ] Unique production `JWT_SECRET` (32+ random bytes), never reused from
      development.
- [ ] Production database URLs (direct for migrations, pooled for runtime).
- [ ] `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_ENDPOINT_URL_S3` and
      `AWS_REGION` for the `uploads` bucket.
- [ ] Initial administrator provisioned with a strong one-time password.
- [ ] `CORS_ALLOWED_ORIGINS` restricted to the Vercel domain.
- [ ] No secret in Git, the frontend bundle or Vercel's public variables.
- [ ] Rotation and incident procedure documented.

Current state: production credentials intentionally not created.

### Render (backend)

- [ ] Render web service created (Python 3.12), build `uv sync --locked`, start
      `uv run uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- [ ] `APP_ENV=production` and all secrets configured in Render.
- [ ] Migrations run as an approved one-off job, not on every instance start.
- [x] Health check path defined: `/health` reports application and database
      readiness without exposing configuration or credentials.
- [ ] HTTPS verified; CORS origin matches Vercel.
- [ ] Auto-deploy from unreviewed branches disabled.

Current state: service not created.

### Vercel (frontend)

- [ ] Vercel project created with Node 24 LTS/npm 11, `npm ci --engine-strict`, `npm run build`,
      output `dist`.
- [ ] SPA rewrite (`/*` to `/index.html`) configured for deep links.
- [ ] `VITE_API_BASE_URL` points to the Render HTTPS API; no secrets in the
      client environment.
- [ ] Preview and production environments separated.
- [ ] HTTPS and custom domain (if any) verified.

Current state: not deployed.

### Smoke testing

- [ ] Landing page loads over HTTPS with no console errors.
- [ ] Register, login, logout and session expiry work.
- [ ] Discovery, search, event details and empty state work.
- [ ] Admin creates an event; customer books and cancels it; inventory restores.
- [ ] Authorization returns 403 for customer admin access and API calls.
- [ ] Private image upload and signed display work (if storage is enabled).
- [ ] CORS succeeds from the Vercel origin and fails from others.
- [ ] SPA deep link refresh works.
- [ ] Mobile 375px layout usable.
- [ ] Rollback rehearsed: Vercel instant rollback and Render previous deploy,
      with a migration rollback or forward-fix decision recorded.
- [ ] Verified deployment URLs recorded in README.

## 4. Deployment authorization checklist

All boxes in every area must be checked. Any unchecked box means **not
authorized**.

**Backups**
- [ ] Approved plan provisioned and tested
- [ ] Off-project encrypted storage verified
- [ ] Heartbeat and failure alert tested

**Database recovery**
- [ ] PITR window approved
- [ ] PostgreSQL 18 Neon rehearsal passed and recorded
- [ ] RTO/RPO accepted and rollback decision recorded

**Licensing**
- [ ] Repository LICENSE or proprietary decision
- [ ] Pexels publication approved
- [ ] Dependency license inventory accepted

**Secrets**
- [ ] Production secrets set only in Render and the secret manager
- [ ] JWT secret unique
- [ ] CORS restricted to the deployed frontend
- [ ] No secret in Git or the client bundle

**Render**
- [ ] Service configured, migrations approved, health check available
- [ ] HTTPS and CORS verified
- [ ] Auto-deploy from unreviewed branches disabled

**Vercel**
- [ ] Frontend built with the Render API URL
- [ ] SPA rewrite verified
- [ ] No secret in public variables

**Smoke testing**
- [ ] Full smoke checklist executed and recorded
- [ ] Rollback path verified
- [ ] Final human approval recorded

## 5. Current blockers

1. NVDA session and human accessibility sign-off.
2. Repository license and Pexels publication decisions.
3. Backup infrastructure approval, budget, credentials and provisioning.
4. PostgreSQL 18 Neon restore rehearsal.
5. Neon paid-plan decision for an adequate PITR window.
6. Render/Vercel accounts, costs and configuration.
7. Production secrets and administrator provisioning.
8. Missing health endpoint (P1).
9. Final deployment authorization.

The `v1.0.0` tag and bundle remain unchanged regardless of deployment status.
