"""Prompt-construction service."""

from __future__ import annotations

from dspy_programs.modules import BuildEditPromptModule
from models.schemas import PlacementDecision, PromptPackage, SceneSummary, ScreenSpec
from qa.rules import HARD_CONSTRAINTS


class PromptConstructionService:
    """Build component-based prompt packages for the image adapter."""

    def __init__(self, module: BuildEditPromptModule | None = None):
        self.module = module or BuildEditPromptModule()

    def build(
        self,
        scene_summary: SceneSummary,
        placement_decision: PlacementDecision,
        screen_spec: ScreenSpec,
    ) -> PromptPackage:
        return self.module(
            scene_summary=scene_summary,
            placement_decision=placement_decision,
            screen_spec=screen_spec,
            hard_constraints=HARD_CONSTRAINTS,
        )
