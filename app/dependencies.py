"""Dependency assembly for the FastAPI application."""

from __future__ import annotations

from functools import lru_cache

from app.config import Settings
from image_engine.mock_adapter import MockImageAdapter
from pipeline.orchestrator import MockupOrchestrator
from storage.artifact_store import ArtifactStore
from storage.drive_client import NoOpDriveClient
from storage.experiment_logger import ExperimentLogger


@lru_cache
def get_settings() -> Settings:
    settings = Settings.from_env()
    settings.ensure_directories()
    return settings


@lru_cache
def get_experiment_logger() -> ExperimentLogger:
    settings = get_settings()
    return ExperimentLogger(settings.experiment_log_path)


@lru_cache
def get_drive_client() -> NoOpDriveClient:
    settings = get_settings()
    return NoOpDriveClient(
        root_folder=settings.google_drive_root,
        failed_folder=settings.google_drive_failed_folder,
        completed_folder=settings.google_drive_completed_folder,
    )


@lru_cache
def get_artifact_store() -> ArtifactStore:
    settings = get_settings()
    return ArtifactStore(
        base_dir=settings.data_root,
        experiment_logger=get_experiment_logger(),
        drive_client=get_drive_client(),
    )


@lru_cache
def get_orchestrator() -> MockupOrchestrator:
    settings = get_settings()
    if settings.default_image_adapter != "mock":
        raise ValueError(f"Unsupported adapter in baseline setup: {settings.default_image_adapter}")

    image_adapter = MockImageAdapter(settings.local_cache_dir / "renders")
    return MockupOrchestrator(
        image_adapter=image_adapter,
        artifact_store=get_artifact_store(),
    )
