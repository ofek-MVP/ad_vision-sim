"""End-to-end pipeline orchestration."""

from __future__ import annotations

import logging

from image_engine.base import BaseImageAdapter
from models.presets import build_screen_spec
from models.schemas import BatchResult, CandidateRunRecord, MockupRequest, RequestStatusRecord
from pipeline.intake import IntakeService
from pipeline.placement import PlacementService
from pipeline.prompting import PromptConstructionService
from pipeline.ranking import RankingService
from pipeline.refinement import RefinementService
from pipeline.scene import SceneAnalyzer
from pipeline.validation import RequestValidationError, RequestValidator
from qa.judge import QAJudge
from storage.artifact_store import ArtifactStore

logger = logging.getLogger(__name__)


class MockupOrchestrator:
    """Coordinates the modular store-mockup pipeline."""

    def __init__(
        self,
        image_adapter: BaseImageAdapter,
        artifact_store: ArtifactStore,
        intake_service: IntakeService | None = None,
        validator: RequestValidator | None = None,
        scene_analyzer: SceneAnalyzer | None = None,
        placement_service: PlacementService | None = None,
        prompt_service: PromptConstructionService | None = None,
        judge: QAJudge | None = None,
        refinement_service: RefinementService | None = None,
        ranking_service: RankingService | None = None,
    ):
        self.image_adapter = image_adapter
        self.artifact_store = artifact_store
        self.intake_service = intake_service or IntakeService()
        self.validator = validator or RequestValidator()
        self.scene_analyzer = scene_analyzer or SceneAnalyzer()
        self.placement_service = placement_service or PlacementService()
        self.prompt_service = prompt_service or PromptConstructionService()
        self.judge = judge or QAJudge()
        self.refinement_service = refinement_service or RefinementService()
        self.ranking_service = ranking_service or RankingService()
        self._statuses: dict[str, RequestStatusRecord] = {}

    def run(self, payload: MockupRequest | dict) -> BatchResult:
        request = self.intake_service.prepare(payload)
        self._statuses[request.request_id] = RequestStatusRecord(
            request_id=request.request_id,
            status="running",
        )
        logger.info("request_started", extra={"request_id": request.request_id})

        validation = self.validator.validate(request)
        if not validation.is_valid:
            self._statuses[request.request_id] = RequestStatusRecord(
                request_id=request.request_id,
                status="failed_validation",
                validation=validation,
            )
            logger.warning(
                "validation_failed",
                extra={
                    "request_id": request.request_id,
                    "issues": [issue.model_dump(mode="json") for issue in validation.issues],
                },
            )
            raise RequestValidationError(validation)

        screen_spec = build_screen_spec(request.screen_size, request.orientation, request.mount_type)
        scene_summary = self.scene_analyzer.summarize(request, screen_spec)
        placement_decision = self.placement_service.resolve(
            placement_note=request.placement_note,
            scene_summary=scene_summary,
            screen_spec=screen_spec,
        )
        self.artifact_store.persist_request_context(
            request=request,
            screen_spec=screen_spec,
            scene_summary=scene_summary,
            placement_decision=placement_decision,
        )

        candidate_records: list[CandidateRunRecord] = []
        for variation_index in range(1, request.requested_variations + 1):
            prompt_package = self.prompt_service.build(
                scene_summary=scene_summary,
                placement_decision=placement_decision,
                screen_spec=screen_spec,
            )
            candidate_records.extend(
                self._run_variation(
                    request=request,
                    scene_summary=scene_summary,
                    placement_decision=placement_decision,
                    prompt_package=prompt_package,
                    variation_index=variation_index,
                )
            )

        ranked_candidates, ranking_reason = self.ranking_service.rank(candidate_records)
        approved_candidates = [record.candidate for record in candidate_records if record.approved]
        rejected_candidates = [record.candidate for record in candidate_records if not record.approved]
        top_candidate_id = ranked_candidates[0].candidate_id if ranked_candidates else None
        summary = self._build_summary(approved_candidates, top_candidate_id, ranking_reason)

        batch_result = BatchResult(
            request_id=request.request_id,
            approved_candidates=approved_candidates,
            rejected_candidates=rejected_candidates,
            ranked_candidates=ranked_candidates,
            top_candidate_id=top_candidate_id,
            summary=summary,
        )
        self.artifact_store.persist_batch_result(
            request=request,
            ranked_candidates=ranked_candidates,
            batch_result=batch_result,
        )
        self._statuses[request.request_id] = RequestStatusRecord(
            request_id=request.request_id,
            status="completed",
            validation=validation,
            result=batch_result,
        )
        logger.info(
            "request_completed",
            extra={
                "request_id": request.request_id,
                "approved_count": len(approved_candidates),
                "rejected_count": len(rejected_candidates),
                "top_candidate_id": top_candidate_id,
            },
        )
        return batch_result

    def get_status(self, request_id: str) -> RequestStatusRecord | None:
        """Return current or final status for a request."""

        return self._statuses.get(request_id)

    def _run_variation(
        self,
        request: MockupRequest,
        scene_summary,
        placement_decision,
        prompt_package,
        variation_index: int,
    ) -> list[CandidateRunRecord]:
        records: list[CandidateRunRecord] = []
        current_prompt = prompt_package
        iteration = 0

        while True:
            candidate = self.image_adapter.edit_image(
                input_image_path=request.image_path,
                prompt_package=current_prompt,
                variation_index=variation_index,
                iteration=iteration,
            )
            judge_result = self.judge.evaluate(
                original_scene_summary=scene_summary,
                rendered_scene_summary=scene_summary,
                expected_placement=placement_decision,
                candidate=candidate,
            )
            refinement_plan = None
            approved = judge_result.passed

            if not approved and iteration < request.max_refinement_rounds:
                refinement_plan = self.refinement_service.plan(current_prompt, judge_result)

            record = CandidateRunRecord(
                candidate=candidate,
                judge_result=judge_result,
                refinement_plan=refinement_plan,
                approved=approved,
            )
            self.artifact_store.persist_candidate_record(request, record)
            records.append(record)
            logger.info(
                "candidate_evaluated",
                extra={
                    "request_id": request.request_id,
                    "candidate_id": candidate.candidate_id,
                    "variation_index": variation_index,
                    "iteration": iteration,
                    "passed": approved,
                },
            )

            if approved:
                break
            if iteration >= request.max_refinement_rounds:
                break
            if refinement_plan is None or not refinement_plan.should_retry:
                break

            updated_components = dict(current_prompt.prompt_components)
            updated_components["refinement_block"] = " | ".join(refinement_plan.fixes)
            current_prompt = current_prompt.model_copy(
                update={
                    "edit_prompt": refinement_plan.new_prompt,
                    "constraints_applied": refinement_plan.preserved_constraints,
                    "prompt_components": updated_components,
                }
            )
            iteration += 1

        return records

    def _build_summary(
        self,
        approved_candidates: list,
        top_candidate_id: str | None,
        ranking_reason: str,
    ) -> str:
        if approved_candidates:
            return (
                f"Approved {len(approved_candidates)} candidate(s). "
                f"Top approved candidate: {top_candidate_id}. {ranking_reason}"
            )
        return (
            f"No candidates passed QA. Best_available_not_approved: {top_candidate_id}. "
            f"{ranking_reason}"
        )
