"""Run local Bronze → Silver → Gold medallion pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data.pipelines.bronze_ingest import run as bronze_run
from data.pipelines.gold_build import build_gold
from data.pipelines.silver_transform import transform_all


def run_all(sample_dir: Path, bronze_dir: Path, silver_dir: Path, gold_dir: Path, batch_id: str | None = None) -> dict:
    bronze_counts = bronze_run(sample_dir, bronze_dir, batch_id=batch_id)
    silver_report = transform_all(bronze_dir, silver_dir, batch_id=batch_id)
    gold_manifest = build_gold(silver_dir, gold_dir)
    return {
        "bronze_counts": bronze_counts,
        "silver": silver_report,
        "gold_tables": gold_manifest.get("tables", {}),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-dir", type=Path, default=Path("data/samples"))
    parser.add_argument("--bronze-dir", type=Path, default=Path("data/bronze"))
    parser.add_argument("--silver-dir", type=Path, default=Path("data/silver"))
    parser.add_argument("--gold-dir", type=Path, default=Path("data/gold"))
    parser.add_argument("--batch-id", type=str, default=None)
    args = parser.parse_args()
    result = run_all(args.sample_dir, args.bronze_dir, args.silver_dir, args.gold_dir, args.batch_id)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
