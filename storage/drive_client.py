"""Google Drive integration interface and no-op baseline implementation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from models.schemas import MockupRequest


class BaseDriveClient(ABC):
    """Abstract Google Drive client interface."""

    @abstractmethod
    def upload_file(self, request: MockupRequest, local_path: Path, approved: bool) -> str:
        """Upload a local file and return the remote destination path."""


class NoOpDriveClient(BaseDriveClient):
    """Baseline Drive client that only returns the intended remote hierarchy."""

    def __init__(
        self,
        root_folder: str = "project",
        failed_folder: str = "פרוייקטים שנכשלו",
        completed_folder: str = "פרוייקטים שבוצעו",
    ):
        self.root_folder = root_folder
        self.failed_folder = failed_folder
        self.completed_folder = completed_folder

    def upload_file(self, request: MockupRequest, local_path: Path, approved: bool) -> str:
        status_folder = self.completed_folder if approved else self.failed_folder
        chain_name = request.chain_name or "unknown_chain"
        store_name = request.store_name or "unknown_store"
        image_folder = request.image_folder_name or request.request_id
        return "/".join(
            [
                self.root_folder,
                status_folder,
                chain_name,
                store_name,
                image_folder,
                local_path.name,
            ]
        )
