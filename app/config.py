"""Application settings and structured logging setup."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path


def _resolve_path(value: str, project_root: Path) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = project_root / path
    return path.resolve()


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the API and local pipeline."""

    app_env: str
    log_level: str
    project_root: Path
    data_root: Path
    local_cache_dir: Path
    experiments_dir: Path
    approved_dir: Path
    rejected_dir: Path
    experiment_log_path: Path
    default_requested_variations: int
    default_max_refinement_rounds: int
    default_image_adapter: str
    google_drive_root: str
    google_drive_failed_folder: str
    google_drive_completed_folder: str

    @classmethod
    def from_env(cls) -> "Settings":
        project_root = Path(__file__).resolve().parents[1]
        data_root = _resolve_path(os.getenv("MOCKUP_DATA_ROOT", "data"), project_root)
        return cls(
            app_env=os.getenv("APP_ENV", "development"),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
            project_root=project_root,
            data_root=data_root,
            local_cache_dir=data_root / "local_cache",
            experiments_dir=data_root / "experiments",
            approved_dir=data_root / "approved",
            rejected_dir=data_root / "rejected",
            experiment_log_path=_resolve_path(
                os.getenv("EXPERIMENT_LOG_PATH", str(data_root / "experiments" / "experiments.jsonl")),
                project_root,
            ),
            default_requested_variations=int(os.getenv("DEFAULT_REQUESTED_VARIATIONS", "3")),
            default_max_refinement_rounds=int(os.getenv("DEFAULT_MAX_REFINEMENT_ROUNDS", "3")),
            default_image_adapter=os.getenv("DEFAULT_IMAGE_ADAPTER", "mock"),
            google_drive_root=os.getenv("GOOGLE_DRIVE_ROOT", "project"),
            google_drive_failed_folder=os.getenv("GOOGLE_DRIVE_FAILED_FOLDER", "פרוייקטים שנכשלו"),
            google_drive_completed_folder=os.getenv("GOOGLE_DRIVE_COMPLETED_FOLDER", "פרוייקטים שבוצעו"),
        )

    def ensure_directories(self) -> None:
        """Create runtime directories if needed."""

        for directory in (
            self.data_root,
            self.local_cache_dir,
            self.experiments_dir,
            self.approved_dir,
            self.rejected_dir,
            self.experiment_log_path.parent,
        ):
            directory.mkdir(parents=True, exist_ok=True)


class JsonFormatter(logging.Formatter):
    """Minimal JSON formatter for structured logs."""

    RESERVED = {
        "name",
        "msg",
        "args",
        "levelname",
        "levelno",
        "pathname",
        "filename",
        "module",
        "exc_info",
        "exc_text",
        "stack_info",
        "lineno",
        "funcName",
        "created",
        "msecs",
        "relativeCreated",
        "thread",
        "threadName",
        "processName",
        "process",
        "message",
    }

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        extras = {
            key: value
            for key, value in record.__dict__.items()
            if key not in self.RESERVED and not key.startswith("_")
        }
        if extras:
            payload["extra"] = extras
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: str) -> None:
    """Configure root logging exactly once."""

    root_logger = logging.getLogger()
    if getattr(root_logger, "_store_mockup_configured", False):
        root_logger.setLevel(level)
        return

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(level)
    root_logger._store_mockup_configured = True  # type: ignore[attr-defined]
