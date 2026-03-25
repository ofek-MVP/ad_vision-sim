"""Placement resolution service."""

from __future__ import annotations

from dspy_programs.modules import ResolvePlacementModule
from models.schemas import PlacementDecision, SceneSummary, ScreenSpec


class PlacementService:
    """Resolve a placement decision from scene context and hardware."""

    def __init__(self, module: ResolvePlacementModule | None = None):
        self.module = module or ResolvePlacementModule()

    def resolve(
        self,
        placement_note: str,
        scene_summary: SceneSummary,
        screen_spec: ScreenSpec,
    ) -> PlacementDecision:
        return self.module(
            placement_note=placement_note,
            scene_summary=scene_summary,
            screen_spec=screen_spec,
        )
