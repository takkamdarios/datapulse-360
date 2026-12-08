# Docker deployment — DataPulse 360

Host port **8360** maps to container 8000 (avoids conflicts with CyberShield `:8000` and AgentSphere `:8001` on the same machine).

```powershell
docker compose build api
docker compose up -d api
curl http://127.0.0.1:8360/health
docker compose down
```

Verified 2026-12-08: image builds; health returns `organization_id=eurotrans-group`; portfolio endpoint returns synthetic applications.
