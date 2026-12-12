# Neon Production Operations

This document records Passora's dependency on Neon for production PostgreSQL and
private event-image storage, the safety controls around production targets, and
the recovery procedure. It does not authorize production changes.

## 1. Current production topology

| Item | Value |
|---|---|
| Neon organization | `org-billowing-poetry-56964152` |
| Neon project | `blue-glitter-91901806` (`Passora`, `aws-us-east-2`, PostgreSQL 18) |
| Production branch | `production` / `br-ancient-leaf-be5uqyob` (default branch) |
| Database | `neondb` |
| Migration revision | `c1645f90d3e2` |
| Application connection | pooled `DATABASE_URL` |
| Migration connection | direct `DATABASE_URL_UNPOOLED` |
| Image bucket | `uploads` (private) |
| Image key prefix | `events/<event-id>/<random-hex>` |

The backend uses the pooled connection for application queries. Alembic uses the
direct connection only when it identifies the same database as `DATABASE_URL`.
This identity check prevents a stale direct URL from redirecting an explicitly
local migration to production.

## 2. Environment separation

| File | Purpose | Tracking |
|---|---|---|
| `.env` | Local development and local disposable test database | Git-ignored |
| `.env.production` | Production database, storage, JWT, and CORS settings | Git-ignored |
| `.env.example` | Placeholder documentation only | Committed |

Production settings are selected only when `APP_ENV=production` is present in
the process environment. That selection loads `../.env.production` and
`.env.production` instead of `.env`. A production value written only inside a
local `.env` is refused, because production must be selected explicitly by the
deployment environment.

Outside production, `DATABASE_URL` and `TEST_DATABASE_URL` must resolve to a
loopback host (`localhost`, `127.0.0.1`, or `::1`). A remote database URL without
`APP_ENV=production` fails configuration validation during application startup
and during test startup.

The local integration suite refuses to clean or migrate unless
`TEST_DATABASE_URL` is loopback, named as a test database, and the test context
is explicit. These checks run before any `TRUNCATE` or migration.

Never commit `.env`, `.env.production`, `.neon`, database URLs, bucket
credentials, JWT secrets, or dumps. Rotation is required if a value is exposed.

## 3. Production safety guards

`backend/app/core/safety.py` classifies a target by host. Loopback targets are
local; everything else, including cloud development branches, is remote.

| Operation | Guard | Approval |
|---|---|---|
| Alembic migration | `require_safe_database_target(..., "migration")` | `ALLOW_PRODUCTION_MIGRATIONS=true` |
| Guarded cleanup | `require_safe_database_target(..., "cleanup")` | `ALLOW_PRODUCTION_CLEANUP=true` |
| Destructive operation | `require_safe_database_target(..., "destructive")` | `ALLOW_PRODUCTION_DESTRUCTIVE=true` |
| Demo seed | Existing development-only validation | Never permitted remotely |
| Test cleanup | `require_disposable_test_database` | Never permitted remotely |

Approval values must be exactly `true` after trimming and case folding. `1`,
`yes`, and unrelated variables do not grant approval. Refusal messages never
include credentials.

The guards are fail-closed. Do not bypass them with ad hoc scripts. If a
production operation is approved, set only the variable for that operation, run
the command, then remove the variable from the environment.

## 4. Production migration procedure

1. Confirm the intended commit, branch, Neon project, and Neon branch in a
   review. Production migrations require separate human authorization.
2. Confirm the current revision read-only:

   ```sql
   SELECT version_num FROM alembic_version;
   ```

3. Create a recoverable point before changing schema. On the current free plan,
   Neon provides only a **6-hour** history window. For any migration carrying
   real data risk, also take a logical backup:

   ```bash
   pg_dump --format=custom --no-owner --no-privileges \
     --file=passora-YYYYMMDD-HHMM.dump "$DATABASE_URL_UNPOOLED"
   ```

   Store the dump outside the repository. `*.dump` is Git-ignored.
4. Review the migration for additive, nullable, or safely backfillable changes.
   Destructive column changes require a separate approval and a staged plan.
5. Run one approved migration from `backend/`:

   ```bash
   APP_ENV=production ALLOW_PRODUCTION_MIGRATIONS=true \
     uv run alembic upgrade head
   ```

6. Verify without writing:

   ```bash
   APP_ENV=production ALLOW_PRODUCTION_MIGRATIONS=true \
     uv run alembic check
   ```

   Expected: `No new upgrade operations detected.`
7. Record the new revision, verification output, backup location, and time.
   Remove the approval variable.

Do not run `alembic downgrade` against production without a current backup and
explicit destructive-operation approval. Prefer a forward corrective migration.

## 5. Backup and recovery

