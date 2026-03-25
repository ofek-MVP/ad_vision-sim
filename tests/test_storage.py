from __future__ import annotations

from image_engine.mock_adapter import MockImageAdapter
from models.presets import build_screen_spec
from models.schemas import (
    BatchResult,
    CandidateRunRecord,
    MockupRequest,
    PlacementDecision,
    PromptPackage,
    RankedCandidate,
    SceneSummary,
)
from storage.artifact_store import ArtifactStore
from storage.drive_client import NoOpDriveClient
from storage.experiment_logger import ExperimentLogger


def test_artifact_store_writes_expected_metadata_files(tmp_path):
    data_root = tmp_path / "data"
    logger = ExperimentLogger(data_root / "experiments" / "events.jsonl")
    store = ArtifactStore(data_root, logger, NoOpDriveClient())

    source_image = tmp_path / "store.jpg"
    source_image.write_bytes(b"image")
    request = MockupRequest(
        request_id="req-storage",
        image_path=str(source_image),
        placement_note="Place it on the checkout wall.",
        chain_name="Chain",
        store_name="Store",
        image_folder_name="image 1",
        requested_variations=1,
        max_refinement_rounds=1,
        screen_size='32"',
        mount_type="flush wall mount",
        orientation="landscape",
    )
    screen_spec = build_screen_spec(request.screen_size, request.orientation, request.mount_type)
    scene_summary = SceneSummary(
        camera_angle="front-facing",
        visible_surfaces=["feature wall"],
        candidate_zones=["feature wall"],
        obstacles=[],
        forbidden_regions=["floor plane"],
        scene_notes=["preserve geometry"],
    )
    placement = PlacementDecision(
        chosen_zone="feature wall",
        reasoning="Best visibility",
        confidence=0.9,
        risk_flags=[],
    )

    store.persist_request_context(request, screen_spec, scene_summary, placement)

    adapter = MockImageAdapter(tmp_path / "renders")
    candidate = adapter.edit_image(
        str(source_image),
        PromptPackage(
            system_goal="goal",
            edit_prompt="edit",
            negative_prompt="negative",
            placement_reasoning="reason",
        ),
        variation_index=1,
        iteration=0,
    )
    record = CandidateRunRecord(
        candidate=candidate,
        judge_result={
            "passed": True,
            "realism_score": 8.5,
            "placement_score": 8.5,
            "constraint_compliance_score": 9.8,
            "client_readiness_score": 8.5,
            "issues": [],
            "reason_tags": [],
            "summary": "passed",
        },
        approved=True,
    )
    store.persist_candidate_record(request, record)
    store.persist_batch_result(
        request,
        ranked_candidates=[RankedCandidate(candidate_id=candidate.candidate_id, rank=1, score_summary="ok")],
        batch_result=BatchResult(
            request_id=request.request_id,
            approved_candidates=[candidate],
            rejected_candidates=[],
            ranked_candidates=[RankedCandidate(candidate_id=candidate.candidate_id, rank=1, score_summary="ok")],
            top_candidate_id=candidate.candidate_id,
            summary="done",
        ),
    )

    metadata_dir = data_root / "experiments" / "Chain" / "Store" / "image 1" / "metadata"
    assert (metadata_dir / "request.json").exists()
    assert (metadata_dir / "screen_spec.json").exists()
    assert (metadata_dir / "scene_summary.json").exists()
    assert (metadata_dir / "placement.json").exists()
    assert (metadata_dir / "prompts.json").exists()
    assert (metadata_dir / "judgments.json").exists()
    assert (metadata_dir / "ranking.json").exists()
    assert (metadata_dir / "batch_result.json").exists()
