from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.app.services.portfolio import (
    get_application,
    list_applications,
    list_optimization_candidates,
    load_manifest,
)

router = APIRouter(tags=["portfolio"])


@router.get("/portfolio/applications")
def portfolio_applications(
    q: str | None = Query(default=None, description="Search name or application_id"),
    department_id: str | None = None,
    criticality: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> dict:
    items = list_applications(q=q, department_id=department_id, criticality=criticality, limit=limit)
    manifest = load_manifest()
    return {
        "organization_id": "eurotrans-group",
        "count": len(items),
        "items": items,
        "data_freshness": manifest.get("generated_at_utc"),
        "provenance": "synthetic-eurotrans-fictional",
    }


@router.get("/portfolio/applications/{application_id}")
def portfolio_application_detail(application_id: str) -> dict:
    item = get_application(application_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return item


@router.get("/portfolio/license-optimization-candidates")
def license_optimization_candidates(limit: int = Query(default=25, ge=1, le=100)) -> dict:
    items = list_optimization_candidates(limit=limit)
    return {
        "organization_id": "eurotrans-group",
        "count": len(items),
        "items": items,
        "disclaimer": (
            "Candidates are rule-based inactive assignments. Potential savings are conditional "
            "on recoverable capacity and contract terms — not guaranteed."
        ),
    }
