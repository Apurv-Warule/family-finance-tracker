"""FastAPI entry point.

Only health and metadata routes exist in this foundation commit.
Financial endpoints must wait until authentication and workspace
authorisation are implemented and tested.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.settings import settings

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API for the open-source Family Finance Tracker.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return process health; this does not check database readiness."""
    return {"status": "ok", "service": "family-finance-tracker-api"}


@app.get(f"{settings.api_prefix}/meta", tags=["meta"])
def api_metadata() -> dict[str, str]:
    """Return public API metadata without exposing configuration secrets."""
    return {"name": settings.app_name, "version": "0.1.0"}
