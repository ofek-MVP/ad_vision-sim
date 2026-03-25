"""Typed Pydantic contracts shared across the pipeline."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from models.enums import MountType, Orientation, ReasonTag, ScreenSize


class StrictModel(BaseModel):
    """Base model with strict shape guarantees."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class ValidationIssue(StrictModel):
    """Machine-readable validation error payload."""

    code: str
    field: str
    message: str


class ValidationResult(StrictModel):
    """Outcome of request validation."""

    is_valid: bool
    issues: list[ValidationIssue] = Field(default_factory=list)


class MockupRequest(StrictModel):
    """Incoming request payload for one store image."""

    request_id: str
    image_path: str
    placement_note: str
    chain_name: str | None = None
    store_name: str | None = None
    image_folder_name: str | None = None
    requested_variations: int = Field(default=3, ge=1, le=3)
    max_refinement_rounds: int = Field(default=3, ge=0, le=3)
    screen_size: ScreenSize
    mount_type: MountType
    orientation: Orientation

    @field_validator("request_id", "image_path", "placement_note")
    @classmethod
    def _require_non_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value

    @field_validator("chain_name", "store_name", "image_folder_name")
    @classmethod
    def _normalize_optional(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None


class ScreenSpec(StrictModel):
    """Resolved hardware selection for a single image."""

    spec_id: str
    screen_size: ScreenSize
    orientation: Orientation
    mount_type: MountType
    brightness_nits: int | None = Field(default=None, ge=1)
    hardware_notes: list[str] = Field(default_factory=list)

    @field_validator("spec_id")
    @classmethod
    def _validate_spec_id(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class SceneSummary(StrictModel):
    """Heuristic or model-produced scene understanding output."""

    camera_angle: str
    visible_surfaces: list[str] = Field(default_factory=list)
    candidate_zones: list[str] = Field(default_factory=list)
    obstacles: list[str] = Field(default_factory=list)
    forbidden_regions: list[str] = Field(default_factory=list)
    scene_notes: list[str] = Field(default_factory=list)


class PlacementDecision(StrictModel):
    """Chosen placement zone and supporting rationale."""

    chosen_zone: str
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)
    risk_flags: list[str] = Field(default_factory=list)


class PromptPackage(StrictModel):
    """Prompt payload delivered to the image-edit adapter."""

    system_goal: str
    edit_prompt: str
    negative_prompt: str
    placement_reasoning: str
    constraints_applied: list[str] = Field(default_factory=list)
    prompt_components: dict[str, str] = Field(default_factory=dict)


class RenderCandidate(StrictModel):
    """Image-edit output plus provenance metadata."""

    candidate_id: str
    variation_index: int = Field(ge=1, le=3)
    iteration: int = Field(ge=0, le=3)
    image_path: str
    prompt_package: PromptPackage
    engine_name: str
    engine_metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("candidate_id", "image_path", "engine_name")
    @classmethod
    def _validate_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class JudgeResult(StrictModel):
    """Structured QA scorecard."""

    passed: bool
    realism_score: float = Field(ge=0.0, le=10.0)
    placement_score: float = Field(ge=0.0, le=10.0)
    constraint_compliance_score: float = Field(ge=0.0, le=10.0)
    client_readiness_score: float = Field(ge=0.0, le=10.0)
    issues: list[str] = Field(default_factory=list)
    reason_tags: list[ReasonTag] = Field(default_factory=list)
    summary: str


class RefinementPlan(StrictModel):
    """Retry guidance produced after a failed QA pass."""

    should_retry: bool
    new_prompt: str
    fixes: list[str] = Field(default_factory=list)
    preserved_constraints: list[str] = Field(default_factory=list)


class RankedCandidate(StrictModel):
    """Ranked view of a candidate after judging."""

    candidate_id: str
    rank: int = Field(ge=1)
    score_summary: str


class CandidateRunRecord(StrictModel):
    """Internal record tying one candidate to its QA outcome."""

    candidate: RenderCandidate
    judge_result: JudgeResult
    refinement_plan: RefinementPlan | None = None
    approved: bool = False


class BatchResult(StrictModel):
    """Final pipeline result for a request."""

    request_id: str
    approved_candidates: list[RenderCandidate] = Field(default_factory=list)
    rejected_candidates: list[RenderCandidate] = Field(default_factory=list)
    ranked_candidates: list[RankedCandidate] = Field(default_factory=list)
    top_candidate_id: str | None = None
    summary: str


class RequestStatusRecord(StrictModel):
    """Persisted request status and optional result metadata."""

    request_id: str
    status: str
    validation: ValidationResult | None = None
    result: BatchResult | None = None

    @model_validator(mode="after")
    def _ensure_result_when_complete(self) -> "RequestStatusRecord":
        if self.status == "completed" and self.result is None:
            raise ValueError("completed requests must include a result")
        return self
