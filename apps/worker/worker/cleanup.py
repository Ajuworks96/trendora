from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path

from app.core.config import Settings
from app.services.storage import LocalStorageProvider

logger = logging.getLogger("trendora.worker.cleanup")


@dataclass(frozen=True)
class CleanupSummary:
    uploads_removed: int
    composed_removed: int
    exports_removed: int


def _purge_expired_in_dir(directory: Path, max_age_seconds: int, now_ts: float) -> int:
    if not directory.is_dir():
        return 0
    removed = 0
    cutoff = now_ts - max(60, max_age_seconds)
    for item in directory.iterdir():
        if not item.is_file():
            continue
        try:
            if item.stat().st_mtime < cutoff:
                item.unlink(missing_ok=True)
                removed += 1
        except OSError as exc:
            logger.warning("Failed pruning %s: %s", item.name, exc)
    return removed


def run_retention_cleanup(settings: Settings, now_ts: float | None = None) -> CleanupSummary:
    """Prune expired temporary uploads, intermediate crops, and old exports safely."""
    current = now_ts if now_ts is not None else time.time()
    storage = LocalStorageProvider(settings.storage_path)
    storage.ensure_directories()

    asset_ttl = settings.asset_retention_hours * 3600
    export_ttl = settings.export_retention_hours * 3600

    uploads_removed = _purge_expired_in_dir(storage.uploads_dir, asset_ttl, current)
    composed_removed = _purge_expired_in_dir(storage.root_dir / "composed", asset_ttl, current)
    exports_removed = _purge_expired_in_dir(storage.exports_dir, export_ttl, current)

    return CleanupSummary(
        uploads_removed=uploads_removed,
        composed_removed=composed_removed,
        exports_removed=exports_removed,
    )
