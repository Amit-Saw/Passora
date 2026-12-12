import importlib.util
import os
import time
from pathlib import Path
from typing import Any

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