### Current limitation

`neon projects get blue-glitter-91901806` reports `History Retention: 6 hours`.
There is no long-term scheduled backup on the current free plan. Point-in-time
recovery is therefore limited to the last six hours, and only while the project
and branch remain available.

Before production carries real customer, booking, or payment data, an
independent backup strategy must be approved and implemented. The recommended
option is:

- daily encrypted `pg_dump --format=custom` from `DATABASE_URL_UNPOOLED`,
  written to private object storage outside the Neon production project;
- 30-day retention with at least one copy in a separate failure domain;
- monthly restore rehearsal into a disposable Neon branch, with the result
  recorded;
- failure alerting and an owner responsible for reviewing backup outcomes.

A paid Neon plan with a longer restore window plus weekly logical dumps is an
acceptable alternative. Either option adds infrastructure, credentials or cost
and therefore requires approval. Do not treat Neon branch history as a
substitute for an independent backup.

Until then, production is suitable only for controlled smoke tests and an empty
or disposable dataset.

### Independent logical backup tooling

Two repository scripts implement the proposed procedure without importing
application code:

- `scripts/postgres_backup.py` runs `pg_dump --format=custom`, validates the
  archive with `pg_restore --list`, encrypts it, writes a SHA-256 sidecar and
  metadata, and can upload/read back all three objects from an independent
  S3-compatible bucket. Off-site mode keeps 30 daily and 12 first-of-month
  archives; only after verified upload and retention does it post success.
  Failure posts a separate alert (and a missed success triggers the dead-man's
  switch). Local-only drill mode does not send a success heartbeat.
- `scripts/postgres_restore_drill.py` verifies the sidecar, decrypts into a
  temporary directory, restores with `pg_restore --exit-on-error`, checks the
  Alembic revision, table count, row counts and inventory bounds, and can drop
  the disposable database afterwards.

The backup script refuses remote targets unless `--allow-remote` is supplied.
The drill script refuses non-loopback hosts and any database name that does not
start with `passora_restore_drill_`, so it cannot target production by
accident. It is intentionally local-only; a rehearsal inside a disposable Neon
branch requires a separate reviewed procedure.

Requirements:

- Python 3.12 or newer.
- PostgreSQL client tools at least the production server major version
  (PostgreSQL 18 for the current Neon project). The drill used client 17.12
  against a local PostgreSQL 17 server; client 17 must not be used against the
  PostgreSQL 18 production branch.
- OpenSSL 3.x.
- A passphrase file containing at least 32 bytes, stored in a secret manager or
  protected location separate from the backup storage.

Daily backup example:

```bash
python scripts/postgres_backup.py \
  --database-url "$DATABASE_URL_UNPOOLED" \
  --allow-remote \
  --output-dir "$BACKUP_WORK_DIR" \
  --passphrase-file "$BACKUP_PASSPHRASE_FILE" \
  --retention-days 30 \
  --s3-bucket "$BACKUP_BUCKET" \
  --s3-endpoint-url "$BACKUP_S3_ENDPOINT" \
  --webhook-url "$BACKUP_HEARTBEAT_URL" \
  --failure-webhook-url "$BACKUP_FAILURE_URL"
```

Use a dedicated read-only PostgreSQL role with `CONNECT` and `SELECT`
privileges. `--no-owner --no-privileges` keeps the archive portable. Store the
encrypted archive, sidecar and metadata outside the Neon project, with at least
one copy in a separate failure domain. Keep the passphrase outside both the
repository and the backup storage; losing it makes the archives unrecoverable.

Run the backup daily from a scheduler with PostgreSQL 18 tools, OpenSSL and the
AWS CLI installed. Provide least-privilege `AWS_ACCESS_KEY_ID` and
`AWS_SECRET_ACCESS_KEY` only to the runner, not to the Render application.
Alert on a non-zero exit and on any success heartbeat older than 26 hours.
Off-site pruning affects only generated keys beneath the configured prefix;
bucket versioning/object lock still require separately configured lifecycle
expiry for non-current versions. Rotation of the
passphrase requires decrypting and re-encrypting retained archives through an
approved procedure.

Restore drill example:

```bash
python scripts/postgres_restore_drill.py \
  --backup-file /var/backups/passora/passora-YYYYMMDDTHHMMSSZ.dump.enc \
  --passphrase-file /etc/passora/backup.passphrase \
  --drill-database-url "postgresql://passora_test@localhost:5433/passora_restore_drill_YYYYMMDD" \
  --docker-container passora-postgres-test-1 \
  --recreate --drop-after
```

Record the output with the backup metadata. Perform the drill monthly and after
any change to the backup tooling. Never run the drill against production.

Drill evidence from 2026-12-12:

