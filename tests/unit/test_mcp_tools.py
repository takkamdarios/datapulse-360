from __future__ import annotations

from importlib.machinery import SourceFileLoader
from pathlib import Path

from data.generators.generate import generate_all
from data.pipelines.run_medallion import run_all
from fastapi.testclient import TestClient


def _load_mcp():
    return SourceFileLoader("mcp_server", "mcp-server/src/server.py").load_module()


def test_mcp_requires_auth_and_returns_kpis(tmp_path, monkeypatch):
    samples = tmp_path / "samples"
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    gold = tmp_path / "gold"
    generate_all(seed=360, output_dir=samples)
    run_all(samples, bronze, silver, gold, batch_id="mcp-batch")

    mod = _load_mcp()
    monkeypatch.setenv("GOLD_DIR", str(gold))
    monkeypatch.setenv("MCP_API_TOKEN", "test-token")
    mod.GOLD_DIR = gold
    mod.TOKEN = "test-token"
    client = TestClient(mod.APP)

    denied = client.get("/tools/get_executive_kpis")
    assert denied.status_code == 401

    ok = client.get("/tools/get_executive_kpis", headers={"X-API-Token": "test-token"})
    assert ok.status_code == 200
    body = ok.json()
    assert body["row_count"] == 1
    assert "management_kpis" in body["source_tables"][0]
