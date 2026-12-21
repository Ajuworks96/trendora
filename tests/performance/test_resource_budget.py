from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "infra" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from benchmark_cpu import run_benchmark  # noqa: E402


def test_cpu_latency_and_4gb_vps_memory_budget() -> None:
    metrics = run_benchmark()
    assert metrics["compose_ms"] < 2000.0
    assert metrics["warm_render_jpeg_ms"] < 15000.0
    # Combined Python API + warm Chromium process tree must stay well under 1.5 GB (leaving >= 2.5 GB on a 4 GB VPS)
    assert metrics["peak_tree_rss_mb"] < 1500.0
