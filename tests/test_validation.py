from __future__ import annotations

from models.schemas import MockupRequest
from pipeline.validation import RequestValidator


def test_validator_rejects_invalid_screen_mount_combination(tmp_path):
    image_path = tmp_path / "store.jpg"
    image_path.write_bytes(b"image")
    request = MockupRequest(
        request_id="req-invalid-mount",
        image_path=str(image_path),
        placement_note="Place a stretch screen above the aisle.",
        requested_variations=1,
        max_refinement_rounds=1,
        screen_size='37" stretch',
        mount_type="ceiling mount",
        orientation="stretch",
    )

    result = RequestValidator().validate(request)

    assert not result.is_valid
    assert result.issues[0].code == "INVALID_SCREEN_MOUNT_COMBINATION"


def test_validator_rejects_missing_input_image(tmp_path):
    request = MockupRequest(
        request_id="req-missing-image",
        image_path=str(tmp_path / "missing.jpg"),
        placement_note="Place it on the wall.",
        requested_variations=1,
        max_refinement_rounds=1,
        screen_size='43"',
        mount_type="flush wall mount",
        orientation="landscape",
    )

    result = RequestValidator().validate(request)

    assert not result.is_valid
    assert any(issue.code == "INPUT_IMAGE_NOT_FOUND" for issue in result.issues)
