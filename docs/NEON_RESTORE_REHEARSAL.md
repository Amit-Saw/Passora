# PostgreSQL 18 Neon Restore Rehearsal Procedure (Non-Production)

Status: **procedure prepared, not executed.** No Neon project was created or
modified. This rehearsal uses only disposable non-production resources and a
local development dump. It must never touch the production project, branch or
database.

Deferred for the ₹0 portfolio/demo scope; retained as an optional future
recovery gate, not a completed rehearsal or authorization to create resources.

Purpose: prove that the PostgreSQL 18 client tools, the encrypted archive
format, and the restore/verification steps work against a Neon-hosted
PostgreSQL 18 target before relying on them for production recovery.

## 1. Guardrails

- Use a dedicated shell variable `DRILL_DATABASE_URL` only. Do not export
  `DATABASE_URL`, `DATABASE_URL_UNPOOLED` or any production connection string
  in this shell.
- The target must be a disposable Neon project or branch that contains no real
  data. Never create a branch from the production branch for this rehearsal.
- The target database name must start with `passora_restore_drill_`.
- `scripts/postgres_restore_drill.py` deliberately refuses non-loopback hosts.
  Do not weaken that guard. This procedure uses explicit `pg_restore` and
  `psql` commands instead.
- The archive comes from the local development database or an existing local
  drill artifact. Do not take a production dump for this rehearsal.
- Keep the passphrase out of shell history, logs and the repository.

## 2. Prerequisites

| Item | Status on 2026-12-12 |
|---|---|
| PostgreSQL 18 `pg_dump`, `pg_restore`, `psql` | Not installed locally |
| Disposable Neon non-production project (PostgreSQL 18) | Not created |
| Neon credentials or `neonctl` session | Not available |
| Encrypted archive plus passphrase file | Local drill artifact exists outside Git |
| Owner approval to create and delete the disposable project | Pending |

A `postgres:18` container may supply the client tools without installing
PostgreSQL locally. Do not reuse the PostgreSQL 17.12 container for this.

## 3. Procedure

### Step 1 - Verify client tools

```bash
pg_dump --version
pg_restore --version
psql --version
```

All three must report 18.x. Stop if any reports 17.x or lower.

### Step 2 - Choose or create the archive

Use an existing verified encrypted archive and its passphrase file, or create
one from the local development database:

```bash
python scripts/postgres_backup.py \
  --database-url "$LOCAL_DEV_DATABASE_URL" \
  --output-dir "$DRILL_WORK_DIR" \
  --passphrase-file "$BACKUP_PASSPHRASE_FILE" \
  --retention-days 1
```

Record the archive name and its SHA-256 sidecar value.

### Step 3 - Create the disposable Neon target (human, approved)

1. In the Neon console, create a separate non-production project on the Free
   plan, or use an existing project containing only disposable data.
2. Confirm its PostgreSQL version is 18.
3. Copy its **direct** connection string for the maintenance database (`postgres`)
   into `DRILL_MAINTENANCE_URL` in a protected local shell. Use `sslmode=require`;
   verify the exact host against the disposable project in the console. Do not
   print or paste a credential into logs or Git.
4. Create a *new* drill database from the maintenance connection; do not drop
   or reuse an existing database:

```bash
psql "$DRILL_MAINTENANCE_URL" -v ON_ERROR_STOP=1 \
  -c 'CREATE DATABASE passora_restore_drill_20261212;'
# Set DRILL_DATABASE_URL to the same disposable host with this new database name.
```

### Step 4 - Prove the target is not production

```bash
psql "$DRILL_DATABASE_URL" -c "SELECT current_database(), version();"
```

Confirm:

- `current_database` is `passora_restore_drill_20261212`.
- The version string contains `PostgreSQL 18`.
- The host is the disposable project's endpoint, not the production endpoint.
  Compare against the production host maintained by the owner without printing
  credentials.

Abort on any mismatch.

### Step 5 - Validate and decrypt the archive

