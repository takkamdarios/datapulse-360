# Terraform (Azure reference) — DataPulse 360

Modules will define optional storage, networking, hosting, and Databricks workspace references.

**Do not `apply` paid resources without explicit approval.**

When Terraform CLI is installed:

```bash
terraform fmt -check
terraform init -backend=false
terraform validate
```

State files and `*.tfvars` with secrets must stay outside Git.
