import importlib.util
import json
import os
import shutil
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[3]


def load_script(name: str) -> Any:
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"ops_{name}", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


backup = load_script("postgres_backup")
drill = load_script("postgres_restore_drill")


def test_backup_refuses_remote_target_without_explicit_flag(tmp_path: Path) -> None:
    passphrase = tmp_path / "passphrase.txt"
    passphrase.write_text("x" * 48, encoding="utf-8")
    with pytest.raises(backup.BackupError, match="remote database target refused"):
        backup.main(
            [
                "--database-url",
                "postgresql://owner:secret@db.example.com/neondb",
                "--output-dir",
                str(tmp_path / "out"),
                "--passphrase-file",
                str(passphrase),
            ]
        )


def test_backup_refuses_docker_container_for_remote_target(tmp_path: Path) -> None:
    passphrase = tmp_path / "passphrase.txt"
    passphrase.write_text("x" * 48, encoding="utf-8")
    with pytest.raises(backup.BackupError, match="loopback targets"):
        backup.main(
            [
                "--database-url",
                "postgresql://owner:secret@db.example.com/neondb",
                "--output-dir",
                str(tmp_path / "out"),
                "--passphrase-file",
                str(passphrase),
                "--allow-remote",
                "--docker-container",
                "passora-postgres-1",
            ]
        )


def test_backup_rejects_unsupported_database_scheme() -> None:
    with pytest.raises(backup.BackupError, match="postgresql"):
        backup.parse_database_url("mysql://owner:secret@localhost/db")


def test_backup_rejects_short_passphrase(tmp_path: Path) -> None:
    passphrase = tmp_path / "passphrase.txt"
    passphrase.write_text("too-short", encoding="utf-8")
    with pytest.raises(backup.BackupError, match="at least 32 bytes"):
        backup.validate_passphrase_file(passphrase)


def test_retention_removes_only_old_backup_triplets(tmp_path: Path) -> None:
    old = tmp_path / "passora-20260101T000000Z.dump.enc"
    old.write_bytes(b"old")
    old.with_suffix(".sha256").write_text("old\n", encoding="utf-8")
    old.with_suffix(".meta.json").write_text("{}\n", encoding="utf-8")
    recent = tmp_path / "passora-20990101T000000Z.dump.enc"
    recent.write_bytes(b"new")
    unrelated = tmp_path / "notes.txt"
    unrelated.write_text("keep\n", encoding="utf-8")
    old_time = time.time() - 40 * 24 * 60 * 60
    os.utime(old, (old_time, old_time))

    removed = backup.cleanup_retention(tmp_path, 30)

    assert set(removed) == {
        old.name,
        old.with_suffix(".sha256").name,
        old.with_suffix(".meta.json").name,
    }
    assert not old.exists()
    assert recent.exists()
    assert unrelated.exists()


def test_drill_refuses_remote_or_production_named_database() -> None:
    with pytest.raises(drill.DrillError, match="loopback"):
        drill.parse_database_url("postgresql://owner:secret@db.example.com/passora_restore_drill_1")
    with pytest.raises(drill.DrillError, match="must start"):
        drill.parse_database_url("postgresql://owner:secret@localhost:5432/passora")
    with pytest.raises(drill.DrillError, match="must start"):
        drill.parse_database_url(
            "postgresql://owner:secret@localhost:5432/passora_restore_drill_UPPER"
        )


def test_drill_accepts_only_disposable_loopback_names() -> None:
    target = drill.parse_database_url(
        "postgresql://passora_test@localhost:5433/passora_restore_drill_20261212"
    )
    assert target["database"] == "passora_restore_drill_20261212"
    assert target["port"] == 5433


