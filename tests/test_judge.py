from __future__ import annotations

from models.schemas import PlacementDecision, PromptPackage, RenderCandidate, SceneSummary
from qa.judge import QAJudge


def _scene_summary() -> SceneSummary:
    return SceneSummary(
        camera_angle="front-facing",
        visible_surfaces=["feature wall"],
        candidate_zones=["feature wall"],
        obstacles=[],
        forbidden_regions=["floor plane"],
        scene_notes=["preserve all existing geometry and object placement"],
    )


def _candidate_with_metadata(metadata: dict) -> RenderCandidate:
    return RenderCandidate(
        candidate_id="cand-1",
        variation_index=1,
        iteration=0,
        image_path="candidate.jpg",
        prompt_package=PromptPackage(
            system_goal="goal",
            edit_prompt="edit",
            negative_prompt="negative",
            placement_reasoning="reason",
        ),
        engine_name="mock",
        engine_metadata=metadata,
    )


def test_judge_fails_on_critical_reason_tag():
    judge = QAJudge()
    result = judge.evaluate(
        original_scene_summary=_scene_summary(),
        rendered_scene_summary=_scene_summary(),
        expected_placement=PlacementDecision(
            chosen_zone="feature wall",
            reasoning="Best visibility",
            confidence=0.9,
            risk_flags=[],
        ),
        candidate=_candidate_with_metadata(
            {
                "forced_scores": {
                    "realism_score": 9.0,
                    "placement_score": 9.0,
                    "constraint_compliance_score": 9.8,
                    "client_readiness_score": 9.0,
                },
                "forced_reason_tags": ["GEOMETRY_CHANGED"],
            }
        ),
    )

    assert not result.passed
    assert "GEOMETRY_CHANGED" in [tag.value for tag in result.reason_tags]


def test_judge_passes_strong_candidate():
    judge = QAJudge()
    result = judge.evaluate(
        original_scene_summary=_scene_summary(),
        rendered_scene_summary=_scene_summary(),
        expected_placement=PlacementDecision(
            chosen_zone="feature wall",
            reasoning="Best visibility",
            confidence=0.95,
            risk_flags=[],
        ),
        candidate=_candidate_with_metadata(
            {
                "forced_scores": {
                    "realism_score": 8.7,
                    "placement_score": 8.8,
                    "constraint_compliance_score": 9.9,
                    "client_readiness_score": 8.6,
                }
            }
        ),
    )

    assert result.passed
