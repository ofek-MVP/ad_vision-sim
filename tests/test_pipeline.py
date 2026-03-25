from __future__ import annotations

from fastapi.testclient import TestClient

from app import dependencies
from app.main import create_app
from image_engine.mock_adapter import MockImageAdapter
from models.schemas import CandidateRunRecord, JudgeResult, PromptPackage, RenderCandidate
from pipeline.orchestrator import MockupOrchestrator
from pipeline.ranking import RankingService
from qa.judge import QAJudge
from storage.artifact_store import ArtifactStore
from storage.drive_client import NoOpDriveClient
from storage.experiment_logger import ExperimentLogger


class AlwaysFailAdapter(MockImageAdapter):
    def edit_image(self, input_image_path, prompt_package, variation_index, iteration):
        candidate = super().edit_image(input_image_path, prompt_package, variation_index, iteration)
        return candidate.model_copy(
            update={
                "engine_metadata": {
                    **candidate.engine_metadata,
                    "forced_scores": {
                        "realism_score": 7.2,
                        "placement_score": 7.5,
                        "constraint_compliance_score": 9.2,
                        "client_readiness_score": 7.1,
                    },
                    "forced_reason_tags": ["LOW_REALISM", "NOT_CLIENT_READY"],
                }
            }
        )


def _build_orchestrator(tmp_path, adapter_cls=MockImageAdapter) -> MockupOrchestrator:
    data_root = tmp_path / "data"
    logger = ExperimentLogger(data_root / "experiments" / "events.jsonl")
    store = ArtifactStore(data_root, logger, NoOpDriveClient())
    adapter = adapter_cls(tmp_path / "renders")
    return MockupOrchestrator(image_adapter=adapter, artifact_store=store, judge=QAJudge())


def test_pipeline_runs_end_to_end(tmp_path):
    image_path = tmp_path / "store.jpg"
    image_path.write_bytes(b"image")
    orchestrator = _build_orchestrator(tmp_path)

    result = orchestrator.run(
        {
            "request_id": "req-pipeline",
            "image_path": str(image_path),
            "placement_note": "Place a screen on the checkout wall.",
            "chain_name": "Chain",
            "store_name": "Store",
            "image_folder_name": "image 1",
            "requested_variations": 2,
            "max_refinement_rounds": 2,
            "screen_size": '32"',
            "mount_type": "flush wall mount",
            "orientation": "landscape",
        }
    )

    assert result.request_id == "req-pipeline"
    assert result.top_candidate_id is not None
    assert len(result.ranked_candidates) >= 1
    assert orchestrator.get_status("req-pipeline").status == "completed"


def test_refinement_stops_after_three_rounds(tmp_path):
    image_path = tmp_path / "store.jpg"
    image_path.write_bytes(b"image")
    orchestrator = _build_orchestrator(tmp_path, adapter_cls=AlwaysFailAdapter)

    result = orchestrator.run(
        {
            "request_id": "req-refinement-stop",
            "image_path": str(image_path),
            "placement_note": "Place a screen on the checkout wall.",
            "requested_variations": 1,
            "max_refinement_rounds": 3,
            "screen_size": '32"',
            "mount_type": "flush wall mount",
            "orientation": "landscape",
        }
    )

    assert len(result.approved_candidates) == 0
    assert len(result.rejected_candidates) == 4
    assert max(candidate.iteration for candidate in result.rejected_candidates) == 3


def test_ranking_prefers_constraint_compliance_then_placement():
    service = RankingService()
    prompt = PromptPackage(
        system_goal="goal",
        edit_prompt="edit",
        negative_prompt="negative",
        placement_reasoning="reason",
    )
    better_compliance = CandidateRunRecord(
        candidate=RenderCandidate(
            candidate_id="cand-a",
            variation_index=1,
            iteration=0,
            image_path="a.jpg",
            prompt_package=prompt,
            engine_name="mock",
        ),
        judge_result=JudgeResult(
            passed=True,
            realism_score=8.5,
            placement_score=8.3,
            constraint_compliance_score=9.9,
            client_readiness_score=8.2,
            issues=[],
            reason_tags=[],
            summary="ok",
        ),
        approved=True,
    )
    better_placement = CandidateRunRecord(
        candidate=RenderCandidate(
            candidate_id="cand-b",
            variation_index=1,
            iteration=0,
            image_path="b.jpg",
            prompt_package=prompt,
            engine_name="mock",
        ),
        judge_result=JudgeResult(
            passed=True,
            realism_score=9.0,
            placement_score=9.0,
            constraint_compliance_score=9.7,
            client_readiness_score=8.8,
            issues=[],
            reason_tags=[],
            summary="ok",
        ),
        approved=True,
    )

    ranked, _ = service.rank([better_placement, better_compliance])

    assert ranked[0].candidate_id == "cand-a"


def test_api_endpoints_sanity(tmp_path, monkeypatch):
    image_path = tmp_path / "store.jpg"
    image_path.write_bytes(b"image")
    data_root = tmp_path / "api-data"
    monkeypatch.setenv("MOCKUP_DATA_ROOT", str(data_root))

    dependencies.get_settings.cache_clear()
    dependencies.get_experiment_logger.cache_clear()
    dependencies.get_drive_client.cache_clear()
    dependencies.get_artifact_store.cache_clear()
    dependencies.get_orchestrator.cache_clear()

    client = TestClient(create_app())

    assert client.get("/health").json() == {"status": "ok"}
    assert "valid_combinations" in client.get("/screen-specs").json()

    response = client.post(
        "/mockups/run",
        json={
            "request_id": "req-api",
            "image_path": str(image_path),
            "placement_note": "Place a screen on the checkout wall.",
            "requested_variations": 1,
            "max_refinement_rounds": 1,
            "screen_size": '32"',
            "mount_type": "flush wall mount",
            "orientation": "landscape",
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["request_id"] == "req-api"

    status_response = client.get("/mockups/req-api")
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "completed"
