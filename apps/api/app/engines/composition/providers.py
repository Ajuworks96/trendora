from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from app.schemas.document import ReferenceAnalysisResult


class VisionProvider(ABC):
    """Abstract interface for analyzing an uploaded reference layout."""

    @property
    @abstractmethod
    def provider_id(self) -> str:
        """Identifier reported honestly to callers."""

    @abstractmethod
    def analyze_reference(self, image_bytes: bytes) -> ReferenceAnalysisResult:
        """Extract layout structure, polarity, and palette without copying pixels."""


class ImageGenerationProvider(ABC):
    """Extension interface for future optional AI image generation backends."""

    @abstractmethod
    def is_available(self) -> bool:
        """Return True only when a licensed/configured generation provider is active."""

    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider mode identifier."""

    @abstractmethod
    def generate_backdrop(
        self,
        *,
        prompt: str,
        width: int,
        height: int,
    ) -> Optional[bytes]:
        """Optional backdrop generation hook; returns None when disabled."""


class DisabledImageGenProvider(ImageGenerationProvider):
    """CPU-only default image generation stub (never fakes AI image generation)."""

    def is_available(self) -> bool:
        return False

    def provider_name(self) -> str:
        return "disabled"

    def generate_backdrop(
        self,
        *,
        prompt: str,
        width: int,
        height: int,
    ) -> Optional[bytes]:
        return None
