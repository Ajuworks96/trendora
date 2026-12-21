from __future__ import annotations

import os
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.engines.export.renderer import render_inspect_and_export, shutdown_render_manager  # noqa: E402
from app.engines.layout.composer import compose_creative_suite  # noqa: E402
from app.schemas.document import ComposeRequest  # noqa: E402
from app.services.storage import LocalStorageProvider  # noqa: E402


def measure_process_tree_rss_mb(root_pid: int) -> tuple[float, float]:
    """Measure RSS (MB) of current Python process and Chromium helper processes."""
    try:
        out = subprocess.check_output(["ps", "-eo", "pid,ppid,rss,command"], text=True)
        children: dict[int, list[int]] = {}
        rss_by_pid: dict[int, int] = {}
        cmd_by_pid: dict[int, str] = {}
        for line in out.splitlines()[1:]:
            parts = line.split(None, 3)
            if len(parts) < 4:
                continue
            pid, ppid, rss_kb = int(parts[0]), int(parts[1]), int(parts[2])
            rss_by_pid[pid] = rss_kb
            cmd_by_pid[pid] = parts[3]
            children.setdefault(ppid, []).append(pid)

        visited: set[int] = set()
        queue = [root_pid]
        tree_kb = 0
        while queue:
            cur = queue.pop()
            if cur in visited:
                continue
            visited.add(cur)
            tree_kb += rss_by_pid.get(cur, 0)
            queue.extend(children.get(cur, []))

        py_mb = round(tree_kb / 1024.0, 1)
        return py_mb, py_mb
    except Exception:
        self_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        divisor = 1024 * 1024 if sys.platform == "darwin" else 1024
        val = round(self_rss / divisor, 1)
        return val, val


def run_benchmark() -> dict[str, float]:
    with tempfile.TemporaryDirectory() as tmp:
        settings = get_settings().model_copy(update={"storage_root": tmp})
        storage = LocalStorageProvider(settings.storage_path)

        # 1. Measure Compose (Engines 01-05)
        t0 = time.perf_counter()
        comp = compose_creative_suite(
            req=ComposeRequest(
                prompt='Create a Malayalam story for "പ്രതീക്ഷയുടെ പുതിയ പുലരി" ₹2,450',
                format_key="instagram_story",
            ),
            settings=settings,
        )
        compose_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        # 2. Cold Playwright Render + Quality Inspection + PNG Export (1080x1920)
        t1 = time.perf_counter()
        render_inspect_and_export(
            doc=comp.documents[0],
            export_format="png",
            locked_segments=comp.brief.text_lock.locked_segments,
            settings=settings,
            storage=storage,
        )
        cold_render_ms = round((time.perf_counter() - t1) * 1000.0, 1)

        # 3. Warm Playwright Render + Quality Inspection + JPEG Export (1080x1920)
        t2 = time.perf_counter()
        render_inspect_and_export(
            doc=comp.documents[1],
            export_format="jpeg",
            locked_segments=comp.brief.text_lock.locked_segments,
            settings=settings,
            storage=storage,
        )
        warm_render_ms = round((time.perf_counter() - t2) * 1000.0, 1)

        py_mb, total_mb = measure_process_tree_rss_mb(os.getpid())
        shutdown_render_manager()

        return {
            "compose_ms": compose_ms,
            "cold_render_png_ms": cold_render_ms,
            "warm_render_jpeg_ms": warm_render_ms,
            "python_rss_mb": py_mb,
            "peak_tree_rss_mb": total_mb,
        }


if __name__ == "__main__":
    results = run_benchmark()
    for k, v in results.items():
        print(f"{k}: {v}")
