# Security Policy — DataPulse 360

## Supported versions

Development builds on `main` and `develop` prior to the 12 January 2027 delivery deadline.

## Reporting vulnerabilities

Open a private GitHub security advisory on [takkamdarios/datapulse-360](https://github.com/takkamdarios/datapulse-360) or contact the repository owner. Do not file public issues for undisclosed vulnerabilities.

## Hard rules

- Never commit secrets, PATs, cloud keys, `kaggle.json`, Databricks tokens, or `.env` files.
- Use synthetic or licensed public datasets only; no corporate Ypto or real employee data.
- MCP and API tools are read-only, parameterized, row-limited, and audited. No unrestricted SQL or shell.
- LLM outputs are untrusted; business figures must come from approved query tools, not model invention.
- Sanitize screenshots (workspace IDs, emails, tokens) before publishing evidence.
- Terraform state, kubeconfigs, and private publisher logs stay outside Git.

## Local development

Copy `.env.example` to `.env`. Prefer Databricks CLI profile authentication over long-lived tokens in files.
