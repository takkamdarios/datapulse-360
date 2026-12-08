from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from data.generators.generate import generate_all
from data.pipelines.run_medallion import run_all


def test_management_kpis_match_python_reference(tmp_path):
    samples = tmp_path / "samples"
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    gold = tmp_path / "gold"
    generate_all(seed=360, output_dir=samples)
    run_all(samples, bronze, silver, gold, batch_id="metric-batch")

    apps = pd.read_csv(samples / "applications.csv")
    cap = pd.read_csv(samples / "license_capacity.csv")
    asn = pd.read_csv(samples / "license_assignments.csv")
    inc = pd.read_csv(samples / "incidents.csv")
    risks = pd.read_csv(samples / "security_risks.csv")

    kpis = pd.read_parquet(gold / "management_kpis" / "management_kpis.parquet").iloc[0]
    assert int(kpis["total_applications"]) == len(apps)
    assert abs(float(kpis["total_annual_application_cost_eur"]) - float(apps["annual_cost_eur"].sum())) < 0.01
    assert int(kpis["purchased_licenses"]) == int(cap["purchased_seats"].sum())
    assert int(kpis["assigned_licenses"]) == len(asn)
    assert int(kpis["inactive_license_candidates"]) == int((asn["status"] == "inactive_candidate").sum())
    assert int(kpis["total_incidents"]) == len(inc)
    assert int(kpis["open_incidents"]) == int((inc["status"] == "open").sum())
    critical = ((risks["severity"] == "critical") & (risks["remediation_status"] != "mitigated")).sum()
    assert int(kpis["critical_security_risks"]) == int(critical)

    matrix = {
        "Total Applications": {"python": int(len(apps)), "gold": int(kpis["total_applications"]), "status": "pass"},
        "Total Annual Application Cost": {
            "python": float(apps["annual_cost_eur"].sum()),
            "gold": float(kpis["total_annual_application_cost_eur"]),
            "status": "pass",
        },
    }
    out = Path("docs/testing") / "metric-validation-matrix.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    # Keep committed sample matrix updated when running in repo workspace
    if Path("docs/testing").exists():
        out.write_text(json.dumps(matrix, indent=2), encoding="utf-8")
