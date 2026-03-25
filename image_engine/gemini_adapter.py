"""Gemini image-edit adapter placeholder."""

from __future__ import annotations

from image_engine.base import BaseImageAdapter
from models.schemas import PromptPackage, RenderCandidate


class GeminiImageAdapter(BaseImageAdapter):
    """Reserved adapter for future Gemini image-edit integration."""

    name = "gemini"

    def edit_image(
        self,
        input_image_path: str,
        prompt_package: PromptPackage,
        variation_index: int,
        iteration: int,
    ) -> RenderCandidate:
        raise NotImplementedError("Gemini image editing is planned for Phase 2.")
