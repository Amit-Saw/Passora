# Production Backup Infrastructure Proposal

Status: **proposal for owner approval; nothing provisioned.** No Neon plan
change, storage bucket, backup credentials, scheduler, alert monitor or
rehearsal branch exists. Production must remain empty or disposable until this
work is approved and completed.

Pricing was read on 2026-12-12 from the vendors' public pages and third-party
summaries. Prices change; obtain current quotes before purchase. All amounts are
USD excluding tax.

## 1. Goals and assumptions

| Item | Target |
|---|---|
| Recovery point objective (RPO) | 24 hours from daily logical backups; seconds-to-minutes with Neon PITR |
| Recovery time objective (RTO) | 4 hours for a full restore and smoke check |
| Retention | 30 daily archives plus 12 monthly archives |
| Off-project copy | Required, in a different provider and account from Neon |
| Encryption | Client-side AES-256-CBC, PBKDF2 210,000 iterations, passphrase outside storage |
| Restore testing | Monthly, plus after every tooling change |
| Alerting | Missed heartbeat within 26 hours, job failure, upload/checksum failure, drill failure |

Database growth is unknown. Cost tables therefore use three planning sizes:
small (5 GB), medium (50 GB) and large (250 GB). A compressed custom dump is
assumed to be about 30% of database size; retention assumes 30 daily plus 12
monthly copies (42 dumps).

## 2. Itemized monthly costs

### Recommended baseline: Option A

| Line item | Rate | Monthly |
|---|---|---|
| Neon Launch compute (0.25 CU × 730 h = 182.5 CU-hours) | $0.106/CU-hour | $19.35 |
| Neon storage, 5 GB | $0.35/GB-month | $1.75 |
| Neon restore history, 2 GB (7-day history) | $0.20/GB-month | $0.40 |
| Backblaze B2, 63 GB of archives (5 GB database scenario) | $6.95/TB-month, first 10 GB free | $0.36 |
| Healthchecks.io heartbeat, Hobbyist (one job, email alerts) | $0 | $0.00 |
| Scheduler: GitHub Actions scheduled workflow on the public repository | Included public minutes | $0.00 |
| **Total, small database** | | **≈ $21.86/month** |

At 50 GB the B2 line rises to about $4.21; at 250 GB to about $21.31. Neon
storage rises separately with database size ($0.35/GB-month).

### Hardened option B

| Line item | Monthly |
|---|---|
| Option A infrastructure | $21.86 |
| Healthchecks.io Business (SMS/phone credits, 100 jobs) | $20.00 |
| Dedicated 1 vCPU / 2 GB ops runner instead of GitHub Actions | $5.00 |
| **Total, small database** | **≈ $46.86/month** |

### Extended-history option C

If 30-day Neon PITR is required instead of 7 days, use the Scale plan:
$0.222/CU-hour × 182.5 = $40.52, plus $1.75 storage and $0.40 history, plus B2
and alerting. **≈ $43.03/month** before alerting and runner, or **≈ $68.03**
with the hardened extras. Scale also adds SLAs and compliance features that this
project does not currently require.

### Current state

The Neon Free plan costs $0 but provides only 1 GB of storage and a six-hour
restore window. It is not sufficient for production with real data, so the
Launch plan is the minimum recommendation.

## 3. Retention and storage layout

- Bucket: private S3-compatible bucket at B2 (or equivalent), versioning on,
  object lock where available, server-side encryption enabled in addition to
  client-side encryption.
- Layout: `postgres/daily/YYYY/MM/` for 30 daily archives and
  `postgres/monthly/YYYY/` for 12 first-of-month archives.
- Each archive keeps the encrypted dump, its SHA-256 sidecar and metadata
  together. A lifecycle rule deletes daily objects after 35 days and monthly
  objects after 400 days, leaving margin over the script's own retention.
- Credentials: write/delete limited to the backup prefix; no bucket
  administration, no Neon credentials, no passphrase access.
- The backup runner holds the database read-only role, the passphrase and the
  storage key in a secret manager or root-owned environment file (mode 0600).
  The passphrase is stored separately from the bucket.

## 4. Encryption and key management

- `scripts/postgres_backup.py` derives the key from a 32+ byte passphrase with
  PBKDF2 and encrypts with AES-256-CBC. The SHA-256 sidecar detects corruption
  but is not a MAC; bucket access control and object lock protect integrity.
- Passphrase owner: Amit Saw. Rotation annually or on suspected exposure:
  decrypt retained archives, re-encrypt with the new passphrase, verify, then
  destroy the old copies under an approved two-person check.
- Losing the passphrase makes all archives unrecoverable; record its location
  (not its value) in the operations runbook.

## 5. Restore testing

- Monthly: restore the newest archive into a disposable Neon branch with
  PostgreSQL 18 client tools, verify the Alembic revision, table count, row
  counts, inventory bounds and booking reconciliation, then drop the branch.
  See `docs/NEON_OPERATIONS.md` for the gated procedure.
- Quarterly: run the application against the restored branch with read-only
  smoke checks (login, event listing, booking history) before dropping it.
- Record each result in `docs/NEON_OPERATIONS.md`: date, artifact checksum,
  revision, row counts, duration, operator and outcome.
- A failed drill is a production-readiness blocker. Do not delete evidence.

## 6. Failure alerting and ownership

| Signal | Threshold | Route |
|---|---|---|
| Missing success heartbeat | 26 hours | Healthchecks email/Slack |
| Backup job non-zero exit | Immediate | Healthchecks failure ping plus runner log alert |
| Upload or checksum mismatch | Immediate | Same, and keep the local artifact |
| Storage usage or cost anomaly | Weekly review | B2 usage report |
| Restore drill failure | Immediate | Owner escalation; freeze new production data |
| Two consecutive backup failures | Immediate | Escalate and freeze production writes if real data exists |

Owner: Amit Saw reviews outcomes monthly. A second responder is recommended
before real customer data is enabled.

## 7. Approval gates

| Gate | Status |
|---|---|
| Approve Option A, B or C and the monthly budget | **Pending** |
| Upgrade or keep the Neon plan | **Pending** (no change made) |
| Create B2 bucket, credentials and lifecycle rules | **Pending** |
| Create Healthchecks monitor and heartbeat URL | **Pending** |
| Install PostgreSQL 18 client tools and a scheduler | **Pending** |
| Approve a production dump and disposable Neon branch rehearsal | **Pending** |
| Enable real customer data | **Blocked** until all above are complete |

## 8. What is not included

- No provisioned resources, credentials or configuration exist from this
  proposal.
- No production dump has been taken.
- No PostgreSQL 18 restore rehearsal has been performed; the current drill used
  local PostgreSQL 17.12.
- Costs exclude taxes, egress beyond B2's free allowance, and any paid support.
