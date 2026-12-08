from __future__ import annotations

from importlib.machinery import SourceFileLoader
from pathlib import Path

import pandas as pd


def _load_module():
    path = Path("machine-learning/src/train_ai4i.py")
    return SourceFileLoader("train_ai4i", str(path)).load_module()


def test_ai4i_training_excludes_leakage_and_writes_metrics(tmp_path):
    src = Path("data/raw/ai4i/extracted/ai4i2020.csv")
    if not src.exists():
        df = pd.DataFrame(
            {
                "UDI": range(1, 201),
                "Product ID": ["L1"] * 100 + ["M1"] * 100,
                "Type": ["L"] * 100 + ["M"] * 100,
                "Air temperature [K]": 300.0,
                "Process temperature [K]": 310.0,
                "Rotational speed [rpm]": 1500,
                "Torque [Nm]": 40.0,
                "Tool wear [min]": list(range(100)) + list(range(100)),
                "Machine failure": [0] * 180 + [1] * 20,
                "TWF": 0,
                "HDF": 0,
                "PWF": 0,
                "OSF": 0,
                "RNF": 0,
            }
        )
        src = tmp_path / "ai4i.csv"
        df.to_csv(src, index=False)

    mod = _load_module()
    df = mod.load_ai4i(src)
    assert set(mod.LEAKAGE_COLS).isdisjoint(set(mod.FEATURE_COLS))
    payload = mod.train_and_evaluate(df, seed=360)
    assert payload["best_model"] in {"logistic_baseline", "random_forest"}
    assert "roc_auc" in payload["metrics"][payload["best_model"]]
    gold = tmp_path / "gold"
    mod.write_gold_predictions(payload["model"], df.head(50), gold, "test-model")
    preds = pd.read_parquet(gold / "equipment_failure_predictions" / "equipment_failure_predictions.parquet")
    assert len(preds) == 50
    assert preds["benchmark_label"].iloc[0].startswith("AI4I")
