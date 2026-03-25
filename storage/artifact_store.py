"""Local artifact persistence for requests, candidates, and metadata."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from models.schemas import (
    BatchResult,
    CandidateRunRecord,
    MockupRequest,
    PlacementDecision,
    RankedCandidate,
    SceneSummary,
    ScreenSpec,
)
from storage.drive_client import BaseDriveClient, NoOpDriveClient
from storage.experiment_logger import ExperimentLogger


class ArtifactStore:
    """Persist request artifacts locally and mirror the intended Drive destinations."""

    def __init__(
        self,
        base_dir: str | Path,
        experiment_logger: ExperimentLogger,
        drive_client: BaseDriveClient | None = None,
    ):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.experiment_logger = experiment_logger
        self.drive_client = drive_client or NoOpDriveClient()

    def persist_request_context(
        self,
        request: MockupRequest,
        screen_spec: ScreenSpec,
        scene_summary: SceneSummary,
        placement_decision: PlacementDecision,
    ) -> None:
        folders = self._folders_for_request(request)
        source_image = Path(request.image_path)
        input_copy_path = folders["input"] / source_image.name
        shutil.copy2(source_image, input_copy_path)

        self._write_json(folders["metadata"] / "request.json", request.model_dump(mode="json"))
        self._write_json(folders["metadata"] / "screen_spec.json", screen_spec.model_dump(mode="json"))
        self._write_json(folders["metadata"] / "scene_summary.json", scene_summary.model_dump(mode="json"))
        self._write_json(folders["metadata"] / "placement.json", placement_decision.model_dump(mode="json"))
        self.experiment_logger.log(
            "request_context_persisted",
            {"request_id": request.request_id, "root": str(folders["root"])},
        )

    def persist_candidate_record(self, request: MockupRequest, record: CandidateRunRecord) -> None:
        folders = self._folders_for_request(request)
        source_path = Path(record.candidate.image_path)
        candidate_copy = folders["candidates"] / source_path.name
        shutil.copy2(source_path, candidate_copy)

        outcome_dir = folders["approved"] if record.approved else folders["rejected"]
        outcome_copy = outcome_dir / source_path.name
        shutil.copy2(source_path, outcome_copy)

        remote_path = self.drive_client.upload_file(request, outcome_copy, approved=record.approved)
        prompt_payload = {
            "candidate_id": record.candidate.candidate_id,
            "variation_index": record.candidate.variation_index,
            "iteration": record.candidate.iteration,
            "prompt_package": record.candidate.prompt_package.model_dump(mode="json"),
        }
        judgment_payload = {
            "candidate_id": record.candidate.candidate_id,
            "approved": record.approved,
            "judge_result": record.judge_result.model_dump(mode="json"),
            "refinement_plan": (
                record.refinement_plan.model_dump(mode="json") if record.refinement_plan else None
            ),
            "local_candidate_path": str(candidate_copy),
            "local_outcome_path": str(outcome_copy),
            "remote_outcome_path": remote_path,
        }

        self._append_json_list(folders["metadata"] / "prompts.json", prompt_payload)
        self._append_json_list(folders["metadata"] / "judgments.json", judgment_payload)
        self._append_json_list(folders["metadata"] / "iterations.json", judgment_payload)
        self.experiment_logger.log(
            "candidate_persisted",
            {
                "request_id": request.request_id,
                "candidate_id": record.candidate.candidate_id,
                "approved": record.approved,
            },
        )

    def persist_batch_result(
        self,
        request: MockupRequest,
        ranked_candidates: list[RankedCandidate],
        batch_result: BatchResult,
    ) -> None:
        folders = self._folders_for_request(request)
        ranking_payload = [candidate.model_dump(mode="json") for candidate in ranked_candidates]
        self._write_json(folders["metadata"] / "ranking.json", ranking_payload)
        self._write_json(folders["metadata"] / "batch_result.json", batch_result.model_dump(mode="json"))
        self.experiment_logger.log(
            "batch_result_persisted",
            {
                "request_id": request.request_id,
                "top_candidate_id": batch_result.top_candidate_id,
                "approved_count": len(batch_result.approved_candidates),
                "rejected_count": len(batch_result.rejected_candidates),
            },
        )

    def _folders_for_request(self, request: MockupRequest) -> dict[str, Path]:
        chain_name = self._safe_segment(request.chain_name or "unknown_chain")
        store_name = self._safe_segment(request.store_name or "unknown_store")
        image_folder = self._safe_segment(request.image_folder_name or request.request_id)
        root = self.base_dir / "experiments" / chain_name / store_name / image_folder

        folders = {
            "root": root,
            "input": root / "input",
            "candidates": root / "candidates",
            "approved": root / "approved",
            "rejected": root / "rejected",
            "metadata": root / "metadata",
        }
        for folder in folders.values():
            folder.mkdir(parents=True, exist_ok=True)
        return folders

    def _write_json(self, path: Path, payload: Any) -> None:
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, default=str)

    def _append_json_list(self, path: Path, payload: Any) -> None:
        data: list[Any] = []
        if path.exists():
            with path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
        data.append(payload)
        self._write_json(path, data)

    def _safe_segment(self, value: str) -> str:
        cleaned = value.strip().replace("\\", "_").replace("/", "_")
        return cleaned or "unknown"
