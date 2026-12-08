"""Train AI4I predictive maintenance baseline (synthetic industrial benchmark).

Leakage controls: exclude TWF/HDF/PWF/OSF/RNF failure-mode columns from features.
Not railway or safety-critical operational advice.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FEATURE_COLS = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]
TARGET = "Machine failure"
LEAKAGE_COLS = ["TWF", "HDF", "PWF", "OSF", "RNF"]
BENCHMARK_LABEL = "AI4I-2020-synthetic-industrial-benchmark-NOT-safety-critical"


def load_ai4i(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in FEATURE_COLS + [TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    for c in LEAKAGE_COLS:
        if c not in df.columns:
            raise ValueError(f"Expected leakage column present for exclusion check: {c}")
    return df


def train_and_evaluate(df: pd.DataFrame, seed: int = 360) -> dict:
    X = df[FEATURE_COLS].copy()
    y = df[TARGET].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y
    )

    pre = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["Type"]),
            (
                "num",
                StandardScaler(),
                [c for c in FEATURE_COLS if c != "Type"],
            ),
        ]
    )

    baseline = Pipeline(
        [
            ("pre", pre),
            (
                "clf",
                LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed),
            ),
        ]
    )
    alt = Pipeline(
        [
            ("pre", pre),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=200,
                    max_depth=12,
                    class_weight="balanced_subsample",
                    random_state=seed,
                    n_jobs=-1,
                ),
            ),
        ]
    )

    results = {}
    best_name = None
    best_model = None
    best_f1 = -1.0
    for name, model in [("logistic_baseline", baseline), ("random_forest", alt)]:
        model.fit(X_train, y_train)
        proba = model.predict_proba(X_test)[:, 1]
        pred = (proba >= 0.5).astype(int)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, pred, average="binary", zero_division=0
        )
        auc = float(roc_auc_score(y_test, proba))
        cm = confusion_matrix(y_test, pred).tolist()
        results[name] = {
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1),
            "roc_auc": auc,
            "confusion_matrix": cm,
            "classification_report": classification_report(y_test, pred, zero_division=0),
        }
        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = model

    assert best_model is not None and best_name is not None
    return {
        "best_model": best_name,
        "metrics": results,
        "model": best_model,
        "feature_columns": FEATURE_COLS,
        "excluded_leakage_columns": LEAKAGE_COLS,
        "seed": seed,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "positive_rate": float(y.mean()),
    }


def write_gold_predictions(model, df: pd.DataFrame, gold_dir: Path, model_version: str) -> Path:
    proba = model.predict_proba(df[FEATURE_COLS])[:, 1]
    out = pd.DataFrame(
        {
            "asset_id": df["UDI"].astype(str).radd("AI4I-"),
            "product_id": df["Product ID"],
            "failure_probability": np.round(proba, 6),
            "model_version": model_version,
            "evaluated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "benchmark_label": BENCHMARK_LABEL,
            "review_priority": pd.cut(
                proba, bins=[-0.01, 0.2, 0.5, 1.0], labels=["low", "medium", "high"]
            ).astype(str),
        }
    )
    dest = gold_dir / "equipment_failure_predictions"
    dest.mkdir(parents=True, exist_ok=True)
    out.to_parquet(dest / "equipment_failure_predictions.parquet", index=False)
    out.to_csv(dest / "equipment_failure_predictions.csv", index=False)
    return dest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/ai4i/extracted/ai4i2020.csv"),
    )
    parser.add_argument("--artifacts", type=Path, default=Path("machine-learning/artifacts"))
    parser.add_argument("--gold-dir", type=Path, default=Path("data/gold"))
    parser.add_argument("--seed", type=int, default=360)
    args = parser.parse_args()

    df = load_ai4i(args.input)
    payload = train_and_evaluate(df, seed=args.seed)
    model = payload.pop("model")
    version = f"{payload['best_model']}-seed{args.seed}"
    args.artifacts.mkdir(parents=True, exist_ok=True)
    model_path = args.artifacts / f"model_{version}.joblib"
    joblib.dump(model, model_path)
    metrics_path = args.artifacts / f"metrics_{version}.json"
    record = {
        **payload,
        "model_path": str(model_path).replace("\\", "/"),
        "benchmark_label": BENCHMARK_LABEL,
        "trained_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "disclaimer": "Synthetic AI4I benchmark probabilities are not safety-critical recommendations.",
    }
    # ensure JSON serializable (drop non-serial nested if needed)
    metrics_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    write_gold_predictions(model, df, args.gold_dir, version)
    print(json.dumps({k: record[k] for k in record if k != "metrics"}, indent=2))
    print("best_f1", record["metrics"][record["best_model"]]["f1"])
    print("best_roc_auc", record["metrics"][record["best_model"]]["roc_auc"])


if __name__ == "__main__":
    main()
