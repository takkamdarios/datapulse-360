from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services import portfolio as portfolio_service
from data.generators.generate import generate_all


def test_health_and_portfolio(tmp_path, monkeypatch):
    generate_all(seed=360, output_dir=tmp_path)
    monkeypatch.setenv("SAMPLE_OUTPUT_DIR", str(tmp_path))
    from backend.app.core.config import get_settings

    get_settings.cache_clear()
    portfolio_service._read_csv.cache_clear()
    monkeypatch.setattr(portfolio_service, "_samples_dir", lambda: Path(tmp_path))

    client = TestClient(app)
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["auth"] == "jwt-rbac"

    assert client.get("/api/v1/portfolio/applications").status_code == 401
    assert client.post("/api/v1/auth/token", data={"username": "admin", "password": "wrong"}).status_code == 401

    tok = client.post("/api/v1/auth/token", data={"username": "admin", "password": "datapulse-admin"})
    assert tok.status_code == 200
    headers = {"Authorization": f"Bearer {tok.json()['access_token']}"}

    apps = client.get("/api/v1/portfolio/applications", params={"limit": 5}, headers=headers)
    assert apps.status_code == 200
    body = apps.json()
    assert body["count"] == 5
    assert body["provenance"] == "synthetic-eurotrans-fictional"

    app_id = body["items"][0]["application_id"]
    detail = client.get(f"/api/v1/portfolio/applications/{app_id}", headers=headers)
    assert detail.status_code == 200
    assert "license_summary" in detail.json()

    candidates = client.get("/api/v1/portfolio/license-optimization-candidates", headers=headers)
    assert candidates.status_code == 200
    assert "disclaimer" in candidates.json()
