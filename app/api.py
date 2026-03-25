"""FastAPI routes for the Store Mockup Bot."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_orchestrator
from models.presets import screen_spec_catalog
from models.schemas import BatchResult, MockupRequest, RequestStatusRecord
from pipeline.orchestrator import MockupOrchestrator
from pipeline.validation import RequestValidationError

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    """Simple health endpoint."""

    return {"status": "ok"}


@router.get("/screen-specs")
def get_screen_specs() -> dict[str, object]:
    """Return supported hardware combinations."""

    return screen_spec_catalog()


@router.post("/mockups/run", response_model=BatchResult)
def run_mockups(
    request: MockupRequest,
    orchestrator: MockupOrchestrator = Depends(get_orchestrator),
) -> BatchResult:
    """Run the baseline pipeline synchronously."""

    try:
        return orchestrator.run(request)
    except RequestValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=[issue.model_dump(mode="json") for issue in exc.result.issues],
        ) from exc


@router.get("/mockups/{request_id}", response_model=RequestStatusRecord)
def get_mockup_status(
    request_id: str,
    orchestrator: MockupOrchestrator = Depends(get_orchestrator),
) -> RequestStatusRecord:
    """Return stored status and result metadata for a request."""

    status = orchestrator.get_status(request_id)
    if status is None:
        raise HTTPException(status_code=404, detail="request not found")
    return status
