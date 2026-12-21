from __future__ import annotations

import hashlib
import threading
import time
from collections import deque

from fastapi import HTTPException, Request, status


class SlidingWindowRateLimiter:
    """Lightweight CPU/RAM-safe in-memory IP limiter honoring daily generation caps."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._buckets: dict[tuple[str, str], deque[float]] = {}

    def check_and_record(
        self,
        *,
        client_id: str,
        scope: str,
        limit: int,
        window_seconds: int = 86_400,
    ) -> int:
        """Record an action for (client_id, scope) or raise 429 if limit reached."""
        now = time.time()
        cutoff = now - max(1, window_seconds)
        key = (client_id, scope)

        with self._lock:
            entries = self._buckets.setdefault(key, deque())
            while entries and entries[0] < cutoff:
                entries.popleft()
            if len(entries) >= max(1, limit):
                retry_after = max(1, int(round(entries[0] + window_seconds - now)))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    headers={"Retry-After": str(retry_after)},
                    detail={
                        "code": "rate_limit_exceeded",
                        "message": f"Generation limit ({limit} per {window_seconds // 3600 or 1}h) reached for {scope}.",
                    },
                )
            entries.append(now)
            return max(0, limit - len(entries))

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()


_GLOBAL_LIMITER = SlidingWindowRateLimiter()


def extract_client_id(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
    raw_ip = forwarded or (request.client.host if request.client else "unknown")
    return hashlib.sha256(raw_ip.encode("utf-8")).hexdigest()[:24]


def enforce_rate_limit(request: Request, *, scope: str, daily_limit: int) -> int:
    return _GLOBAL_LIMITER.check_and_record(
        client_id=extract_client_id(request),
        scope=scope,
        limit=daily_limit,
        window_seconds=86_400,
    )


def reset_rate_limits() -> None:
    _GLOBAL_LIMITER.reset()
