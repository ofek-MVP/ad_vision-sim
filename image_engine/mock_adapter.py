"""Mock image adapter used for local development and tests."""

from __future__ import annotations

import shutil
from pathlib import Path
from uuid import uuid4

from image_engine.base import BaseImageAdapter
from models.schemas import PromptPackage, RenderCandidate


class MockImageAdapter(BaseImageAdapter):
    """A deterministic adapter that copies the source image as a placeholder render."""

    name = "mock"

    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def edit_image(
        self,
        input_image_path: str,
        prompt_package: PromptPackage,
        variation_index: int,
        iteration: int,
    ) -> RenderCandidate:
        source_path = Path(input_image_path)
        candidate_id = f"cand-{uuid4().hex[:12]}"
        suffix = source_path.suffix or ".bin"
        output_path = self.output_dir / f"{candidate_id}_v{variation_index}_i{iteration}{suffix}"
        shutil.copy2(source_path, output_path)

        return RenderCandidate(
            candidate_id=candidate_id,
            variation_index=variation_index,
            iteration=iteration,
            image_path=str(output_path),
            prompt_package=prompt_package,
            engine_name=self.name,
            engine_metadata={
                "adapter": self.name,
                "source_image_path": str(source_path),
                "render_mode": "copy-source-placeholder",
                "variation_index": variation_index,
                "iteration": iteration,
            },
        )
