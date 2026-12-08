from __future__ import annotations

import json

import pandas as pd

from data.generators.generate import generate_all
from data.pipelines.run_medallion import run_all


def test_medallion_end_to_end_and_idempotent_counts(tmp_path):
    samples = tmp_path / "samples"
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    gold = tmp_path / "gold"
    generate_all(seed=360, output_dir=samples)

    first = run_all(samples, bronze, silver, gold, batch_id="batch-a")
    assert first["bronze_counts"]["applications"] == 150
    assert first["silver"]["tables"]["applications"]["accepted"] == 150
    kpis = pd.read_parquet(gold / "management_kpis" / "management_kpis.parquet")
    assert len(kpis) == 1
    assert int(kpis.iloc[0]["total_applications"]) == 150
    assert float(kpis.iloc[0]["total_annual_application_cost_eur"]) > 0

    util = pd.read_parquet(gold / "license_utilization" / "license_utilization.parquet")
    assert "potential_annual_savings_eur" in util.columns
    assert (gold / "manifest.json").exists()

    # second run with new batch overwrites outputs; counts remain stable
    second = run_all(samples, bronze, silver, gold, batch_id="batch-b")
    assert second["bronze_counts"] == first["bronze_counts"]
    assert second["silver"]["tables"]["incidents"]["accepted"] == first["silver"]["tables"]["incidents"]["accepted"]

    report = json.loads((silver / "quality_report.json").read_text(encoding="utf-8"))
    assert report["batch_id"] == "batch-b"
