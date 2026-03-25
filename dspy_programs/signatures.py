"""DSPy signatures or lightweight fallbacks when DSPy is unavailable."""

from __future__ import annotations

try:
    import dspy
except ImportError:  # pragma: no cover - exercised only when DSPy is not installed.
    dspy = None


if dspy is not None:
    class ResolvePlacement(dspy.Signature):
        """Resolve the most plausible placement zone for the selected hardware."""

        placement_note = dspy.InputField()
        scene_summary = dspy.InputField()
        screen_spec = dspy.InputField()
        chosen_zone = dspy.OutputField()
        reasoning = dspy.OutputField()
        confidence = dspy.OutputField()
        risk_flags = dspy.OutputField()


    class BuildEditPrompt(dspy.Signature):
        """Build an image-edit prompt constrained by the physical scene."""

        scene_summary = dspy.InputField()
        placement_decision = dspy.InputField()
        screen_spec = dspy.InputField()
        hard_constraints = dspy.InputField()
        edit_prompt = dspy.OutputField()
        negative_prompt = dspy.OutputField()
        placement_reasoning = dspy.OutputField()


    class JudgeRender(dspy.Signature):
        """Judge whether a candidate respects the visual and constraint rules."""

        original_scene_summary = dspy.InputField()
        rendered_scene_summary = dspy.InputField()
        expected_placement = dspy.InputField()
        hard_constraints = dspy.InputField()
        realism_score = dspy.OutputField()
        placement_score = dspy.OutputField()
        constraint_compliance_score = dspy.OutputField()
        client_readiness_score = dspy.OutputField()
        reason_tags = dspy.OutputField()
        issues = dspy.OutputField()
        passed = dspy.OutputField()
        summary = dspy.OutputField()


    class RefinePrompt(dspy.Signature):
        """Produce targeted fixes for a failed edit prompt."""

        previous_prompt = dspy.InputField()
        judge_result = dspy.InputField()
        hard_constraints = dspy.InputField()
        new_prompt = dspy.OutputField()
        fixes = dspy.OutputField()


    class RankCandidates(dspy.Signature):
        """Rank candidates using QA outputs."""

        candidate_judgments = dspy.InputField()
        ranked_candidate_ids = dspy.OutputField()
        ranking_reason = dspy.OutputField()
else:
    class ResolvePlacement:
        """Fallback signature specification."""

        inputs = ("placement_note", "scene_summary", "screen_spec")
        outputs = ("chosen_zone", "reasoning", "confidence", "risk_flags")


    class BuildEditPrompt:
        """Fallback signature specification."""

        inputs = ("scene_summary", "placement_decision", "screen_spec", "hard_constraints")
        outputs = ("edit_prompt", "negative_prompt", "placement_reasoning")


    class JudgeRender:
        """Fallback signature specification."""

        inputs = (
            "original_scene_summary",
            "rendered_scene_summary",
            "expected_placement",
            "hard_constraints",
        )
        outputs = (
            "realism_score",
            "placement_score",
            "constraint_compliance_score",
            "client_readiness_score",
            "reason_tags",
            "issues",
            "passed",
            "summary",
        )


    class RefinePrompt:
        """Fallback signature specification."""

        inputs = ("previous_prompt", "judge_result", "hard_constraints")
        outputs = ("new_prompt", "fixes")


    class RankCandidates:
        """Fallback signature specification."""

        inputs = ("candidate_judgments",)
        outputs = ("ranked_candidate_ids", "ranking_reason")
