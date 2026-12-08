# ADR 0001 — Bootstrap stack and fixture-first vertical slice

## Status

Accepted — 2026-12-08

## Context

Databricks Free Edition auth, Kaggle CLI, Terraform, and local Kubernetes tooling are not all available on day one. Delivery still requires a public repo and reproducible data quickly.

## Decision

1. Start with fixed-seed synthetic CSV fixtures and a FastAPI read API.
2. Keep Databricks notebooks/jobs and Power BI folders ready; implement lakehouse next.
3. Treat runtime LLM as `mock` by default.
4. Host publishing automation outside the public repository.

## Consequences

- Objective 1–2 can progress immediately with honest blockers documented.
- API contracts should remain stable when swapping CSV → Gold tables.