| Item | Result |
|---|---|
| Source | Local development PostgreSQL 17.12, database `passora` |
| Encryption | AES-256-CBC, PBKDF2 210,000 iterations, SHA-256 sidecar |
| Artifact | `passora-20261212T123439Z.dump.enc`, 21,536 bytes |
| Restore target | Disposable `passora_restore_drill_20261212c` on local port 5433 |
| Migration revision | `c1645f90d3e2` |
| Public tables | 4 |
| Events / users / bookings | 61 / 3 / 4 |
| Invalid inventory rows | 0 |
| Cleanup | Drill database dropped |
| Production access | None |
| Result | Success |

This drill used local PostgreSQL 17.12, not the PostgreSQL 18 Neon branch. A
rehearsal against a disposable Neon branch with matching client tools is
required before relying on the procedure for production recovery.

The encryption passphrase and SHA-256 sidecar protect confidentiality and detect
corruption, but the sidecar is not a cryptographic MAC. Access controls must
protect the archive, sidecar and metadata together. The plaintext dump exists
briefly in the operating-system temporary directory before encryption; secure
deletion cannot be guaranteed on every filesystem, so use an encrypted temporary
volume when that residual risk matters.

### Planned production backup operations (not provisioned)

Status on 2026-12-12: **plan only**. No schedule, storage bucket, alert monitor,
backup role, or Neon rehearsal branch has been created. Every item below needs
owner approval, credentials, and cost review before provisioning. Production must
not hold real customer data until this is in place. Itemized monthly costs and
options are in `docs/PRODUCTION_BACKUP_PROPOSAL.md`.

Target design:

| Concern | Planned choice |
|---|---|
| Schedule | Daily at 02:00 UTC from a dedicated ops runner; alert if no success heartbeat within 26 hours |
| Client tools | PostgreSQL 18 `pg_dump`/`pg_restore` matching the production server; verify versions before every run |
| Database access | Dedicated read-only role (`CONNECT`, `SELECT` only) using the direct, unpooled connection |
| Encryption | `scripts/postgres_backup.py` (AES-256-CBC, PBKDF2 210,000 iterations) with a passphrase held in a secret manager, separate from storage |
| Off-project storage | Private S3-compatible bucket in a separate provider/account from Neon, with versioning, object lock, server-side encryption, and least-privilege write-only credentials |
| Retention | 30 daily archives plus optional monthly archives; lifecycle rules match the script's retention |
| Integrity | SHA-256 sidecar and metadata verified locally and after upload; remote size/checksum checked before the run is reported successful |
| Alerting | Heartbeat dead-man's switch (email/Slack) for missed runs, immediate alert on non-zero exit, storage errors, or failed monthly drill |
| Ownership | Amit Saw reviews backup and drill outcomes monthly; delegation requires an explicit owner decision |
| Drill cadence | Monthly, after any tooling change, and before enabling real customer data |

Daily command (secrets are read from the runner environment, never inline):

```bash
python scripts/postgres_backup.py \
  --database-url "$DATABASE_URL_UNPOOLED" \
  --allow-remote \
  --output-dir "$BACKUP_WORK_DIR" \
  --passphrase-file "$BACKUP_PASSPHRASE_FILE" \
  --retention-days 30 \
  --s3-bucket "$BACKUP_BUCKET" \
  --s3-endpoint-url "$BACKUP_S3_ENDPOINT" \
  --webhook-url "$BACKUP_HEARTBEAT_URL" \
  --failure-webhook-url "$BACKUP_FAILURE_URL"
```

Scheduler options, either of which requires approval:

- A dedicated Linux runner with a systemd timer or cron entry at 02:00 UTC. The
  wrapper reads a root-owned `EnvironmentFile` (mode 0600), runs the command
  above, uploads the artifact, verifies it, and only then records success.
- A scheduled GitHub Actions workflow in a protected `production-backup`
  environment with encrypted secrets, concurrency 1, and a failure heartbeat.
  No workflow has been added. Scheduled workflows with required reviewers need
  an approved, reliable execution path before real data is enabled.

The script uploads each encrypted artifact, checksum and metadata, downloads
them again, and compares content hashes before it signals success. B2 bucket
server-side encryption, versioning, object-lock retention and lifecycle rules
are configured separately by the owner; do not use the AWS-specific `aws:kms`
upload flag for a B2 endpoint.

Failure procedure: retry once after checking database reachability, disk space
and client-tool versions. Two consecutive failures trigger an escalation and a
freeze on new production data. Never disable the heartbeat or delete evidence to
make a run appear successful.

### Planned PostgreSQL 18 restore rehearsal

