from __future__ import annotations

import time
from collections.abc import Generator
from functools import lru_cache
from typing import Tuple

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    settings = get_settings()
    connect_args = {}
    if settings.database_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        connect_args=connect_args,
    )


def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def check_database_health() -> Tuple[bool, OptionalError]:
    start = time.perf_counter()
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return True, DatabaseHealthResult(latency_ms=elapsed_ms, error=None)
    except Exception as exc:  # noqa: BLE001
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return False, DatabaseHealthResult(latency_ms=elapsed_ms, error=str(exc))


class DatabaseHealthResult:
    def __init__(self, latency_ms: float, error: str | None) -> None:
        self.latency_ms = latency_ms
        self.error = error


OptionalError = DatabaseHealthResult
