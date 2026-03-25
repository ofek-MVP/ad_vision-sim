"""Baseline DSPy-style reasoning modules implemented with deterministic heuristics."""

from __future__ import annotations

from typing import Iterable

from dspy_programs.metrics import candidate_sort_key
from models.enums import ReasonTag
from models.schemas import (
    CandidateRunRecord,
    JudgeResult,
    PlacementDecision,
    PromptPackage,
    RefinementPlan,
    SceneSummary,
    ScreenSpec,
)
from qa.rules import HARD_CONSTRAINTS, evaluate_pass_policy
from qa.tags import CRITICAL_FAIL_TAGS


class ResolvePlacementModule:
    """Choose a placement zone using request note and scene cues."""

    def __call__(
        self,
        placement_note: str,
        scene_summary: SceneSummary,
        screen_spec: ScreenSpec,
    ) -> PlacementDecision:
        lower_note = placement_note.lower()
        chosen_zone = scene_summary.candidate_zones[0]
        for zone in scene_summary.candidate_zones:
            zone_tokens = [token for token in zone.lower().replace("-", " ").split() if len(token) > 3]
            if any(token in lower_note for token in zone_tokens):
                chosen_zone = zone
                break

        risk_flags: list[str] = []
        if screen_spec.mount_type.value.split()[0] not in chosen_zone.lower():
            risk_flags.append("mount-context mismatch risk")
        if any("low-clearance" in obstacle for obstacle in scene_summary.obstacles):
            risk_flags.append("clearance risk")
        if "glass reflections" in scene_summary.forbidden_regions and "fridge" in chosen_zone:
            risk_flags.append("reflective surface risk")

        confidence = max(0.55, 0.9 - (0.08 * len(risk_flags)))
        reasoning = (
            f"Selected {chosen_zone} because it matches the placement note, "
            f"supports a {screen_spec.mount_type.value}, and preserves shopper visibility."
        )
        return PlacementDecision(
            chosen_zone=chosen_zone,
            reasoning=reasoning,
            confidence=round(confidence, 2),
            risk_flags=risk_flags,
        )


class BuildEditPromptModule:
    """Compose constrained edit prompts from reusable blocks."""

    def __call__(
        self,
        scene_summary: SceneSummary,
        placement_decision: PlacementDecision,
        screen_spec: ScreenSpec,
        hard_constraints: Iterable[str] | None = None,
    ) -> PromptPackage:
        constraints = list(hard_constraints or HARD_CONSTRAINTS)
        context_block = (
            f"Use the existing retail photo as the base scene. Camera angle: {scene_summary.camera_angle}. "
            f"Visible surfaces: {', '.join(scene_summary.visible_surfaces)}."
        )
        placement_block = (
            f"Place one {screen_spec.screen_size.value} screen in {screen_spec.orientation.value} orientation "
            f"at the {placement_decision.chosen_zone} using a {screen_spec.mount_type.value}."
        )
        hardware_block = (
            f"Treat the hardware as physically mounted and sized correctly. "
            f"Brightness target: {screen_spec.brightness_nits or 'unspecified'} nits."
        )
        realism_block = (
            "The result must feel physically plausible, integrated into the store, immediately noticeable, "
            "and still naturally lit without glow, halo, pasted edges, or added reflections."
        )
        forbidden_edits_block = "Forbidden edits: " + "; ".join(constraints) + "."
        screen_content_block = (
            "The screen content must show an AdVision logo placeholder and remain visually readable "
            "without overpowering the environment."
        )

        components = {
            "context_block": context_block,
            "placement_block": placement_block,
            "hardware_block": hardware_block,
            "realism_block": realism_block,
            "forbidden_edits_block": forbidden_edits_block,
            "screen_content_block": screen_content_block,
        }
        edit_prompt = "\n".join(components.values())
        negative_prompt = (
            "Do not change geometry, move objects, alter shelves, change floor or ceiling structure, "
            "add glow, add halo, add padding, add reflections, exaggerate lighting, or make the screen float."
        )

        return PromptPackage(
            system_goal="Generate a realistic in-store screen placement mockup from an existing photo.",
            edit_prompt=edit_prompt,
            negative_prompt=negative_prompt,
            placement_reasoning=placement_decision.reasoning,
            constraints_applied=constraints,
            prompt_components=components,
        )


