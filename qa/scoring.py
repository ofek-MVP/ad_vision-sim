"""QA scoring helpers."""

from __future__ import annotations

from dspy_programs.metrics import overall_score
from models.schemas import JudgeResult


def summarize_scores(judge_result: JudgeResult) -> str:
    """Create a compact human-readable score summary."""

    summary_score = overall_score(judge_result)
    return (
        f"overall={summary_score}, "
        f"constraint={judge_result.constraint_compliance_score}, "
        f"placement={judge_result.placement_score}, "
        f"realism={judge_result.realism_score}, "
        f"readiness={judge_result.client_readiness_score}"
    )
