# Contributing — DataPulse 360

## Branches

- `main` — stable demonstrable
- `develop` — integration
- `feature/*`, `fix/*`, `docs/*`, `refactor/*` — work branches

## Commits

Use Conventional Commits (`feat`, `fix`, `docs`, `test`, `ci`, `chore`, …).

## Checks before push

```powershell
ruff check data backend tests mcp-server/src
pytest -q
```

Do not commit `.env`, `kaggle.json`, raw restricted datasets, or Terraform state.

## Publishing

GitHub write automation must use the private local publisher and Brussels windows. Local coding/tests may occur anytime.
