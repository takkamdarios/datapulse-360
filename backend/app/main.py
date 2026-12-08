from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.portfolio import router as portfolio_router
from backend.app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="DataPulse 360 API",
    version="0.1.0",
    description="Enterprise intelligence API for fictional EuroTrans Group.",
)

origins = [o.strip() for o in settings.api_cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(portfolio_router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    samples = Path(settings.sample_output_dir)
    return {
        "status": "ok",
        "organization_id": settings.organization_id,
        "samples_present": str((samples / "applications.csv").exists()).lower(),
        "llm_provider": settings.llm_provider,
    }
