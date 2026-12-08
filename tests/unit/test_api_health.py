from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services import portfolio as portfolio_service
from data.generators.generate import generate_all


def test_health_and_portfolio(tmp_path, monkeypatch):
    generate_all(seed=360, output_dir=tmp_path)
    monkeypatch.setenv("SAMPLE_OUTPUT_DIR", str(tmp_path))
    # reset cached settings and CSV cache
    from backend.app.core.config import get_settings

    get_settings.cache_clear()
    portfolio_service._read_csv.cache_clear()
    monkeypatch.setattr(portfolio_service, "_samples_dir", lambda: Path(tmp_path))

    client = TestClient(app)
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    apps = client.get("/api/v1/portfolio/applications", params={"limit": 5})
    assert apps.status_code == 200
    body = apps.json()
    assert body["count"] == 5
    assert body["provenance"] == "synthetic-eurotrans-fictional"

    app_id = body["items"][0]["application_id"]
    detail = client.get(f"/api/v1/portfolio/applications/{app_id}")
    assert detail.status_code == 200
    assert "license_summary" in detail.json()

    candidates = client.get("/api/v1/portfolio/license-optimization-candidates")
    assert candidates.status_code == 200
    assert "disclaimer" in candidates.json()
