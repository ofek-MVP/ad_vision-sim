"""Enumerations used throughout the Store Mockup Bot."""

from __future__ import annotations

from enum import StrEnum


class ScreenSize(StrEnum):
    """Supported screen-size presets."""

    SCREEN_32 = '32"'
    SCREEN_37_STRETCH = '37" stretch'
    SCREEN_43 = '43"'


class Orientation(StrEnum):
    """Supported screen orientations."""

    LANDSCAPE = "landscape"
    STRETCH = "stretch"


class MountType(StrEnum):
    """Supported mounting configurations."""

    FLUSH_WALL = "flush wall mount"
    WALL_ARM = "wall arm mount"
    CEILING = "ceiling mount"
    GONDOLA_HEAD = "gondola head mount"
    FRIDGE_SIDE = "fridge side mount"


class ReasonTag(StrEnum):
    """Standardized QA failure tags."""

    BAD_PLACEMENT = "BAD_PLACEMENT"
    WRONG_SCALE = "WRONG_SCALE"
    UNREALISTIC_MOUNT = "UNREALISTIC_MOUNT"
    GEOMETRY_CHANGED = "GEOMETRY_CHANGED"
    LIGHTING_CHANGED = "LIGHTING_CHANGED"
    HALO_OR_PADDING = "HALO_OR_PADDING"
    REFLECTION_ADDED = "REFLECTION_ADDED"
    WEAK_VISIBILITY = "WEAK_VISIBILITY"
    LOW_REALISM = "LOW_REALISM"
    NOT_CLIENT_READY = "NOT_CLIENT_READY"
