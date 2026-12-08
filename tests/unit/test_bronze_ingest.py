from __future__ import annotations

import pandas as pd

from data.generators.generate import generate_all
from data.pipelines.bronze_ingest import run


def test_bronze_ingest_adds_metadata(tmp_path):
    sample = tmp_path / "samples"
    bronze = tmp_path / "bronze"
    generate_all(seed=360, output_dir=sample)
    counts = run(sample, bronze, batch_id="batch-test")
    assert counts["applications"] == 150
    df = pd.read_parquet(bronze / "applications" / "applications.parquet")
    assert "_ingest_batch_id" in df.columns
    assert (df["_ingest_batch_id"] == "batch-test").all()
    assert (df["_record_status"] == "ingested").all()
