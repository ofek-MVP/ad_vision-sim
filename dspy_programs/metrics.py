"""Shared ranking and scoring helpers for baseline reasoning programs."""

from __future__ import annotations

from models.schemas import CandidateRunRecord, JudgeResult


def candidate_sort_key(record: CandidateRunRecord) -> tuple[float, float, float, float]:
    """Return the lexicographic ranking key required by product policy."""

    judge = record.judge_result
    return (
        judge.constraint_compliance_score,
        judge.placement_score,
        judge.realism_score,
        judge.client_readiness_score,
    )


def overall_score(judge_result: JudgeResult) -> float:
    """Return a weighted summary score for human-readable ranking context."""

    return round(
        (
            judge_result.constraint_compliance_score * 0.4
            + judge_result.placement_score * 0.25
            + judge_result.realism_score * 0.2
            + judge_result.client_readiness_score * 0.15
        ),
        3,
    )
