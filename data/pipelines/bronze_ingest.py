"""Bronze ingest for synthetic EuroTrans CSV sources (local precursor).

Preserves original records and adds ingest metadata. Databricks Delta execution
is still required for Objective 4; this module supports local/CI reproducibility.
"""

from __future__ import annotations

import argparse
import hashlib
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

BRONZE_TABLES = [
    "applications",
    "license_capacity",
    "license_assignments",
    "incidents",
    "suppliers",
    "contracts",
    "monitoring",
    "security_risks",
]


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ingest_table(csv_path: Path, batch_id: str, output_dir: Path) -> Path:
    df = pd.read_csv(csv_path)
    ingested_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    df = df.copy()
    df["_source_system"] = "synthetic-generator"
    df["_source_file"] = csv_path.name
    df["_source_file_sha256"] = _file_sha256(csv_path)
    df["_ingest_batch_id"] = batch_id
    df["_ingested_at_utc"] = ingested_at
    df["_record_status"] = "ingested"
    df["_pipeline_version"] = "bronze-local-0.1.0"
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / f"{csv_path.stem}.parquet"
    df.to_parquet(out, index=False)
    return out


def run(sample_dir: Path, bronze_dir: Path, batch_id: str | None = None) -> dict[str, int]:
    batch = batch_id or datetime.now(UTC).strftime("batch-%Y%m%dT%H%M%SZ")
    counts: dict[str, int] = {}
    for name in BRONZE_TABLES:
        csv_path = sample_dir / f"{name}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(csv_path)
        out = ingest_table(csv_path, batch, bronze_dir / name)
        counts[name] = int(pd.read_parquet(out).shape[0])
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Local Bronze ingest for synthetic CSVs")
    parser.add_argument("--sample-dir", type=Path, default=Path("data/samples"))
    parser.add_argument("--bronze-dir", type=Path, default=Path("data/bronze"))
    parser.add_argument("--batch-id", type=str, default=None)
    args = parser.parse_args()
    counts = run(args.sample_dir, args.bronze_dir, args.batch_id)
    for name, n in counts.items():
        print(f"{name}: {n}")


if __name__ == "__main__":
    main()
