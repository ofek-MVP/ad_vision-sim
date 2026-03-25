"""Refinement planning service."""

from __future__ import annotations

from dspy_programs.modules import RefinePromptModule
from models.schemas import JudgeResult, PromptPackage, RefinementPlan
from qa.rules import HARD_CONSTRAINTS


class RefinementService:
    """Create prompt refinements from failed QA output."""

    def __init__(self, module: RefinePromptModule | None = None):
        self.module = module or RefinePromptModule()

    def plan(self, prompt_package: PromptPackage, judge_result: JudgeResult) -> RefinementPlan:
        return self.module(
            previous_prompt=prompt_package.edit_prompt,
            judge_result=judge_result,
            hard_constraints=HARD_CONSTRAINTS,
        )
