"""OpenAI image-edit adapter placeholder."""

from __future__ import annotations

from image_engine.base import BaseImageAdapter
from models.schemas import PromptPackage, RenderCandidate


class OpenAIImageAdapter(BaseImageAdapter):
    """Reserved adapter for future OpenAI image-edit integration."""

    name = "openai"

    def edit_image(
        self,
        input_image_path: str,
        prompt_package: PromptPackage,
        variation_index: int,
        iteration: int,
    ) -> RenderCandidate:
        raise NotImplementedError("OpenAI image editing is optional future work.")
