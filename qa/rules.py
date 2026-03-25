"""QA pass/fail policy and hard constraints."""

from __future__ import annotations

from typing import Iterable

from models.enums import ReasonTag
from qa.tags import CRITICAL_FAIL_TAGS


HARD_CONSTRAINTS = [
    "never change store geometry",
    "never move objects",
    "never modify shelves, walls, fridges, floor, or ceiling structure",
    "never significantly change lighting",
    "allow only extremely subtle lighting adaptation if required",
    "never add reflections",
    "never add glow",
    "never add halo",
    "never add padding around the screen",
    "never make the screen look pasted, floating, or physically implausible",
    "preserve original spatial realism",
]

PASS_THRESHOLDS = {
    "realism_score": 8.0,
    "placement_score": 8.0,
    "constraint_compliance_score": 9.5,
    "client_readiness_score": 8.0,
}


def has_critical_fail(reason_tags: Iterable[ReasonTag]) -> bool:
    """Return whether any critical hard-constraint tag is present."""

    return bool(set(reason_tags) & CRITICAL_FAIL_TAGS)


def evaluate_pass_policy(
    realism_score: float,
    placement_score: float,
    constraint_compliance_score: float,
    client_readiness_score: float,
    reason_tags: Iterable[ReasonTag],
) -> bool:
    """Apply the mandatory QA policy."""

    if has_critical_fail(reason_tags):
        return False

    return (
        realism_score >= PASS_THRESHOLDS["realism_score"]
        and placement_score >= PASS_THRESHOLDS["placement_score"]
        and constraint_compliance_score >= PASS_THRESHOLDS["constraint_compliance_score"]
        and client_readiness_score >= PASS_THRESHOLDS["client_readiness_score"]
    )
