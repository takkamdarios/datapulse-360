"""DataPulse 360 custom MCP-style analytical tool server (FastAPI).

Tools are authenticated, read-only, row-limited, and return structured payloads
with source/freshness/metric definitions. No unrestricted SQL.
"""

from __future__ import annotations

import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel

APP = FastAPI(title="DataPulse 360 MCP Tools", version="0.1.0")
GOLD_DIR = Path(os.getenv("GOLD_DIR", "data/gold"))
TOKEN = os.getenv("MCP_API_TOKEN", "local-dev-token-change-me")
ROW_LIMIT_DEFAULT = int(os.getenv("MCP_QUERY_ROW_LIMIT", "500"))


class ToolResponse(BaseModel):
    tool: str
    organization_id: str = "eurotrans-group"
    retrieved_at_utc: str
    source_tables: list[str]
    freshness: str | None
    metric_definitions: dict[str, str]
    row_count: int
    data: list[dict[str, Any]]
    limitations: list[str]


def require_token(authorization: str | None = Header(default=None), x_api_token: str | None = Header(default=None)) -> None:
    provided = None
    if authorization and authorization.lower().startswith("bearer "):
        provided = authorization.split(" ", 1)[1].strip()
    elif x_api_token:
        provided = x_api_token.strip()
    if provided != TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")


def _read_gold(name: str, limit: int) -> tuple[pd.DataFrame, str | None]:
    path = GOLD_DIR / name / f"{name}.parquet"
    csv_path = GOLD_DIR / name / f"{name}.csv"
    freshness = None
    manifest = GOLD_DIR / "manifest.json"
    if manifest.exists():
        import json

        freshness = json.loads(manifest.read_text(encoding="utf-8")).get("built_at_utc")
    if path.exists():
        df = pd.read_parquet(path)
    elif csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        return pd.DataFrame(), freshness
    return df.head(limit), freshness


def _resp(tool: str, tables: list[str], df: pd.DataFrame, defs: dict[str, str], freshness: str | None, limits: list[str]) -> ToolResponse:
    return ToolResponse(
        tool=tool,
        retrieved_at_utc=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        source_tables=tables,
        freshness=freshness,
        metric_definitions=defs,
        row_count=int(len(df)),
        data=df.to_dict(orient="records"),
        limitations=limits
        or (
            ["No matching Gold table; run medallion pipeline first."]
            if df.empty
            else []
        ),
    )


@APP.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "gold_dir": str(GOLD_DIR)}


@APP.get("/tools/get_executive_kpis", response_model=ToolResponse)
def get_executive_kpis(_: None = Depends(require_token), limit: int = Query(default=10, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("management_kpis", limit)
    return _resp(
        "get_executive_kpis",
        ["gold.management_kpis"],
        df,
        {
            "total_annual_application_cost_eur": "Sum of application annual_cost_eur (EUR)",
            "inactive_license_candidates": "Assignments inactive >60 days in synthetic rules",
        },
        freshness,
        ["Synthetic EuroTrans data unless Gold rebuilt from approved sources."],
    )


@APP.get("/tools/get_application_costs", response_model=ToolResponse)
def get_application_costs(_: None = Depends(require_token), limit: int = Query(default=100, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("application_cost_summary", limit)
    return _resp("get_application_costs", ["gold.application_cost_summary"], df, {"annual_cost_eur": "EUR per application"}, freshness, [])


@APP.get("/tools/get_license_utilization", response_model=ToolResponse)
def get_license_utilization(_: None = Depends(require_token), limit: int = Query(default=100, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("license_utilization", limit)
    return _resp(
        "get_license_utilization",
        ["gold.license_utilization"],
        df,
        {"license_utilization_rate": "assigned/purchased; null if purchased=0"},
        freshness,
        [],
    )


@APP.get("/tools/get_license_optimization_candidates", response_model=ToolResponse)
def get_license_optimization_candidates(_: None = Depends(require_token), limit: int = Query(default=50, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("license_optimization_candidates", limit)
    return _resp(
        "get_license_optimization_candidates",
        ["gold.license_optimization_candidates"],
        df,
        {"potential_annual_savings_eur": "Conditional; not guaranteed"},
        freshness,
        ["Savings require recoverable seats and contract terms."],
    )


@APP.get("/tools/get_incident_trends", response_model=ToolResponse)
def get_incident_trends(_: None = Depends(require_token), limit: int = Query(default=100, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("incident_performance", limit)
    return _resp("get_incident_trends", ["gold.incident_performance"], df, {"mttr_hours": "Mean resolve time for resolved incidents"}, freshness, [])


@APP.get("/tools/get_supplier_renewals", response_model=ToolResponse)
def get_supplier_renewals(_: None = Depends(require_token), limit: int = Query(default=100, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("upcoming_contract_renewals", limit)
    return _resp("get_supplier_renewals", ["gold.upcoming_contract_renewals"], df, {"renewal_date": "Contract renewal date"}, freshness, [])


@APP.get("/tools/get_security_metrics", response_model=ToolResponse)
def get_security_metrics(_: None = Depends(require_token), limit: int = Query(default=100, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("cybersecurity_risk_summary", limit)
    return _resp("get_security_metrics", ["gold.cybersecurity_risk_summary"], df, {"risk_count": "Count by app/severity"}, freshness, [])


@APP.get("/tools/get_maintenance_predictions", response_model=ToolResponse)
def get_maintenance_predictions(_: None = Depends(require_token), limit: int = Query(default=100, le=ROW_LIMIT_DEFAULT)) -> ToolResponse:
    df, freshness = _read_gold("equipment_failure_predictions", limit)
    return _resp(
        "get_maintenance_predictions",
        ["gold.equipment_failure_predictions"],
        df,
        {"failure_probability": "Model score on AI4I benchmark"},
        freshness,
        ["AI4I synthetic benchmark — not safety-critical EuroTrans assets."],
    )


def main() -> None:
    import uvicorn

    uvicorn.run(APP, host=os.getenv("MCP_HOST", "127.0.0.1"), port=int(os.getenv("MCP_PORT", "8100")))


if __name__ == "__main__":
    main()
