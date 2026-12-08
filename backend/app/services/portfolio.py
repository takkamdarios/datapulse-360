from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from backend.app.core.config import get_settings


def _samples_dir() -> Path:
    root = Path(__file__).resolve().parents[3]
    configured = Path(get_settings().sample_output_dir)
    path = configured if configured.is_absolute() else root / configured
    return path


@lru_cache
def _read_csv(name: str) -> pd.DataFrame:
    path = _samples_dir() / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def load_manifest() -> dict[str, Any]:
    path = _samples_dir() / "manifest.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def list_applications(
    q: str | None = None,
    department_id: str | None = None,
    criticality: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    df = _read_csv("applications.csv")
    if df.empty:
        return []
    if q:
        ql = q.lower()
        mask = df["application_id"].str.lower().str.contains(ql) | df["application_name"].str.lower().str.contains(ql)
        df = df.loc[mask]
    if department_id:
        df = df.loc[df["department_id"] == department_id]
    if criticality:
        df = df.loc[df["criticality"] == criticality]
    return df.head(limit).to_dict(orient="records")


def get_application(application_id: str) -> dict[str, Any] | None:
    apps = _read_csv("applications.csv")
    if apps.empty:
        return None
    row = apps.loc[apps["application_id"] == application_id]
    if row.empty:
        return None
    app = row.iloc[0].to_dict()
    incidents = _read_csv("incidents.csv")
    contracts = _read_csv("contracts.csv")
    risks = _read_csv("security_risks.csv")
    assignments = _read_csv("license_assignments.csv")
    capacity = _read_csv("license_capacity.csv")

    app_incidents = incidents.loc[incidents["application_id"] == application_id] if not incidents.empty else incidents
    app_contracts = contracts.loc[contracts["application_id"] == application_id] if not contracts.empty else contracts
    app_risks = risks.loc[risks["application_id"] == application_id] if not risks.empty else risks
    app_assign = (
        assignments.loc[assignments["application_id"] == application_id] if not assignments.empty else assignments
    )
    app_cap = capacity.loc[capacity["application_id"] == application_id] if not capacity.empty else capacity

    inactive = int((app_assign["status"] == "inactive_candidate").sum()) if not app_assign.empty else 0
    purchased = int(app_cap["purchased_seats"].sum()) if not app_cap.empty else 0
    assigned = int(len(app_assign))
    unit_cost = float(app_cap["unit_cost_eur"].iloc[0]) if not app_cap.empty else 0.0

    return {
        "application": app,
        "license_summary": {
            "purchased_seats": purchased,
            "assigned_seats": assigned,
            "inactive_candidates": inactive,
            "potential_annual_savings_eur": round(inactive * unit_cost, 2),
            "savings_disclaimer": "Conditional on recoverable capacity and contracts.",
        },
        "incident_counts": {
            "total": int(len(app_incidents)),
            "open": int((app_incidents["status"] == "open").sum()) if not app_incidents.empty else 0,
        },
        "contracts": app_contracts.to_dict(orient="records") if not app_contracts.empty else [],
        "security_risks": app_risks.to_dict(orient="records") if not app_risks.empty else [],
        "provenance": "synthetic-eurotrans-fictional",
    }


def list_optimization_candidates(limit: int = 25) -> list[dict[str, Any]]:
    assignments = _read_csv("license_assignments.csv")
    capacity = _read_csv("license_capacity.csv")
    apps = _read_csv("applications.csv")
    if assignments.empty or capacity.empty:
        return []
    inactive = assignments.loc[assignments["status"] == "inactive_candidate"].copy()
    if inactive.empty:
        return []
    counts = inactive.groupby("application_id").size().rename("inactive_candidates").reset_index()
    merged = counts.merge(capacity[["application_id", "purchased_seats", "unit_cost_eur"]], on="application_id")
    merged = merged.merge(apps[["application_id", "application_name", "department_name"]], on="application_id")
    merged["potential_annual_savings_eur"] = (
        merged["inactive_candidates"] * merged["unit_cost_eur"]
    ).round(2)
    merged = merged.sort_values("potential_annual_savings_eur", ascending=False).head(limit)
    return merged.to_dict(orient="records")
