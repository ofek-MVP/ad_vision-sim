"""Supported screen presets and hardware compatibility rules."""

from __future__ import annotations

from typing import Final
from uuid import uuid4

from models.enums import MountType, Orientation, ScreenSize
from models.schemas import ScreenSpec


DEFAULT_BRIGHTNESS_NITS: Final[dict[ScreenSize, int]] = {
    ScreenSize.SCREEN_32: 700,
    ScreenSize.SCREEN_37_STRETCH: 700,
    ScreenSize.SCREEN_43: 700,
}

VALID_MOUNT_TYPES: Final[dict[ScreenSize, tuple[MountType, ...]]] = {
    ScreenSize.SCREEN_37_STRETCH: (
        MountType.FLUSH_WALL,
        MountType.FRIDGE_SIDE,
    ),
    ScreenSize.SCREEN_32: (
        MountType.FLUSH_WALL,
        MountType.WALL_ARM,
        MountType.CEILING,
        MountType.GONDOLA_HEAD,
    ),
    ScreenSize.SCREEN_43: (
        MountType.FLUSH_WALL,
        MountType.WALL_ARM,
        MountType.CEILING,
    ),
}


def allowed_mounts_for_screen(screen_size: ScreenSize) -> tuple[MountType, ...]:
    """Return all valid mount types for a given screen size."""

    return VALID_MOUNT_TYPES[screen_size]


def build_screen_spec(
    screen_size: ScreenSize,
    orientation: Orientation,
    mount_type: MountType,
) -> ScreenSpec:
    """Create a normalized screen specification for a request."""

    return ScreenSpec(
        spec_id=f"spec-{uuid4().hex[:10]}",
        screen_size=screen_size,
        orientation=orientation,
        mount_type=mount_type,
        brightness_nits=DEFAULT_BRIGHTNESS_NITS.get(screen_size),
        hardware_notes=[
            f"selected size: {screen_size.value}",
            f"selected orientation: {orientation.value}",
            f"selected mount: {mount_type.value}",
            "screen content must include the AdVision logo placeholder",
        ],
    )


def screen_spec_catalog() -> dict[str, object]:
    """Return API-friendly hardware preset metadata."""

    return {
        "screen_sizes": [member.value for member in ScreenSize],
        "orientations": [member.value for member in Orientation],
        "mount_types": [member.value for member in MountType],
        "valid_combinations": {
            screen_size.value: [mount.value for mount in mounts]
            for screen_size, mounts in VALID_MOUNT_TYPES.items()
        },
    }
