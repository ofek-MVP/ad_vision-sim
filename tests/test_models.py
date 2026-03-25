from __future__ import annotations

import pytest
from pydantic import ValidationError

from models.enums import MountType, Orientation, ScreenSize
from models.schemas import MockupRequest


def test_mockup_request_parses_supported_enum_values(tmp_path):
    image_path = tmp_path / "store.jpg"
    image_path.write_bytes(b"image")

    request = MockupRequest(
        request_id="req-1",
        image_path=str(image_path),
        placement_note="Place the screen on the main wall near checkout.",
        chain_name="Chain",
        store_name="Store",
        image_folder_name="image 1",
        requested_variations=2,
        max_refinement_rounds=3,
        screen_size='32"',
        mount_type="flush wall mount",
        orientation="landscape",
    )

    assert request.screen_size is ScreenSize.SCREEN_32
    assert request.mount_type is MountType.FLUSH_WALL
    assert request.orientation is Orientation.LANDSCAPE


def test_mockup_request_rejects_more_than_three_variations(tmp_path):
    image_path = tmp_path / "store.jpg"
    image_path.write_bytes(b"image")

    with pytest.raises(ValidationError):
        MockupRequest(
            request_id="req-2",
            image_path=str(image_path),
            placement_note="Checkout placement",
            requested_variations=4,
            max_refinement_rounds=3,
            screen_size='32"',
            mount_type="flush wall mount",
            orientation="landscape",
        )