```bash
(cd "$(dirname "$BACKUP_FILE")" && sha256sum -c "$(basename "$BACKUP_FILE" .enc).sha256")

openssl enc -d -aes-256-cbc -pbkdf2 -iter 210000 -salt \
  -in "$BACKUP_FILE" \
  -out "$DRILL_WORK_DIR/dump" \
  -pass file:"$BACKUP_PASSPHRASE_FILE"
test -s "$DRILL_WORK_DIR/dump"
pg_restore --list "$DRILL_WORK_DIR/dump" > "$DRILL_WORK_DIR/archive.list"
```

Confirm the decrypted file is non-empty and that the archive list contains the
expected Passora tables. Never run `pg_restore --list` against the encrypted file.

### Step 6 - Restore

```bash
pg_restore \
  --exit-on-error \
  --no-owner \
  --no-privileges \
  --dbname "$DRILL_DATABASE_URL" \
  "$DRILL_WORK_DIR/dump"
```

Stop on the first error. Do not retry with `--clean` against an unknown target.

### Step 7 - Verify integrity

Run each query and record the result:

```sql
SELECT version_num FROM alembic_version;
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';

SELECT count(*) AS users FROM users;
SELECT count(*) AS events FROM events;
SELECT count(*) AS bookings FROM bookings;

SELECT count(*) AS invalid_inventory
FROM events
WHERE available_seats < 0 OR available_seats > total_capacity;

SELECT count(*) AS unreconciled_events
FROM events e
WHERE e.total_capacity - e.available_seats <> COALESCE(
  (SELECT sum(b.ticket_count) FROM bookings b
   WHERE b.event_id = e.id AND b.status = 'CONFIRMED'), 0
);
```

Expected: the current Alembic revision (`c1645f90d3e2` at the time of writing),
4 public tables, matching row counts, 0 invalid inventory and 0 unreconciled
events. Row counts may differ from the earlier drill; compare against the source
database used for the dump.

### Step 8 - Optional read-only application smoke

The non-production configuration guard refuses remote database URLs, so the
application cannot be pointed at this Neon target without an approved
configuration change. Do not change the guard for the rehearsal. DB-level
verification in Step 7 is the required scope; an application smoke test against
the restored database requires a separate approval.

### Step 9 - Record and clean up

Record the evidence, then:

1. Drop the drill database **using the maintenance connection** (never connect
   to the database being dropped). Confirm the disposable host and database
   name again immediately before doing so:

```bash
psql "$DRILL_MAINTENANCE_URL" -v ON_ERROR_STOP=1 \
  -c 'DROP DATABASE passora_restore_drill_20261212 WITH (FORCE);'
```

2. Delete the disposable Neon project in the console (approved resource
   deletion).
3. Remove the temporary decrypted dump and archive list:

```bash
rm -rf "$DRILL_WORK_DIR"
```

4. Keep the encrypted archive and its sidecar according to the retention plan.

## 4. Evidence record

| Item | Result |
|---|---|
| Date / operator | Pending |
| Client tools versions | Pending |
| Archive name / SHA-256 | Pending |
| Neon project / branch (non-production) | Pending |
| Restore duration | Pending |
| Alembic revision | Pending |
| Public tables | Pending |
| Users / events / bookings | Pending |
| Invalid inventory rows | Pending |
| Unreconciled events | Pending |
| Cleanup completed | Pending |
| Result | Pending |

## 5. Failure handling

- Preserve the archive, the archive list and the Neon target for investigation.
- Do not modify the production project or reuse a production credential.
- Fix the client-tool, archive or restore cause and rerun from Step 1.
- Report the failure; never delete evidence to make the rehearsal appear
  successful.

## 6. Remaining blockers

- No PostgreSQL 18 client tools are installed.
- No disposable Neon project or credentials exist.
- The owner must approve creating and deleting the disposable Neon project.
- The application smoke test is blocked by the deliberate remote-URL guard
  unless a separate configuration is approved.
