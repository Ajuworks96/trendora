from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.db.session import check_database_health, get_engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.mark.skipif(
    os.environ.get("RUN_DB_INTEGRATION_TESTS", "0") != "1",
    reason="Set RUN_DB_INTEGRATION_TESTS=1 with a running PostgreSQL instance to run live DB checks.",
)
def test_live_postgres_health_and_tables() -> None:
    db_ok, db_info = check_database_health()
    assert db_ok is True, f"Database unreachable: {db_info.error}"

    inspector = inspect(get_engine())
    tables = set(inspector.get_table_names())
    expected = {
        "sessions",
        "assets",
        "curated_styles",
        "creative_requests",
        "generation_jobs",
        "creative_documents",
        "exports",
        "alembic_version",
    }
    assert expected.issubset(tables)

    client = TestClient(app)
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    payload = res.json()
    assert payload["status"] == "ok"
    assert payload["db_ok"] is True
    assert payload["storage_writable"] is True
    assert payload["fonts_verified_count"] == 19
