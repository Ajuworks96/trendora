from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class StorageProvider(ABC):
    """Abstract storage adapter allowing future S3-compatible backends."""

    @abstractmethod
    def resolve_safe_path(self, relative_key: str) -> Path:
        """Resolve a storage key strictly within the root boundary."""

    @abstractmethod
    def check_writable(self) -> bool:
        """Verify storage root exists and is writable."""


class LocalStorageProvider(StorageProvider):
    """Local filesystem storage provider with strict path-traversal confinement."""

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir.resolve()
        self.uploads_dir = self.root_dir / "uploads"
        self.exports_dir = self.root_dir / "exports"

    def ensure_directories(self) -> None:
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.exports_dir.mkdir(parents=True, exist_ok=True)

    def resolve_safe_path(self, relative_key: str) -> Path:
        cleaned = relative_key.lstrip("/")
        candidate = (self.root_dir / cleaned).resolve()
        if not candidate.is_relative_to(self.root_dir):
            raise ValueError(f"Unsafe storage path traversal attempted: {relative_key}")
        return candidate

    def check_writable(self) -> bool:
        try:
            self.ensure_directories()
            probe_file = self.root_dir / ".health_write_probe"
            probe_file.write_text("ok", encoding="utf-8")
            probe_file.unlink(missing_ok=True)
            return True
        except OSError:
            return False
