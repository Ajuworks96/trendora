"""TRENDORA AI Render & Cleanup Worker — Milestone 01 Foundation Probe.

Full Playwright/HarfBuzz rendering loop activates in Milestone 04.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

API_DIR = Path(__file__).resolve().parents[2] / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from app.core.config import get_settings  # noqa: E402
from app.core.logging import configure_logging  # noqa: E402
from app.db.session import check_database_health  # noqa: E402
from app.services.catalog import load_bundled_fonts  # noqa: E402
from app.services.storage import LocalStorageProvider  # noqa: E402

logger = logging.getLogger("trendora.worker")


def verify_worker_readiness() -> bool:
    settings = get_settings()
    configure_logging(settings.log_level)

    db_ok, db_info = check_database_health()
    storage_ok = LocalStorageProvider(settings.storage_path).check_writable()
    fonts = load_bundled_fonts(str(settings.fonts_path))
    verified_fonts = sum(1 for fam in fonts.families if fam.license_verified)

    logger.info(
        "Worker foundation readiness | profile=%s max_render_concurrency=%s db_ok=%s storage_ok=%s fonts=%s/%s",
        settings.vps_profile,
        settings.max_render_concurrency,
        db_ok,
        storage_ok,
        verified_fonts,
        len(fonts.families),
    )
    if not db_ok:
        logger.error("Database check failed: %s", db_info.error)
    return db_ok and storage_ok and verified_fonts == len(fonts.families) and len(fonts.families) > 0


if __name__ == "__main__":
    ok = verify_worker_readiness()
    sys.exit(0 if ok else 1)
