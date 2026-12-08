"""Gold KPI tables and analytical star-schema facts/dimensions (local parquet)."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

AS_OF = pd.Timestamp("2026-12-08", tz="UTC")


def _read(silver_dir: Path, name: str) -> pd.DataFrame:
    path = silver_dir / name / f"{name}.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def build_gold(silver_dir: Path, gold_dir: Path) -> dict[str, Any]:
    gold_dir.mkdir(parents=True, exist_ok=True)
    apps = _read(silver_dir, "applications")
    cap = _read(silver_dir, "license_capacity")
    asn = _read(silver_dir, "license_assignments")
    inc = _read(silver_dir, "incidents")
    contracts = _read(silver_dir, "contracts")
    risks = _read(silver_dir, "security_risks")
    monitoring = _read(silver_dir, "monitoring")
    suppliers = _read(silver_dir, "suppliers")

    # Dimensions
    dim_application = apps[
        [
            "application_id",
            "application_name",
            "department_id",
            "department_name",
            "owner_id",
            "criticality",
            "lifecycle_status",
            "supplier_id",
            "hosting_model",
        ]
    ].drop_duplicates("application_id")
    dim_department = apps[["department_id", "department_name"]].drop_duplicates("department_id")
    dim_supplier = suppliers.drop_duplicates("supplier_id") if not suppliers.empty else pd.DataFrame()
    dim_license_type = (
        cap[["subscription_type"]].drop_duplicates().assign(license_type_key=lambda d: d["subscription_type"])
        if not cap.empty
        else pd.DataFrame()
    )
    dim_incident_category = (
        inc[["category"]].drop_duplicates().rename(columns={"category": "incident_category"})
        if not inc.empty
        else pd.DataFrame()
    )
    dim_date = pd.DataFrame(
        {
            "date_key": pd.date_range("2024-01-01", "2027-12-31", freq="D").strftime("%Y%m%d").astype(int),
            "full_date": pd.date_range("2024-01-01", "2027-12-31", freq="D").strftime("%Y-%m-%d"),
            "year": pd.date_range("2024-01-01", "2027-12-31", freq="D").year,
            "month": pd.date_range("2024-01-01", "2027-12-31", freq="D").month,
            "day": pd.date_range("2024-01-01", "2027-12-31", freq="D").day,
            "day_name": pd.date_range("2024-01-01", "2027-12-31", freq="D").day_name(),
        }
    )

    # Facts / KPI tables
    application_cost_summary = apps[["application_id", "application_name", "department_name", "annual_cost_eur", "renewal_date", "criticality"]].copy()

    cap_cols = cap[["application_id", "purchased_seats", "unit_cost_eur"]].drop_duplicates("application_id")
    asn_base = asn.drop(columns=["unit_cost_eur"], errors="ignore")
    lic = asn_base.merge(cap_cols, on="application_id", how="left")
    util = (
        lic.groupby("application_id", as_index=False)
        .agg(
            assigned_licenses=("license_assignment_id", "count"),
            active_licenses=("status", lambda s: int((s == "active").sum())),
            inactive_candidates=("status", lambda s: int((s == "inactive_candidate").sum())),
            unit_cost_eur=("unit_cost_eur", "first"),
            purchased_seats=("purchased_seats", "first"),
        )
        if not lic.empty
        else pd.DataFrame()
    )
    if not util.empty:
        util["license_utilization_rate"] = np.where(
            util["purchased_seats"] > 0, util["assigned_licenses"] / util["purchased_seats"], np.nan
        )
        util["potential_annual_savings_eur"] = (util["inactive_candidates"] * util["unit_cost_eur"]).round(2)
        util["savings_disclaimer"] = "Conditional on recoverable capacity and contracts — not guaranteed."
    license_utilization = util
    license_optimization_candidates = (
        util.loc[util["inactive_candidates"] > 0]
        .sort_values("potential_annual_savings_eur", ascending=False)
        .merge(apps[["application_id", "application_name", "department_name"]], on="application_id", how="left")
        if not util.empty
        else pd.DataFrame()
    )

    if not inc.empty:
        resolved = inc.loc[inc["status"] == "resolved"].copy()
        resolved["mttr_hours"] = (resolved["resolved_at"] - resolved["created_at"]).dt.total_seconds() / 3600.0
        resolved["within_sla"] = resolved["mttr_hours"] <= resolved["sla_target_hours"]
        incident_performance = (
            inc.groupby("application_id", as_index=False)
            .agg(total_incidents=("incident_id", "count"), open_incidents=("status", lambda s: int((s == "open").sum())))
            .merge(
                resolved.groupby("application_id", as_index=False).agg(
                    resolved_incidents=("incident_id", "count"),
                    mttr_hours=("mttr_hours", "mean"),
                    sla_compliance_rate=("within_sla", "mean"),
                ),
                on="application_id",
                how="left",
            )
        )
        sla_performance = incident_performance[["application_id", "sla_compliance_rate", "mttr_hours"]].copy()
        fact_incidents = inc[
            ["incident_id", "application_id", "category", "priority", "created_at", "resolved_at", "status", "sla_target_hours"]
        ].copy()
    else:
        incident_performance = pd.DataFrame()
        sla_performance = pd.DataFrame()
        fact_incidents = pd.DataFrame()

    supplier_contract_summary = (
        contracts.groupby(["supplier_id", "application_id"], as_index=False).agg(
            contract_value_eur=("contract_value_eur", "sum"),
            renewal_date=("renewal_date", "max"),
            criticality=("criticality", "first"),
        )
        if not contracts.empty
        else pd.DataFrame()
    )
    upcoming = (
        contracts.assign(renewal_ts=pd.to_datetime(contracts["renewal_date"], utc=True, errors="coerce"))
        if not contracts.empty
        else pd.DataFrame()
    )
    if not upcoming.empty:
        upcoming = upcoming.loc[
            (upcoming["renewal_ts"] >= AS_OF) & (upcoming["renewal_ts"] <= AS_OF + pd.Timedelta(days=90))
        ]

    cybersecurity_risk_summary = (
        risks.groupby(["application_id", "severity"], as_index=False)
        .agg(risk_count=("risk_id", "count"))
        .merge(apps[["application_id", "application_name"]], on="application_id", how="left")
        if not risks.empty
        else pd.DataFrame()
    )

    application_performance = (
        monitoring.groupby("application_id", as_index=False)
        .agg(
            avg_availability_pct=("availability_pct", "mean"),
            avg_response_time_ms=("response_time_ms", "mean"),
            avg_error_rate_pct=("error_rate_pct", "mean"),
        )
        if not monitoring.empty
        else pd.DataFrame()
    )

    # management KPIs (single-row)
    management_kpis = pd.DataFrame(
        [
            {
                "as_of_utc": AS_OF.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "total_applications": int(len(apps)),
                "total_annual_application_cost_eur": float(apps["annual_cost_eur"].sum()) if not apps.empty else 0.0,
                "purchased_licenses": int(cap["purchased_seats"].sum()) if not cap.empty else 0,
                "assigned_licenses": int(len(asn)),
                "inactive_license_candidates": int((asn["status"] == "inactive_candidate").sum()) if not asn.empty else 0,
                "total_incidents": int(len(inc)),
                "open_incidents": int((inc["status"] == "open").sum()) if not inc.empty else 0,
                "critical_security_risks": int(((risks["severity"] == "critical") & (risks["remediation_status"] != "mitigated")).sum())
                if not risks.empty
                else 0,
                "upcoming_contract_renewals_90d": int(len(upcoming)) if not upcoming.empty else 0,
                "currency": "EUR",
                "provenance": "synthetic-eurotrans-fictional",
            }
        ]
    )

    pred_path = gold_dir / "equipment_failure_predictions" / "equipment_failure_predictions.parquet"
    if pred_path.exists():
        equipment_failure_predictions = pd.read_parquet(pred_path)
    else:
        equipment_failure_predictions = pd.DataFrame(
            columns=[
                "asset_id",
                "failure_probability",
                "model_version",
                "evaluated_at_utc",
                "benchmark_label",
                "review_priority",
            ]
        )

    dim_asset = (
        equipment_failure_predictions[["asset_id"]].drop_duplicates()
        if not equipment_failure_predictions.empty and "asset_id" in equipment_failure_predictions.columns
        else pd.DataFrame(columns=["asset_id"])
    )
    if not dim_asset.empty:
        dim_asset = dim_asset.assign(
            asset_type="ai4i_synthetic_machine",
            benchmark_label="AI4I-2020-synthetic-industrial-benchmark-NOT-safety-critical",
        )

    fact_maintenance_predictions = equipment_failure_predictions.copy()
    if not fact_incidents.empty and "created_at" in fact_incidents.columns:
        fact_incidents = fact_incidents.copy()
        fact_incidents["date_key"] = pd.to_datetime(fact_incidents["created_at"], utc=True, errors="coerce").dt.strftime(
            "%Y%m%d"
        ).astype("Int64")

    flagged = 0
    if not equipment_failure_predictions.empty and "review_priority" in equipment_failure_predictions.columns:
        flagged = int((equipment_failure_predictions["review_priority"] == "high").sum())
    management_kpis["model_flagged_equipment"] = flagged

    outputs = {
        "dim_date": dim_date,
        "dim_application": dim_application,
        "dim_department": dim_department,
        "dim_supplier": dim_supplier,
        "dim_license_type": dim_license_type,
        "dim_incident_category": dim_incident_category,
        "dim_asset": dim_asset,
        "fact_incidents": fact_incidents,
        "fact_license_usage": asn,
        "fact_application_cost": application_cost_summary,
        "fact_application_monitoring": monitoring,
        "fact_security_events": risks,
        "fact_contracts": contracts,
        "fact_maintenance_predictions": fact_maintenance_predictions,
        "application_cost_summary": application_cost_summary,
        "license_utilization": license_utilization,
        "license_optimization_candidates": license_optimization_candidates,
        "incident_performance": incident_performance,
        "sla_performance": sla_performance,
        "supplier_contract_summary": supplier_contract_summary,
        "cybersecurity_risk_summary": cybersecurity_risk_summary,
        "application_performance": application_performance,
        "management_kpis": management_kpis,
        "equipment_failure_predictions": equipment_failure_predictions,
        "upcoming_contract_renewals": upcoming if not upcoming.empty else pd.DataFrame(),
    }

    manifest: dict[str, Any] = {
        "built_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "grain_notes": {
            "management_kpis": "one row per as_of snapshot",
            "license_utilization": "one row per application_id",
            "fact_incidents": "one row per incident_id",
        },
        "tables": {},
    }
    for name, df in outputs.items():
        out = gold_dir / name
        out.mkdir(parents=True, exist_ok=True)
        path = out / f"{name}.parquet"
        df.to_parquet(path, index=False)
        # CSV export for Power BI Desktop import path
        csv_path = out / f"{name}.csv"
        df.to_csv(csv_path, index=False)
        manifest["tables"][name] = {"rows": int(len(df)), "parquet": str(path).replace("\\", "/")}

    (gold_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--silver-dir", type=Path, default=Path("data/silver"))
    parser.add_argument("--gold-dir", type=Path, default=Path("data/gold"))
    args = parser.parse_args()
    print(json.dumps(build_gold(args.silver_dir, args.gold_dir), indent=2))


if __name__ == "__main__":
    main()
