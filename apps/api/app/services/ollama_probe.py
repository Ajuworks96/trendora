from __future__ import annotations

import httpx


def check_ollama_available(base_url: str, timeout_seconds: float = 1.5) -> bool:
    """Probe local Ollama HTTP server without throwing on unreachable hosts."""
    try:
        resp = httpx.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout_seconds)
        return resp.status_code == 200
    except httpx.HTTPError:
        return False
