#!/usr/bin/env python3
"""Restore an encrypted Passora backup into a disposable PostgreSQL database.

This tool is for recovery drills only. It refuses remote hosts and database
names that do not start with ``passora_restore_drill_``, so it cannot overwrite
a production or development database by accident.

Example:
    python scripts/postgres_restore_drill.py \
        --backup-file backups/passora-20261212T120000Z.dump.enc \
        --passphrase-file /etc/passora/backup.passphrase \
        --drill-database-url "$DRILL_DATABASE_URL" \
        --docker-container passora-postgres-test-1 \
        --recreate --drop-after

The drill verifies the encrypted checksum, decrypts into a temporary directory,
restores with pg_restore --exit-on-error, and checks migration, table, row and
inventory integrity. It never contacts production.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import unquote, urlsplit

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
DRILL_DATABASE = re.compile(r"^passora_restore_drill_[a-z0-9_]+$")
CIPHER = "aes-256-cbc"
PBKDF2_ITERATIONS = 210_000


class DrillError(RuntimeError):
    """Raised when a restore drill cannot proceed safely."""


def parse_database_url(url: str) -> dict[str, str | int]:
    parsed = urlsplit(url)
    if parsed.scheme not in {"postgresql", "postgresql+psycopg"}:
        raise DrillError("drill URL must use postgresql or postgresql+psycopg")
    database = parsed.path.lstrip("/")
    if not DRILL_DATABASE.match(database):
        raise DrillError(
            "drill database name must start with passora_restore_drill_ "
            "and contain only lowercase letters, digits and underscores"
        )
    host = parsed.hostname or ""
    if host.lower() not in LOCAL_HOSTS:
        raise DrillError("drill database must be on a loopback host")
    return {
        "host": host,
        "port": parsed.port or 5432,
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "database": database,
    }


def validate_passphrase_file(path: Path) -> None:
    if not path.is_file() or path.stat().st_size < 32:
        raise DrillError("passphrase file is missing or shorter than 32 bytes")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_checksum(backup: Path) -> str:
    sidecar = backup.with_suffix(".sha256")
    if not sidecar.is_file():
        raise DrillError(f"checksum sidecar not found: {sidecar.name}")
    tokens = sidecar.read_text(encoding="utf-8").split()
    if not tokens or not re.fullmatch(r"[0-9a-f]{64}", tokens[0]):
        raise DrillError("encrypted backup checksum sidecar is invalid")
    expected = tokens[0]
    actual = sha256_file(backup)
    if expected != actual:
        raise DrillError("encrypted backup checksum does not match its sidecar")
    return actual


def run(
    command: list[str],
    *,
    env: dict[str, str] | None = None,
    stdin_path: Path | None = None,
    capture: bool = False,
) -> str:
    stdin = stdin_path.open("rb") if stdin_path else None
    try:
        result = subprocess.run(
            command,
            check=True,
            env=env,
            stdin=stdin,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE,
            text=capture,
        )
    except subprocess.CalledProcessError as exc:
        stderr = (
            exc.stderr
            if isinstance(exc.stderr, str)
            else (exc.stderr or b"").decode("utf-8", errors="replace")
        )
        raise DrillError(f"command failed ({command[0]}): {stderr.strip()[-500:]}") from exc
    finally:
        if stdin:
            stdin.close()
    return result.stdout if capture else ""


def pg_environment(target: dict[str, str | int]) -> dict[str, str]:
    env = os.environ.copy()
    password = str(target["password"])
    if password:
        env["PGPASSWORD"] = password
    return env


def admin_command(
    target: dict[str, str | int], sql: str, docker_container: str | None, psql: str = "psql"
) -> list[str]:
    if docker_container:
        return [
            "docker",
            "exec",
            docker_container,
            "psql",
            "-U",
            str(target["user"] or "postgres"),
            "-d",
            "postgres",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            sql,
        ]
    return [
        psql,
        "--host",
        str(target["host"]),
        "--port",
        str(target["port"]),
        "--username",
        str(target["user"] or "postgres"),
        "--dbname",
        "postgres",
        "-v",
        "ON_ERROR_STOP=1",
        "-c",
        sql,
    ]


def query(
    target: dict[str, str | int],
    sql: str,
    docker_container: str | None,
    psql: str,
) -> str:
    if docker_container:
        command = [
            "docker",
            "exec",
            docker_container,
            "psql",
            "-U",
            str(target["user"] or "postgres"),
            "-d",
            str(target["database"]),
            "-tA",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            sql,
        ]
    else:
        command = [
            psql,
            "--host",
            str(target["host"]),
            "--port",
            str(target["port"]),
            "--username",
            str(target["user"] or "postgres"),
            "--dbname",
            str(target["database"]),
            "-tA",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            sql,
        ]
    return run(command, env=pg_environment(target), capture=True).strip()


def recreate_database(target: dict[str, str | int], docker_container: str | None) -> None:
    database = str(target["database"])
    run(
        admin_command(
            target, f'DROP DATABASE IF EXISTS "{database}" WITH (FORCE);', docker_container
        ),
        env=pg_environment(target),
        capture=True,
    )
    run(
        admin_command(target, f'CREATE DATABASE "{database}";', docker_container),
        env=pg_environment(target),
        capture=True,
    )


def drop_database(
    target: dict[str, str | int], docker_container: str | None, psql: str = "psql"
) -> None:
    run(
        admin_command(
            target,
            f'DROP DATABASE IF EXISTS "{target["database"]}" WITH (FORCE);',
            docker_container,
            psql,
        ),
        env=pg_environment(target),
        capture=True,
    )


def validate_archive(
    backup: Path, passphrase: Path, dump_path: Path, openssl: str, pg_restore: str
) -> str:
    checksum = verify_checksum(backup)
    validate_passphrase_file(passphrase)
    run(
        [
            openssl,
            "enc",
            "-d",
            f"-{CIPHER}",
            "-pbkdf2",
            "-iter",
            str(PBKDF2_ITERATIONS),
            "-in",
            str(backup),
            "-out",
            str(dump_path),
            "-pass",
            f"file:{passphrase}",
        ]
    )
    if not dump_path.is_file() or dump_path.stat().st_size == 0:
        raise DrillError("decrypted archive is empty")
    run([pg_restore, "--list", str(dump_path)], capture=True)
    return checksum


def restore(
    target: dict[str, str | int],
    dump_path: Path,
    docker_container: str | None,
    pg_restore: str,
) -> None:
    options = [
        "--clean",
        "--if-exists",
        "--no-owner",
        "--no-privileges",
        "--exit-on-error",
    ]
    if docker_container:
        command = [
            "docker",
            "exec",
            "-i",
            docker_container,
            "pg_restore",
            "-U",
            str(target["user"] or "postgres"),
            "-d",
            str(target["database"]),
            *options,
        ]
        run(command, stdin_path=dump_path)
    else:
        command = [
            pg_restore,
            "--host",
            str(target["host"]),
            "--port",
            str(target["port"]),
            "--username",
            str(target["user"] or "postgres"),
            "--dbname",
            str(target["database"]),
            *options,
            str(dump_path),
        ]
        run(command, env=pg_environment(target))


def collect_checks(
    target: dict[str, str | int], docker_container: str | None, psql: str
) -> dict[str, object]:
    migration_revision = query(
        target, "SELECT version_num FROM alembic_version LIMIT 1;", docker_container, psql
    )
    public_tables = int(
        query(
            target,
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_schema = 'public' AND table_type = 'BASE TABLE';",
            docker_container,
            psql,
        )
    )
    events = int(query(target, "SELECT count(*) FROM events;", docker_container, psql))
    users = int(query(target, "SELECT count(*) FROM users;", docker_container, psql))
    bookings = int(query(target, "SELECT count(*) FROM bookings;", docker_container, psql))
    invalid_inventory = int(
        query(
            target,
            "SELECT count(*) FROM events "
            "WHERE available_seats < 0 OR available_seats > total_capacity;",
            docker_container,
            psql,
        )
    )
    if not migration_revision:
        raise DrillError("restored database has no Alembic revision")
    if public_tables < 4:
        raise DrillError("restored database is missing expected public tables")
    if invalid_inventory != 0:
        raise DrillError("restored database contains invalid inventory")
    return {
        "migration_revision": migration_revision,
        "public_tables": public_tables,
        "events": events,
        "users": users,
        "bookings": bookings,
        "invalid_inventory": invalid_inventory,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup-file", required=True)
    parser.add_argument("--passphrase-file", required=True)
    parser.add_argument("--drill-database-url", required=True)
    parser.add_argument("--recreate", action="store_true")
    parser.add_argument("--drop-after", action="store_true")
    parser.add_argument("--pg-restore", default="pg_restore")
    parser.add_argument("--psql", default="psql")
    parser.add_argument("--openssl", default="openssl")
    parser.add_argument("--docker-container")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    started = time.monotonic()
    backup = Path(args.backup_file).expanduser().resolve()
    if not backup.is_file():
        raise DrillError(f"backup file not found: {backup}")
    passphrase = Path(args.passphrase_file).expanduser().resolve()
    target = parse_database_url(args.drill_database_url)
    if (
        args.docker_container
        and not args.docker_container.replace("-", "").replace("_", "").isalnum()
    ):
        raise DrillError("docker container name contains unsupported characters")
    with tempfile.TemporaryDirectory(prefix="passora-restore-drill-") as temp_dir:
        dump_path = Path(temp_dir) / "restore.dump"
        checksum = validate_archive(backup, passphrase, dump_path, args.openssl, args.pg_restore)
        if args.recreate:
            recreate_database(target, args.docker_container)
        restore(target, dump_path, args.docker_container, args.pg_restore)
        checks = collect_checks(target, args.docker_container, args.psql)
        if args.drop_after:
            drop_database(target, args.docker_container, args.psql)
        checks["database_dropped"] = bool(args.drop_after)

    summary = {
        "status": "success",
        "backup": backup.name,
        "sha256": checksum,
        "duration_seconds": round(time.monotonic() - started, 2),
        **checks,
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except DrillError as error:
        print(f"restore drill failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
