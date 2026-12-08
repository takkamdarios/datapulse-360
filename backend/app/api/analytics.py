from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query

from backend.app.core.config import get_settings
from backend.app.core.security import (
    ROLE_CISO,
    ROLE_DATA_ANALYST,
    ROLE_DATA_ENGINEER,
    ROLE_EXECUTIVE,
    TokenUser,
    require_roles,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _gold_table(name: str, limit: int) -> list[dict[str, Any]]:
    root = Path(get_settings().gold_dir)
    path = root / name / f"{name}.parquet"
    csv_path = root / name / f"{name}.csv"
    if path.exists():
        df = pd.read_parquet(path)
    elif csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        raise HTTPException(status_code=404, detail=f"Gold table not found: {name}")
    return df.head(limit).to_dict(orient="records")


@router.get("/management-kpis")
def management_kpis(
    _: Annotated[TokenUser, Depends(require_roles(ROLE_EXECUTIVE, ROLE_DATA_ANALYST, ROLE_DATA_ENGINEER))],
) -> dict:
    rows = _gold_table("management_kpis", 5)
    return {"organization_id": "eurotrans-group", "items": rows}


@router.get("/incidents")
def incidents(
    _: Annotated[TokenUser, Depends(require_roles(ROLE_EXECUTIVE, ROLE_DATA_ANALYST, ROLE_DATA_ENGINEER))],
    limit: int = Query(default=100, le=500),
) -> dict:
    return {"items": _gold_table("incident_performance", limit)}


@router.get("/security")
def security(
    _: Annotated[TokenUser, Depends(require_roles(ROLE_CISO, ROLE_EXECUTIVE, ROLE_DATA_ANALYST))],
    limit: int = Query(default=100, le=500),
) -> dict:
    return {"items": _gold_table("cybersecurity_risk_summary", limit)}


@router.get("/maintenance-predictions")
def maintenance(
    _: Annotated[TokenUser, Depends(require_roles(ROLE_DATA_ANALYST, ROLE_DATA_ENGINEER, ROLE_EXECUTIVE))],
    limit: int = Query(default=100, le=500),
) -> dict:
    return {
        "items": _gold_table("equipment_failure_predictions", limit),
        "disclaimer": "AI4I synthetic benchmark — not safety-critical recommendations.",
    }
