from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app


def test_ciso_cannot_access_license_optimization():
    client = TestClient(app)
    tok = client.post("/api/v1/auth/token", data={"username": "ciso", "password": "datapulse-ciso"})
    assert tok.status_code == 200
    headers = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    denied = client.get("/api/v1/portfolio/license-optimization-candidates", headers=headers)
    assert denied.status_code == 403


def test_exec_can_read_me():
    client = TestClient(app)
    tok = client.post("/api/v1/auth/token", data={"username": "exec", "password": "datapulse-exec"})
    headers = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert "executive_viewer" in me.json()["roles"]