def test_encrypted_archive_is_validated_only_after_decryption(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    encrypted = tmp_path / "passora-20261212T000000Z.dump.enc"
    encrypted.write_bytes(b"encrypted")
    encrypted.with_suffix(".sha256").write_text(
        f"{drill.sha256_file(encrypted)}  {encrypted.name}\n", encoding="utf-8"
    )
    passphrase = tmp_path / "key"
    passphrase.write_bytes(b"x" * 32)
    calls: list[list[str]] = []

    def fake_run(command: list[str], **kwargs: Any) -> str:
        calls.append(command)
        if command[0] == "openssl":
            Path(command[command.index("-out") + 1]).write_bytes(b"custom dump")
        return ""

    monkeypatch.setattr(drill, "run", fake_run)
    drill.validate_archive(encrypted, passphrase, tmp_path / "decrypted", "openssl", "pg_restore")
    assert [command[0] for command in calls] == ["openssl", "pg_restore"]
    assert calls[-1][-1] == str(tmp_path / "decrypted")


def test_corrupted_archive_never_decrypts(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    encrypted = tmp_path / "passora-20261212T000000Z.dump.enc"
    encrypted.write_bytes(b"tampered")
    encrypted.with_suffix(".sha256").write_text("0" * 64, encoding="utf-8")
    runner = Mock()
    monkeypatch.setattr(drill, "run", runner)
    with pytest.raises(drill.DrillError, match="checksum"):
        drill.validate_archive(
            encrypted, tmp_path / "key", tmp_path / "dump", "openssl", "pg_restore"
        )
    runner.assert_not_called()


def test_empty_checksum_sidecar_is_rejected(tmp_path: Path) -> None:
    encrypted = tmp_path / "passora-20261212T000000Z.dump.enc"
    encrypted.write_bytes(b"encrypted")
    encrypted.with_suffix(".sha256").write_text("", encoding="utf-8")
    with pytest.raises(drill.DrillError, match="checksum"):
        drill.verify_checksum(encrypted)


def test_remote_drill_remains_blocked_even_with_disposable_name() -> None:
    with pytest.raises(drill.DrillError, match="loopback"):
        drill.parse_database_url("postgresql://owner@production.example/passora_restore_drill_1")


def test_cleanup_uses_maintenance_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = drill.parse_database_url("postgresql://owner@localhost/passora_restore_drill_20261212")
    calls: list[list[str]] = []

    def record_command(command: list[str], **kwargs: Any) -> str:
        calls.append(command)
        return ""

    monkeypatch.setattr(drill, "run", record_command)
    drill.drop_database(target, None, "psql")
    assert calls[0][calls[0].index("--dbname") + 1] == "postgres"
    assert "passora_restore_drill_20261212" in calls[0][-1]


def test_offsite_upload_verifies_every_file_before_success(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    artifact = tmp_path / "passora-20261212T000000Z.dump.enc"
    artifact.write_bytes(b"ciphertext")
    sidecar = artifact.with_suffix(".sha256")
    sidecar.write_text(f"{backup.sha256_file(artifact)}  {artifact.name}\n", encoding="utf-8")
    metadata = artifact.with_suffix(".meta.json")
    metadata.write_text("{}\n", encoding="utf-8")
    events: list[str] = []
    remote: dict[str, bytes] = {}

    def fake_run(command: list[str], **kwargs: Any) -> str:
        events.append(command[1])
        if command[1:3] == ["s3", "cp"]:
            source, destination = command[3:5]
            if source.startswith("s3://"):
                Path(destination).write_bytes(remote[source])
            else:
                remote[destination] = Path(source).read_bytes()
        return ""

    monkeypatch.setattr(backup, "run_storage", fake_run)
    backup.upload_verified_triplet(
        artifact, "bucket", "postgres/daily/2026/12", "https://s3.example"
    )
    assert len(remote) == 3
    assert events == ["s3"] * 6


def test_offsite_readback_corruption_is_fatal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    artifact = tmp_path / "passora-20261212T000000Z.dump.enc"
    artifact.write_bytes(b"ciphertext")
    artifact.with_suffix(".sha256").write_text(
        f"{backup.sha256_file(artifact)}  {artifact.name}\n", encoding="utf-8"
    )
    artifact.with_suffix(".meta.json").write_text("{}\n", encoding="utf-8")

    def fake_run(command: list[str], **kwargs: Any) -> str:
        if command[3].startswith("s3://"):
            Path(command[4]).write_bytes(b"corrupted")
        return ""

    monkeypatch.setattr(backup, "run_storage", fake_run)
    with pytest.raises(backup.BackupError, match="checksum mismatch"):
        backup.upload_verified_triplet(
            artifact, "bucket", "postgres/daily/2026/12", "https://s3.example"
        )


def test_missing_offsite_readback_sends_failure_alert(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    passphrase = tmp_path / "key"
    passphrase.write_bytes(b"x" * 40)
    events: list[str] = []

    def fake_run(command: list[str], **kwargs: Any) -> None:
        if command[0] == "pg_dump":
            Path(command[command.index("--file") + 1]).write_bytes(b"dump")
        elif command[0] == "openssl":
            Path(command[command.index("-out") + 1]).write_bytes(b"cipher")

    monkeypatch.setattr(backup, "run_checked", fake_run)
    monkeypatch.setattr(backup, "run_storage", lambda *args, **kwargs: "")
    monkeypatch.setattr(
        backup, "post_monitor", lambda url, payload: events.append(payload["status"])
    )
    with pytest.raises(backup.BackupError, match="off-site"):
        backup.main(
            [
                "--database-url",
                "postgresql://owner@localhost/passora",
                "--passphrase-file",
                str(passphrase),
                "--output-dir",
                str(tmp_path / "out"),
                "--s3-bucket",
                "bucket",
                "--s3-endpoint-url",
                "https://s3.example",
                "--webhook-url",
                "https://checks.example/success",
                "--failure-webhook-url",
                "https://checks.example/fail",
            ]
        )
    assert events == ["failure"]


def test_archive_encryption_round_trip(tmp_path: Path) -> None:
    if sys.platform == "win32" and not shutil.which("openssl"):
        pytest.skip("OpenSSL is not installed on the Windows workstation")
    plaintext = tmp_path / "source.dump"
    plaintext.write_bytes(b"custom-format-test-dump")
    encrypted = tmp_path / "passora-20261212T000000Z.dump.enc"
    decrypted = tmp_path / "decrypted.dump"
    passphrase = tmp_path / "key"
    passphrase.write_bytes(b"long-local-test-passphrase-not-for-production")
    backup.encrypt_dump(plaintext, encrypted, passphrase, "openssl")
    assert plaintext.read_bytes() not in encrypted.read_bytes()
    drill.run(
        [
            "openssl",
            "enc",
            "-d",
            "-aes-256-cbc",
            "-pbkdf2",
            "-iter",
            "210000",
            "-in",
            str(encrypted),
            "-out",
            str(decrypted),
            "-pass",
            f"file:{passphrase}",
        ]
    )
    assert decrypted.read_bytes() == plaintext.read_bytes()


def test_encrypt_command_never_places_passphrase_in_arguments(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    passphrase = tmp_path / "key"
    passphrase.write_bytes(b"secret-passphrase-for-local-test-only!!")
    commands: list[list[str]] = []
    monkeypatch.setattr(backup, "run_checked", lambda command: commands.append(command))
    backup.encrypt_dump(tmp_path / "dump", tmp_path / "dump.enc", passphrase, "openssl")
    assert "-aes-256-cbc" in commands[0]
    assert "-pbkdf2" in commands[0]
    assert "210000" in commands[0]
    assert passphrase.read_text(encoding="utf-8") not in " ".join(commands[0])


def test_failed_upload_does_not_send_success_heartbeat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    passphrase = tmp_path / "key"
    passphrase.write_bytes(b"x" * 40)
    events: list[str] = []

    def fake_run(command: list[str], **kwargs: Any) -> None:
        if command[0] == "pg_dump":
            Path(command[command.index("--file") + 1]).write_bytes(b"custom dump")
        if command[0] == "openssl":
            Path(command[command.index("-out") + 1]).write_bytes(b"ciphertext")

    def fail_upload(*args: Any, **kwargs: Any) -> None:
        events.append("upload")
        raise backup.BackupError("upload failed")

    monkeypatch.setattr(backup, "run_checked", fake_run)
    monkeypatch.setattr(backup, "upload_verified_triplet", fail_upload)
    monkeypatch.setattr(
        backup, "post_monitor", lambda url, payload: events.append(payload["status"])
    )
    with pytest.raises(backup.BackupError, match="upload failed"):
        backup.main(
            [
                "--database-url",
                "postgresql://owner@localhost/passora",
                "--passphrase-file",
                str(passphrase),
                "--output-dir",
                str(tmp_path / "out"),
                "--s3-bucket",
                "bucket",
                "--s3-endpoint-url",
                "https://s3.example",
                "--webhook-url",
                "https://checks.example/success",
                "--failure-webhook-url",
                "https://checks.example/fail",
            ]
        )
    assert events == ["upload", "failure"]


def test_success_heartbeat_follows_upload_verification(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    passphrase = tmp_path / "key"
    passphrase.write_bytes(b"x" * 40)
    events: list[str] = []

    def fake_run(command: list[str], **kwargs: Any) -> None:
        if command[0] == "pg_dump":
            Path(command[command.index("--file") + 1]).write_bytes(b"custom dump")
        if command[0] == "openssl":
            Path(command[command.index("-out") + 1]).write_bytes(b"ciphertext")

    monkeypatch.setattr(backup, "run_checked", fake_run)
    monkeypatch.setattr(
        backup, "upload_verified_triplet", lambda *args, **kwargs: events.append("verified")
    )
    monkeypatch.setattr(backup, "prune_storage", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        backup, "post_monitor", lambda url, payload: events.append(payload["status"])
    )
    backup.main(
        [
            "--database-url",
            "postgresql://owner@localhost/passora",
            "--passphrase-file",
            str(passphrase),
            "--output-dir",
            str(tmp_path / "out"),
            "--s3-bucket",
            "bucket",
            "--s3-endpoint-url",
            "https://s3.example",
            "--webhook-url",
            "https://checks.example/success",
            "--failure-webhook-url",
            "https://checks.example/fail",
        ]
    )
    assert events == ["verified", "success"]
    encrypted = next((tmp_path / "out" / "daily").rglob("*.dump.enc"))
    sidecar = encrypted.with_suffix(".sha256")
    metadata = json.loads(encrypted.with_suffix(".meta.json").read_text(encoding="utf-8"))
    assert sidecar.read_text(encoding="utf-8") == (
        f"{backup.sha256_file(encrypted)}  {encrypted.name}\n"
    )
    assert metadata["sha256"] == backup.sha256_file(encrypted)
    assert encrypted.read_bytes() == b"ciphertext"


def test_retention_keeps_30_daily_and_12_monthly_without_touching_other_keys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    now = datetime(2026, 12, 12, tzinfo=UTC)
    keys = [
        f"postgres/daily/{day:%Y/%m}/passora-{day:%Y%m%d}T000000Z.dump.enc"
        for day in (now - timedelta(days=offset) for offset in range(32))
    ]
    keys += [
        f"postgres/monthly/{year:04d}/passora-{year:04d}{month:02d}01T000000Z.dump.enc"
        for year, month in [(2025, 11), (2025, 12), *[(2026, m) for m in range(1, 12)]]
    ]
    keys += ["postgres/daily/notes.txt", "unrelated/passora-20200101T000000Z.dump.enc"]
    deleted: list[str] = []
    monkeypatch.setattr(backup, "list_storage_keys", lambda *args: keys)
    monkeypatch.setattr(
        backup, "delete_storage_key", lambda bucket, key, endpoint: deleted.append(key)
    )
    backup.prune_storage("bucket", "postgres", "https://s3.example", now)
    assert "postgres/daily/notes.txt" not in deleted
    assert all(not key.startswith("unrelated/") for key in deleted)
    assert any("20251101" in key for key in deleted)


def test_retention_limits_archives_not_just_age(monkeypatch: pytest.MonkeyPatch) -> None:
    now = datetime(2026, 12, 12, tzinfo=UTC)
    keys = [
        f"postgres/daily/{day:%Y/%m}/passora-{day:%Y%m%d}T000000Z.dump.enc"
        for day in (now - timedelta(days=offset * 2) for offset in range(31))
    ]
    keys += [
        "postgres/daily/2026/12/passora-20261212T120000Z.dump.enc",
        "postgres/daily/2026/12/passora-20261212T120000Z.dump.sha256",
        "postgres/daily/2026/12/passora-20261212T120000Z.dump.meta.json",
    ]
    deleted: list[str] = []
    monkeypatch.setattr(backup, "list_storage_keys", lambda *args: keys)
    monkeypatch.setattr(
        backup, "delete_storage_key", lambda bucket, key, endpoint: deleted.append(key)
    )
    backup.prune_storage("bucket", "postgres", "https://s3.example", now)
    assert "postgres/daily/2026/12/passora-20261212T000000Z.dump.enc" in deleted
    assert "postgres/daily/2026/12/passora-20261212T120000Z.dump.enc" not in deleted
    assert "postgres/daily/2026/12/passora-20261212T120000Z.dump.sha256" not in deleted
