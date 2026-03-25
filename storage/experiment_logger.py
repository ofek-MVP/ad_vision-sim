"""Structured JSONL experiment logging."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class ExperimentLogger:
    """Append experiment events as JSONL records."""

    def __init__(self, output_path: str | Path):
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, event: str, payload: dict[str, Any]) -> None:
        record = {"event": event, **payload}
        with self.output_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, default=str))
            handle.write("\n")
