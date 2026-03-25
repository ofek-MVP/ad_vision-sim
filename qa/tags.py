"""QA tag helpers."""

from __future__ import annotations

from models.enums import ReasonTag


CRITICAL_FAIL_TAGS = {
    ReasonTag.GEOMETRY_CHANGED,
    ReasonTag.LIGHTING_CHANGED,
    ReasonTag.HALO_OR_PADDING,
    ReasonTag.REFLECTION_ADDED,
    ReasonTag.UNREALISTIC_MOUNT,
}

ALL_REASON_TAGS = tuple(ReasonTag)
