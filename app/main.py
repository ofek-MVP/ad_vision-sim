"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app.api import router
from app.config import configure_logging
from app.dependencies import get_settings


def create_app() -> FastAPI:
    """Create the FastAPI application."""

    settings = get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title="Store Mockup Bot", version="0.1.0")
    app.include_router(router)
    return app


app = create_app()
