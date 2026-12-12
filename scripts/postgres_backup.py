#!/usr/bin/env python3
"""Create an encrypted, integrity-checked PostgreSQL logical backup.

The tool is intentionally independent of application code and has no
third-party Python dependencies. It shells out to PostgreSQL client tools and
OpenSSL, which must be installed on the backup host.

Example:
    python scripts/postgres_backup.py \
        --database-url "$DATABASE_URL_UNPOOLED" \
        --output-dir /var/backups/passora \
        --passphrase-file /etc/passora/backup.passphrase \
        --retention-days 30

Remote targets require --allow-remote. Backups are read-only, but the explicit
flag keeps accidental target selection visible.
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
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import unquote, urlsplit

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
BACKUP_NAME = re.compile(r"^passora-\d{8}T\d{6}Z\.dump\.enc$")
CIPHER = "aes-256-cbc"
PBKDF2_ITERATIONS = 210_000
MIN_PASSPHRASE_BYTES = 32


class BackupError(RuntimeError):
    """Raised when a backup cannot be completed safely."""


def is_local_host(host: str) -> bool:
    return host.lower() in LOCAL_HOSTS


def parse_database_url(url: str) -> dict[str, str | int]:
    parsed = urlsplit(url)
    if parsed.scheme not in {"postgresql", "postgresql+psycopg"}:
        raise BackupError("database URL must use postgresql or postgresql+psycopg")
    database = parsed.path.lstrip("/")
    if not database:
        raise BackupError("database URL must include a database name")
    host = parsed.hostname or ""
    if not host:
        raise BackupError("database URL must include a host")
    return {
        "host": host,
        "port": parsed.port or 5432,
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "database": database,
    }


def validate_passphrase_file(path: Path) -> None:
    if not path.is_file():
        raise BackupError(f"passphrase file not found: {path}")
    if path.stat().st_size < MIN_PASSPHRASE_BYTES:
        raise BackupError(f"passphrase file must contain at least {MIN_PASSPHRASE_BYTES} bytes")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def secure_delete(path: Path) -> None:
    """Overwrite a plaintext dump before unlinking when the filesystem allows it."""
    try:
        size = path.stat().st_size
        with path.open("r+b") as handle:
            remaining = size
            chunk = b"\0" * 1024 * 1024
            while remaining:
                write_size = min(remaining, len(chunk))
                handle.write(chunk[:write_size])
                remaining -= write_size
            handle.flush()
            os.fsync(handle.fileno())
    except OSError:
        pass
    path.unlink(missing_ok=True)


def run_checked(
    command: list[str],
    *,
    env: dict[str, str] | None = None,
    stdin_path: Path | None = None,
    stdout_path: Path | None = None,
    quiet_stdout: bool = False,
) -> None:
    stdin = stdin_path.open("rb") if stdin_path else None
    stdout = stdout_path.open("wb") if stdout_path else None
    try:
        subprocess.run(
            command,
            check=True,
            env=env,
            stdin=stdin,
            stdout=subprocess.DEVNULL if quiet_stdout else stdout,
            stderr=subprocess.PIPE,
            text=False,
        )
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or b"").decode("utf-8", errors="replace").strip()
        raise BackupError(f"command failed ({command[0]}): {detail[-500:]}") from exc
    finally:
        if stdin:
            stdin.close()
        if stdout:
            stdout.close()


def pg_environment(target: dict[str, str | int]) -> dict[str, str]:
    env = os.environ.copy()
    password = str(target["password"])
    if password:
        env["PGPASSWORD"] = password
    return env


def dump_command(
    target: dict[str, str | int],
    dump_path: Path,
    *,
    docker_container: str | None,
    pg_dump: str,
) -> list[str]:
    options = [
        "--format=custom",
        "--no-owner",
        "--no-privileges",
        "--compress=9",
    ]
    if docker_container:
        return [
            "docker",
            "exec",
            docker_container,
            "pg_dump",
            "-U",
            str(target["user"] or "postgres"),
            "-d",
            str(target["database"]),
            *options,
        ]
    return [
        pg_dump,
        "--host",
        str(target["host"]),
        "--port",
        str(target["port"]),
        "--username",
        str(target["user"] or "postgres"),
        "--dbname",
        str(target["database"]),
        *options,
        "--file",
        str(dump_path),
    ]


def validate_dump(dump_path: Path, *, docker_container: str | None, pg_restore: str) -> None:
    if docker_container:
        run_checked(
            ["docker", "exec", "-i", docker_container, "pg_restore", "--list"],
            stdin_path=dump_path,
            quiet_stdout=True,
        )
    else:
        run_checked([pg_restore, "--list", str(dump_path)], quiet_stdout=True)


def encrypt_dump(dump_path: Path, output_path: Path, passphrase_file: Path, openssl: str) -> None:
    run_checked(
        [
            openssl,
            "enc",
            f"-{CIPHER}",
            "-pbkdf2",
            "-iter",
            str(PBKDF2_ITERATIONS),
            "-salt",
            "-in",
            str(dump_path),
            "-out",
            str(output_path),
            "-pass",
            f"file:{passphrase_file}",
        ]
    )


def cleanup_retention(output_dir: Path, retention_days: int) -> list[str]:
    if retention_days <= 0:
        return []
    cutoff = datetime.now(UTC) - timedelta(days=retention_days)
    removed: list[str] = []
    for encrypted in sorted(output_dir.glob("passora-*.dump.enc")):
        if not BACKUP_NAME.match(encrypted.name):
            continue
        modified = datetime.fromtimestamp(encrypted.stat().st_mtime, tz=UTC)
        if modified >= cutoff:
            continue
        for candidate in (
            encrypted,
            encrypted.with_suffix(".sha256"),
            encrypted.with_suffix(".meta.json"),
        ):
            if candidate.exists():
                candidate.unlink()
                removed.append(candidate.name)
    return removed


def post_monitor(url: str | None, payload: dict[str, object]) -> None:
    if not url:
        return
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15):
            return
    except Exception as exc:  # noqa: BLE001 - monitoring must not hide backup failure
        raise BackupError(f"monitoring webhook failed: {type(exc).__name__}") from exc


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-url", required=True)
    parser.add_argument("--output-dir", default="backups")
    parser.add_argument("--passphrase-file", required=True)
    parser.add_argument("--retention-days", type=int, default=30)
    parser.add_argument("--allow-remote", action="store_true")
    parser.add_argument("--webhook-url")
    parser.add_argument("--pg-dump", default="pg_dump")
    parser.add_argument("--pg-restore", default="pg_restore")
    parser.add_argument("--openssl", default="openssl")
    parser.add_argument(
        "--docker-container",
        help="Run PostgreSQL client commands inside this local Docker container.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    started = time.monotonic()
    target = parse_database_url(args.database_url)
    if not is_local_host(str(target["host"])) and not args.allow_remote:
        raise BackupError("remote database target refused; pass --allow-remote after review")
    if args.docker_container and not is_local_host(str(target["host"])):
        raise BackupError("--docker-container is only supported for loopback targets")
    passphrase_file = Path(args.passphrase_file).expanduser().resolve()
    validate_passphrase_file(passphrase_file)
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    if (
        args.docker_container
        and not args.docker_container.replace("-", "").replace("_", "").isalnum()
    ):
        raise BackupError("docker container name contains unsupported characters")

    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    encrypted = output_dir / f"passora-{timestamp}.dump.enc"
    checksum_path = encrypted.with_suffix(".sha256")
    metadata_path = encrypted.with_suffix(".meta.json")
    if encrypted.exists():
        raise BackupError(f"refusing to overwrite existing backup: {encrypted.name}")

    with tempfile.TemporaryDirectory(prefix="passora-backup-") as temp_dir:
        dump_path = Path(temp_dir) / "passora.dump"
        command = dump_command(
            target,
            dump_path,
            docker_container=args.docker_container,
            pg_dump=args.pg_dump,
        )
        if args.docker_container:
            run_checked(command, stdout_path=dump_path)
        else:
            run_checked(command, env=pg_environment(target))
        if not dump_path.exists() or dump_path.stat().st_size == 0:
            raise BackupError("pg_dump produced an empty file")
        validate_dump(
            dump_path,
            docker_container=args.docker_container,
            pg_restore=args.pg_restore,
        )
        try:
            encrypt_dump(dump_path, encrypted, passphrase_file, args.openssl)
        except BackupError:
            encrypted.unlink(missing_ok=True)
            raise
        secure_delete(dump_path)

    checksum = sha256_file(encrypted)
    checksum_path.write_text(f"{checksum}  {encrypted.name}\n", encoding="utf-8")
    metadata = {
        "format_version": 1,
        "created_at": datetime.now(UTC).isoformat(),
        "cipher": CIPHER,
        "pbkdf2_iterations": PBKDF2_ITERATIONS,
        "database_host": target["host"],
        "database_name": target["database"],
        "encrypted_bytes": encrypted.stat().st_size,
        "sha256": checksum,
        "pg_dump_options": "custom,no-owner,no-privileges,compress=9",
    }
    metadata_path.write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    removed = cleanup_retention(output_dir, args.retention_days)
    duration = round(time.monotonic() - started, 2)
    summary = {
        "status": "success",
        "backup": encrypted.name,
        "sha256": checksum,
        "encrypted_bytes": encrypted.stat().st_size,
        "database_host": target["host"],
        "database_name": target["database"],
        "retention_removed": removed,
        "duration_seconds": duration,
    }
    post_monitor(args.webhook_url, summary)
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BackupError as error:
        print(f"backup failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