The local drill already verifies the archive and integrity checks against
PostgreSQL 17.12. Production runs PostgreSQL 18 on Neon, so a matching rehearsal
is still required. The current `postgres_restore_drill.py` refuses non-loopback
hosts by design; do not weaken that guard.

The first rehearsal must use **non-production resources only**: a disposable
Neon project on the Free plan, PostgreSQL 18 client tools, and a local
development archive. The step-by-step procedure, verification queries, evidence
record and guardrails are in `docs/NEON_RESTORE_REHEARSAL.md`. No Neon project
has been created or modified.

A rehearsal that dumps or branches from production is a separate, later gate
requiring explicit approval, a read-only production role, and an isolated
branch that is never promoted or attached to production compute. Do not take a
production dump merely to validate the tooling.

### Point-in-time recovery

1. Stop application writes.
2. Confirm the incident time falls within the six-hour window.
3. Create a recovery branch from the production branch at the target timestamp,
   validate data there, and only then restore or repoint production. Branch
   restoration is destructive and requires explicit approval.
4. Re-run schema verification and the application smoke checks.
5. Verify bucket state, because branch storage follows the branch.

Neon CLI reference: `neon branches restore <target> <source>[@timestamp]`.

### Logical restore

Restore a dump into a new disposable Neon branch first. Never restore directly
over production without a verified backup and approval. After validation,
promote or repoint the application through the approved deployment process.

### Application rollback

Database rollback and application rollback are separate decisions. A deployment
rollback must not silently run a downgrade. Keep the previous application image
available and verify compatibility with the current schema.

## 6. Private image storage

The `uploads` bucket is private. The backend uploads objects with
`CacheControl: private, max-age=900` and returns 15-minute signed URLs. The
object key is stored in `events.image_object_key`; it is never exposed in public
event JSON. Only administrators can upload, and authenticated users can request
a signed URL for an event image.

Upload consistency:

- The object is written before the database commit.
- If the commit fails, the new object is deleted and the error is logged.
- After a successful replacement commit, the previous object is deleted.
- If that cleanup fails, the event remains correct and an orphaned object is
  logged. It must be removed by an approved cleanup.

Archiving an event does not delete its image. Orphan reconciliation compares
bucket keys under `events/` with non-null `events.image_object_key` values.
Do not delete objects until the comparison is reviewed.

### Storage recovery

- Database key present, object missing: the image is unrecoverable from Neon
  unless the branch storage is restored. An administrator can re-upload it.
- Object present, database row missing: the object is an orphan. Review and
  delete only after approval.
- Signed URL expired: reload the event page to obtain a new 15-minute URL.
- Unsigned or expired URL must return `403`; a `200` without a signature is a
  security incident.

## 7. Read-only production verification

Performed on 2026-12-12 with read-only database settings and signed storage
requests. No production rows or objects were changed.

| Check | Result |
|---|---|
| `transaction_read_only` | `on` |
| `alembic_version` | `c1645f90d3e2` |
| `events.image_object_key` | `character varying(512)`, nullable |
| Users / events / bookings | `0 / 0 / 0` |
| Events with uploaded images | `0` |
| Public tables | `4` |
| Database size | 7,872 kB |
| `alembic check` | No new upgrade operations detected |
| `uploads` bucket | Private; 0 objects |
| Bucket policy | None |
| Bucket ACL | Owner full control only |
| Anonymous object request | `403` |
| Neon history retention | 6 hours |

## 8. Findings requiring approval

1. **Long-term backups are absent.** Only six-hour point-in-time recovery is
   available. Encrypted backup and restore-drill tooling is prepared and passed
   a disposable local drill, but no production schedule, off-project storage or
   failure alerting is provisioned. Production must not hold real data until
   this is resolved and approved.
2. **Unused public bucket.** The project contains an empty `passora-images`
   bucket with `public_read` access. The application does not reference it.
   Deletion is a destructive storage operation and requires separate approval.
   Until then, do not upload anything to it.
3. **Legacy migration incident.** On 2026-12-12 the sixth migration ran against
   production earlier than intended because the Alembic environment preferred
   the direct Neon URL from `.env` over a local override. The migration was
   additive and nullable, production was empty, and no data was lost. The
   migration selector identity check, local-only configuration validation, and
   fail-closed migration guard were added in response.

## 9. Verification commands

Read-only revision and column check:

```bash
psql "$DATABASE_URL_UNPOOLED" -c "BEGIN READ ONLY; SELECT version_num FROM alembic_version;"
```

Private storage check:

```bash
neon buckets list --project-id blue-glitter-91901806
neon buckets object list uploads --recursive --project-id blue-glitter-91901806
```

Expected: `uploads` is `private`, the object list is empty, and anonymous reads
are denied.
