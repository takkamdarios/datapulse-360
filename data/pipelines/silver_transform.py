"""Silver layer: type coercion, null handling, deduplication, referential checks."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED = {
    "applications": ["application_id", "organization_id", "annual_cost_eur"],
    "license_capacity": ["license_capacity_id", "application_id", "purchased_seats"],
    "license_assignments": ["license_assignment_id", "application_id", "user_id"],
    "incidents": ["incident_id", "application_id", "created_at", "status"],
    "suppliers": ["supplier_id", "supplier_name"],
    "contracts": ["contract_id", "application_id", "supplier_id"],
    "monitoring": ["application_id", "observed_at"],
    "security_risks": ["risk_id", "application_id", "severity"],
}


def _read_bronze(bronze_dir: Path, name: str) -> pd.DataFrame:
    path = bronze_dir / name / f"{name}.parquet"
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_parquet(path)


def _dedupe(df: pd.DataFrame, key: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    if key not in df.columns:
        return df.copy(), df.iloc[0:0].copy()
    dup_mask = df.duplicated(subset=[key], keep="first")
    return df.loc[~dup_mask].copy(), df.loc[dup_mask].copy()


def _quarantine_nulls(df: pd.DataFrame, cols: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    mask = pd.Series(False, index=df.index)
    for c in cols:
        if c in df.columns:
            mask = mask | df[c].isna() | (df[c].astype(str).str.len() == 0)
    return df.loc[~mask].copy(), df.loc[mask].copy()


def transform_all(bronze_dir: Path, silver_dir: Path, batch_id: str | None = None) -> dict[str, Any]:
    batch = batch_id or datetime.now(UTC).strftime("silver-%Y%m%dT%H%M%SZ")
    silver_dir.mkdir(parents=True, exist_ok=True)
    quarantine_dir = silver_dir / "_quarantine"
    quarantine_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "batch_id": batch,
        "processed_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tables": {},
    }

    apps = _read_bronze(bronze_dir, "applications")
    apps_ok, apps_q = _quarantine_nulls(apps, REQUIRED["applications"])
    apps_ok, apps_d = _dedupe(apps_ok, "application_id")
    app_ids = set(apps_ok["application_id"])

    def ref_filter(df: pd.DataFrame, col: str = "application_id") -> tuple[pd.DataFrame, pd.DataFrame]:
        if col not in df.columns:
            return df, df.iloc[0:0]
        ok = df[col].isin(app_ids)
        return df.loc[ok].copy(), df.loc[~ok].copy()

    tables: dict[str, pd.DataFrame] = {"applications": apps_ok}
    quarantined: dict[str, pd.DataFrame] = {
        "applications": pd.concat([apps_q, apps_d], ignore_index=True),
    }

    for name, key in [
        ("license_capacity", "license_capacity_id"),
        ("license_assignments", "license_assignment_id"),
        ("incidents", "incident_id"),
        ("suppliers", "supplier_id"),
        ("contracts", "contract_id"),
        ("monitoring", "observed_at"),
        ("security_risks", "risk_id"),
    ]:
        raw = _read_bronze(bronze_dir, name)
        ok, qnull = _quarantine_nulls(raw, REQUIRED[name])
        if name != "suppliers":
            ok, qref = ref_filter(ok)
        else:
            qref = ok.iloc[0:0]
        if name == "monitoring":
            dup_mask = ok.duplicated(subset=["application_id", "observed_at"], keep="first")
            qd = ok.loc[dup_mask].copy()
            ok = ok.loc[~dup_mask].copy()
        else:
            ok, qd = _dedupe(ok, key)
        tables[name] = ok
        quarantined[name] = pd.concat([qnull, qref, qd], ignore_index=True)

    # normalize incident timestamps
    inc = tables["incidents"]
    if not inc.empty:
        inc["created_at"] = pd.to_datetime(inc["created_at"], utc=True, errors="coerce")
        inc["resolved_at"] = pd.to_datetime(inc["resolved_at"], utc=True, errors="coerce")
        bad = inc["created_at"].isna()
        quarantined["incidents"] = pd.concat([quarantined["incidents"], inc.loc[bad]], ignore_index=True)
        tables["incidents"] = inc.loc[~bad].copy()

    for name, df in tables.items():
        out = silver_dir / name
        out.mkdir(parents=True, exist_ok=True)
        df = df.copy()
        df["_silver_batch_id"] = batch
        df["_quality_status"] = "passed"
        df.to_parquet(out / f"{name}.parquet", index=False)
        q = quarantined[name]
        if not q.empty:
            q = q.copy()
            q["_silver_batch_id"] = batch
            q["_quality_status"] = "rejected"
            q.to_parquet(quarantine_dir / f"{name}.parquet", index=False)
        report["tables"][name] = {
            "accepted": int(len(df)),
            "rejected": int(len(q)),
        }

    (silver_dir / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bronze-dir", type=Path, default=Path("data/bronze"))
    parser.add_argument("--silver-dir", type=Path, default=Path("data/silver"))
    parser.add_argument("--batch-id", type=str, default=None)
    args = parser.parse_args()
    report = transform_all(args.bronze_dir, args.silver_dir, args.batch_id)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
