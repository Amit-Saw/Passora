import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REMOTE_URL = "postgresql+psycopg://owner:secret@production.invalid/neondb"


def test_alembic_upgrade_refuses_unapproved_remote_target() -> None:
    environment = os.environ.copy()
    environment.pop("ALLOW_PRODUCTION_MIGRATIONS", None)
    environment.pop("ALLOW_PRODUCTION_DESTRUCTIVE", None)
    environment.pop("TEST_DATABASE_URL", None)
    environment.update(
        {
            "APP_ENV": "production",
            "DATABASE_URL": REMOTE_URL,
            "DATABASE_URL_UNPOOLED": REMOTE_URL,
            "JWT_SECRET": "migration-safety-test-secret-0123456789abcdef",
            "CORS_ALLOWED_ORIGINS": '["https://example.invalid"]',
        }
    )

    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
    )

    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "ALLOW_PRODUCTION_MIGRATIONS=true" in output
    assert "owner:secret" not in output
