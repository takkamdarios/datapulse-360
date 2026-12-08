from __future__ import annotations

import pandas as pd

from data.generators.generate import generate_all
from data.pipelines.run_medallion import run_all


def test_star_dims_and_license_unit_cost_no_suffix_collision(tmp_path):
    samples = tmp_path / "samples"
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    gold = tmp_path / "gold"
    generate_all(seed=360, output_dir=samples)
    run_all(samples, bronze, silver, gold, batch_id="star-batch")

    dim_date = pd.read_parquet(gold / "dim_date" / "dim_date.parquet")
    assert len(dim_date) >= 365 * 3
    assert dim_date["date_key"].is_unique

    dim_app = pd.read_parquet(gold / "dim_application" / "dim_application.parquet")
    assert dim_app["application_id"].is_unique

    util = pd.read_parquet(gold / "license_utilization" / "license_utilization.parquet")
    assert "unit_cost_eur" in util.columns
    assert "unit_cost_eur_x" not in util.columns
    assert "unit_cost_eur_y" not in util.columns

    # Financial regression: savings == inactive * unit cost
    bad = util.loc[
        (util["inactive_candidates"] * util["unit_cost_eur"]).round(2) != util["potential_annual_savings_eur"]
    ]
    assert bad.empty

    facts = pd.read_parquet(gold / "fact_incidents" / "fact_incidents.parquet")
    assert "date_key" in facts.columns
    orphans = facts.loc[~facts["application_id"].isin(set(dim_app["application_id"]))]
    assert orphans.empty
