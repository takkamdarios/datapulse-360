# Changelog

All notable changes to DataPulse 360 are documented in this file.

## [Unreleased]

### Added

- Requirements traceability matrix, project audit, and status dashboard docs.
- Silver/Gold local medallion pipeline with quarantine, KPI tables, star exports, and tests.
- AI4I baseline/alternative models with evaluation metrics and Gold predictions.
- Custom MCP analytical tool server (8 tools, token auth).
- Docker Compose API verified on host port 8360.
- PR template, Dependabot, expanded CI (medallion + image build).
- Power BI DAX measure specifications for Desktop implementation.

### Notes

- Local parquet medallion does **not** replace mandatory Databricks execution.
- Gold CSV exports do **not** replace genuine Power BI reports.
