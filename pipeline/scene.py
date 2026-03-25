"""Heuristic scene-understanding layer."""

from __future__ import annotations

from models.enums import MountType
from models.schemas import MockupRequest, SceneSummary, ScreenSpec


SURFACES_BY_MOUNT = {
    MountType.FLUSH_WALL: ["feature wall", "endcap wall", "back wall"],
    MountType.WALL_ARM: ["aisle side wall", "pillar wall", "promo wall"],
    MountType.CEILING: ["ceiling beam span", "checkout lane overhead", "aisle crossing"],
    MountType.GONDOLA_HEAD: ["gondola endcap", "aisle head", "promo endcap"],
    MountType.FRIDGE_SIDE: ["fridge side panel", "cooler edge", "refrigerated aisle edge"],
}


class SceneAnalyzer:
    """Build a typed scene summary from the request and selected hardware."""

    def summarize(self, request: MockupRequest, screen_spec: ScreenSpec) -> SceneSummary:
        note = request.placement_note.lower()
        visible_surfaces = list(SURFACES_BY_MOUNT[screen_spec.mount_type])
        candidate_zones = self._candidate_zones(note, screen_spec.mount_type)
        obstacles = self._obstacles(note)
        forbidden_regions = self._forbidden_regions(screen_spec.mount_type)
        scene_notes = self._scene_notes(note)
        camera_angle = self._camera_angle(note)

        return SceneSummary(
            camera_angle=camera_angle,
            visible_surfaces=visible_surfaces,
            candidate_zones=candidate_zones,
            obstacles=obstacles,
            forbidden_regions=forbidden_regions,
            scene_notes=scene_notes,
        )

    def _candidate_zones(self, note: str, mount_type: MountType) -> list[str]:
        zones: list[str] = []
        keyword_map = {
            "checkout": "checkout lane",
            "fridge": "fridge side panel",
            "cooler": "cooler edge",
            "endcap": "gondola endcap",
            "aisle": "main aisle sightline",
            "wall": "feature wall",
            "promo": "promotional focal zone",
        }
        for keyword, zone in keyword_map.items():
            if keyword in note and zone not in zones:
                zones.append(zone)

        mount_defaults = {
            MountType.FLUSH_WALL: "feature wall",
            MountType.WALL_ARM: "aisle side wall",
            MountType.CEILING: "checkout lane overhead",
            MountType.GONDOLA_HEAD: "gondola endcap",
            MountType.FRIDGE_SIDE: "fridge side panel",
        }
        default_zone = mount_defaults[mount_type]
        if default_zone not in zones:
            zones.insert(0, default_zone)
        return zones

    def _obstacles(self, note: str) -> list[str]:
        obstacles: list[str] = []
        if "crowd" in note or "busy" in note:
            obstacles.append("high shopper traffic")
        if "low clearance" in note or "tight" in note:
            obstacles.append("low-clearance area")
        if "door" in note:
            obstacles.append("door swing zone")
        if "product" in note:
            obstacles.append("dense merchandising area")
        return obstacles

    def _forbidden_regions(self, mount_type: MountType) -> list[str]:
        base_regions = [
            "floor plane",
            "ceiling tiles",
            "glass reflections",
            "existing fixtures and shelves",
        ]
        if mount_type != MountType.CEILING:
            base_regions.append("overhead suspension zone")
        if mount_type != MountType.FRIDGE_SIDE:
            base_regions.append("refrigeration door path")
        return base_regions

    def _scene_notes(self, note: str) -> list[str]:
        scene_notes = [
            "preserve all existing geometry and object placement",
            "avoid aggressive edits to ambient lighting",
            "identify zones that are visible to shoppers without blocking traffic",
        ]
        if "front" in note:
            scene_notes.append("camera likely faces the placement zone head-on")
        if "angle" in note:
            scene_notes.append("camera may include perspective distortion")
        if "window" in note:
            scene_notes.append("avoid reflective surfaces near storefront glass")
        return scene_notes

    def _camera_angle(self, note: str) -> str:
        if "top" in note or "high" in note:
            return "high angle"
        if "side" in note:
            return "side angle"
        if "front" in note:
            return "front-facing"
        return "eye-level perspective"
