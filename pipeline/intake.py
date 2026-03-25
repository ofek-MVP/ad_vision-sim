"""Intake and normalization helpers for incoming requests."""

from __future__ import annotations

from uuid import uuid4

from pydantic import ValidationError

from models.schemas import MockupRequest


class IntakeService:
    """Normalize raw payloads into typed request objects."""

    def prepare(self, payload: MockupRequest | dict) -> MockupRequest:
        if isinstance(payload, MockupRequest):
            return payload

        payload = dict(payload)
        payload.setdefault("request_id", f"req-{uuid4().hex[:12]}")
        try:
            return MockupRequest.model_validate(payload)
        except ValidationError as exc:
            raise ValueError("invalid request payload") from exc
