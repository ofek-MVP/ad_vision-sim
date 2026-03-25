"""Optimization placeholder kept separate until labeled data is available."""

from __future__ import annotations

from dspy_programs.programs import ProgramBundle


class NoOpOptimizer:
    """Placeholder optimizer for Phase 1."""

    def optimize(self, programs: ProgramBundle) -> ProgramBundle:
        return programs
