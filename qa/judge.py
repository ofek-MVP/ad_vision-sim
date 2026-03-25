"""QA judge facade."""

from __future__ import annotations

from dspy_programs.modules import JudgeRenderModule
from models.schemas import JudgeResult, PlacementDecision, RenderCandidate, SceneSummary
from qa.rules import evaluate_pass_policy


class QAJudge:
    """Evaluate candidates against the baseline QA policy."""

    def __init__(self, module: JudgeRenderModule | None = None):
        self.module = module or JudgeRenderModule()

    def evaluate(
        self,
        original_scene_summary: SceneSummary,
        rendered_scene_summary: SceneSummary,
        expected_placement: PlacementDecision,
        candidate: RenderCandidate,
    ) -> JudgeResult:
        result = self.module(
            original_scene_summary=original_scene_summary,
            rendered_scene_summary=rendered_scene_summary,
            expected_placement=expected_placement,
            candidate_metadata=candidate.engine_metadata,
        )
        return result.model_copy(
            update={
                "passed": evaluate_pass_policy(
                    realism_score=result.realism_score,
                    placement_score=result.placement_score,
                    constraint_compliance_score=result.constraint_compliance_score,
                    client_readiness_score=result.client_readiness_score,
                    reason_tags=result.reason_tags,
                )
            }
        )
