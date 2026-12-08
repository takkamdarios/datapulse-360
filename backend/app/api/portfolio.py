from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.app.core.security import (
    ROLE_APPLICATION_OWNER,
    ROLE_CISO,
    ROLE_DATA_ANALYST,
    ROLE_DATA_ENGINEER,
    ROLE_EXECUTIVE,
    TokenUser,
    require_roles,
)
from backend.app.services.portfolio import (
    get_application,
    list_applications,
    list_optimization_candidates,
    load_manifest,
)

router = APIRouter(tags=["portfolio"])


@router.get("/portfolio/applications")
def portfolio_applications(
    _: Annotated[
        TokenUser,
        Depends(
            require_roles(
                ROLE_EXECUTIVE,
                ROLE_DATA_ANALYST,
                ROLE_DATA_ENGINEER,
                ROLE_APPLICATION_OWNER,
                ROLE_CISO,
            )
        ),
    ],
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
def portfolio_application_detail(
    application_id: str,
    user: Annotated[
        TokenUser,
        Depends(
            require_roles(
                ROLE_EXECUTIVE,
                ROLE_DATA_ANALYST,
                ROLE_DATA_ENGINEER,
                ROLE_APPLICATION_OWNER,
                ROLE_CISO,
            )
        ),
    ],
) -> dict:
    item = get_application(application_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Application not found")
    # Application owners scoped to their department when set
    if ROLE_APPLICATION_OWNER in user.roles and user.department_id:
        app_dept = item.get("application", {}).get("department_id")
        if app_dept and app_dept != user.department_id and "platform_admin" not in user.roles:
            raise HTTPException(status_code=403, detail="Application outside owner department scope")
    return item


@router.get("/portfolio/license-optimization-candidates")
def license_optimization_candidates(
    _: Annotated[
        TokenUser,
        Depends(require_roles(ROLE_EXECUTIVE, ROLE_DATA_ANALYST, ROLE_DATA_ENGINEER, ROLE_APPLICATION_OWNER)),
    ],
    limit: int = Query(default=25, ge=1, le=100),
) -> dict:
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