class JudgeRenderModule:
    """Heuristic judge used until a real multimodal judge is integrated."""

    def __call__(
        self,
        original_scene_summary: SceneSummary,
        rendered_scene_summary: SceneSummary,
        expected_placement: PlacementDecision,
        hard_constraints: Iterable[str] | None = None,
        candidate_metadata: dict | None = None,
    ) -> JudgeResult:
        metadata = candidate_metadata or {}
        forced_scores = dict(metadata.get("forced_scores", {}))
        forced_tags = [ReasonTag(tag) for tag in metadata.get("forced_reason_tags", [])]
        forced_issues = list(metadata.get("forced_issues", []))

        realism_score = forced_scores.get(
            "realism_score",
            round(max(7.8, 8.9 - 0.15 * len(expected_placement.risk_flags)), 2),
        )
        placement_score = forced_scores.get(
            "placement_score",
            round(max(7.5, 8.8 - 0.2 * len(expected_placement.risk_flags)), 2),
        )
        constraint_compliance_score = forced_scores.get("constraint_compliance_score", 9.8)
        client_readiness_score = forced_scores.get(
            "client_readiness_score",
            round(min(realism_score, placement_score, 9.0), 2),
        )

        if any("reflective" in note for note in original_scene_summary.scene_notes):
            realism_score = round(realism_score - 0.1, 2)
        if any("low-clearance" in obstacle for obstacle in rendered_scene_summary.obstacles):
            placement_score = round(placement_score - 0.2, 2)

        reason_tags = list(dict.fromkeys(forced_tags))
        issues = list(forced_issues)

        if placement_score < 8.0 and ReasonTag.BAD_PLACEMENT not in reason_tags:
            reason_tags.append(ReasonTag.BAD_PLACEMENT)
            issues.append("Placement lacks confidence or interferes with shopper flow.")
        if realism_score < 8.0 and ReasonTag.LOW_REALISM not in reason_tags:
            reason_tags.append(ReasonTag.LOW_REALISM)
            issues.append("Render realism is below the acceptance threshold.")
        if client_readiness_score < 8.0 and ReasonTag.NOT_CLIENT_READY not in reason_tags:
            reason_tags.append(ReasonTag.NOT_CLIENT_READY)
            issues.append("Candidate is not presentation-ready.")
        if constraint_compliance_score < 9.5 and not set(reason_tags) & CRITICAL_FAIL_TAGS:
            issues.append("Constraint compliance is below the required threshold.")

        passed = evaluate_pass_policy(
            realism_score=realism_score,
            placement_score=placement_score,
            constraint_compliance_score=constraint_compliance_score,
            client_readiness_score=client_readiness_score,
            reason_tags=reason_tags,
        )
        summary = (
            "Passed baseline QA."
            if passed
            else "Failed QA because one or more quality thresholds or hard constraints were violated."
        )

        return JudgeResult(
            passed=passed,
            realism_score=realism_score,
            placement_score=placement_score,
            constraint_compliance_score=constraint_compliance_score,
            client_readiness_score=client_readiness_score,
            issues=list(dict.fromkeys(issues)),
            reason_tags=reason_tags,
            summary=summary,
        )


class RefinePromptModule:
    """Produce a conservative refinement plan from judge feedback."""

    def __call__(
        self,
        previous_prompt: str,
        judge_result: JudgeResult,
        hard_constraints: Iterable[str] | None = None,
    ) -> RefinementPlan:
        constraints = list(hard_constraints or HARD_CONSTRAINTS)
        if judge_result.passed:
            return RefinementPlan(
                should_retry=False,
                new_prompt=previous_prompt,
                fixes=[],
                preserved_constraints=constraints,
            )

        fixes = judge_result.issues or [
            "Increase physical plausibility while keeping the edit subtle and constrained."
        ]
        fix_block = "Refinement focus:\n- " + "\n- ".join(fixes)
        if ReasonTag.LOW_REALISM in judge_result.reason_tags:
            fix_block += "\n- Keep the revision more conservative than the previous attempt."
        new_prompt = f"{previous_prompt}\n{fix_block}"

        return RefinementPlan(
            should_retry=True,
            new_prompt=new_prompt,
            fixes=fixes,
            preserved_constraints=constraints,
        )


class RankCandidatesModule:
    """Rank candidates using the policy-defined score order."""

    def __call__(self, candidate_judgments: list[CandidateRunRecord]) -> tuple[list[str], str]:
        approved = [record for record in candidate_judgments if record.judge_result.passed]
        pool = approved or candidate_judgments
        sorted_records = sorted(pool, key=candidate_sort_key, reverse=True)
        ranked_ids = [record.candidate.candidate_id for record in sorted_records]
        if approved:
            return ranked_ids, "Ranked approved candidates by compliance, placement, realism, and readiness."
        return ranked_ids, "No approved candidates; returning the least-bad candidate ordering."
