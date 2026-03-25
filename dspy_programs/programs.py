"""Factory helpers for the baseline DSPy-style modules."""

from __future__ import annotations

from dataclasses import dataclass

from dspy_programs.modules import (
    BuildEditPromptModule,
    JudgeRenderModule,
    RankCandidatesModule,
    RefinePromptModule,
    ResolvePlacementModule,
)


@dataclass(frozen=True)
class ProgramBundle:
    """Container for the baseline reasoning modules."""

    placement_resolver: ResolvePlacementModule
    prompt_builder: BuildEditPromptModule
    judge: JudgeRenderModule
    refiner: RefinePromptModule
    ranker: RankCandidatesModule


def load_program_bundle() -> ProgramBundle:
    """Return the baseline deterministic program set."""

    return ProgramBundle(
        placement_resolver=ResolvePlacementModule(),
        prompt_builder=BuildEditPromptModule(),
        judge=JudgeRenderModule(),
        refiner=RefinePromptModule(),
        ranker=RankCandidatesModule(),
    )
