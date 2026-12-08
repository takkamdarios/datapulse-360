"""Run local Bronze → Silver → Gold medallion pipeline."""

from __future__ import annotations

import argparse
import json
from importlib.machinery import SourceFileLoader
from pathlib import Path

from data.pipelines.bronze_ingest import run as bronze_run
from data.pipelines.gold_build import build_gold
from data.pipelines.silver_transform import transform_all


def _maybe_train_ai4i(gold_dir: Path, ai4i_csv: Path, artifacts: Path) -> dict | None:
    if not ai4i_csv.exists():
        return None
    mod = SourceFileLoader("train_ai4i", str(Path("machine-learning/src/train_ai4i.py"))).load_module()
    df = mod.load_ai4i(ai4i_csv)
    payload = mod.train_and_evaluate(df, seed=360)
    model = payload.pop("model")
    version = f"{payload['best_model']}-seed360"
    artifacts.mkdir(parents=True, exist_ok=True)
    metrics_path = artifacts / f"metrics_{version}.json"
    record = {
        **{k: v for k, v in payload.items() if k != "metrics"},
        "metrics": payload["metrics"],
        "benchmark_label": mod.BENCHMARK_LABEL,
    }
    # Drop non-JSON pieces already removed
    metrics_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    mod.write_gold_predictions(model, df, gold_dir, version)
    return {"model_version": version, "rows": int(len(df))}


def run_all(
    sample_dir: Path,
    bronze_dir: Path,
    silver_dir: Path,
    gold_dir: Path,
    batch_id: str | None = None,
    with_ml: bool = False,
    ai4i_csv: Path | None = None,
) -> dict:
    bronze_counts = bronze_run(sample_dir, bronze_dir, batch_id=batch_id)
    silver_report = transform_all(bronze_dir, silver_dir, batch_id=batch_id)
    ml_info = None
    if with_ml:
        ml_info = _maybe_train_ai4i(
            gold_dir,
            ai4i_csv or Path("data/raw/ai4i/extracted/ai4i2020.csv"),
            Path("machine-learning/artifacts"),
        )
    gold_manifest = build_gold(silver_dir, gold_dir)
    return {
        "bronze_counts": bronze_counts,
        "silver": silver_report,
        "ml": ml_info,
        "gold_tables": gold_manifest.get("tables", {}),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-dir", type=Path, default=Path("data/samples"))
    parser.add_argument("--bronze-dir", type=Path, default=Path("data/bronze"))
    parser.add_argument("--silver-dir", type=Path, default=Path("data/silver"))
    parser.add_argument("--gold-dir", type=Path, default=Path("data/gold"))
    parser.add_argument("--batch-id", type=str, default=None)
    parser.add_argument("--with-ml", action="store_true", help="Train AI4I and write Gold predictions before final Gold KPIs")
    args = parser.parse_args()
    result = run_all(
        args.sample_dir,
        args.bronze_dir,
        args.silver_dir,
        args.gold_dir,
        args.batch_id,
        with_ml=args.with_ml,
    )
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
