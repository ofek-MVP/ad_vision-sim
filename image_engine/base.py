"""Base interface for image-edit adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod

from models.schemas import PromptPackage, RenderCandidate


class BaseImageAdapter(ABC):
    """Vendor-neutral interface for image-edit operations."""

    name = "base"

    @abstractmethod
    def edit_image(
        self,
        input_image_path: str,
        prompt_package: PromptPackage,
        variation_index: int,
        iteration: int,
    ) -> RenderCandidate:
        """Return a typed render candidate for one edit attempt."""
