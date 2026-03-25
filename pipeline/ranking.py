"""Candidate ranking service."""

from __future__ import annotations

from dspy_programs.metrics import overall_score
from dspy_programs.modules import RankCandidatesModule
from models.schemas import CandidateRunRecord, RankedCandidate


class RankingService:
    """Rank approved candidates or return the best available fallback."""

    def __init__(self, module: RankCandidatesModule | None = None):
        self.module = module or RankCandidatesModule()

    def rank(self, candidate_records: list[CandidateRunRecord]) -> tuple[list[RankedCandidate], str]:
        ranked_ids, reason = self.module(candidate_records)
        by_id = {record.candidate.candidate_id: record for record in candidate_records}
        ranked_candidates: list[RankedCandidate] = []
        for rank, candidate_id in enumerate(ranked_ids, start=1):
            judge = by_id[candidate_id].judge_result
            score = overall_score(judge)
            ranked_candidates.append(
                RankedCandidate(
                    candidate_id=candidate_id,
                    rank=rank,
                    score_summary=(
                        f"overall={score}, "
                        f"constraint={judge.constraint_compliance_score}, "
                        f"placement={judge.placement_score}, "
                        f"realism={judge.realism_score}, "
                        f"readiness={judge.client_readiness_score}"
                    ),
                )
            )
        return ranked_candidates, reason
