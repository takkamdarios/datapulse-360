"""Databricks/local entrypoint wrapper.

Implementation lives in `data.pipelines.bronze_ingest` to avoid clashing with the
`databricks` CLI Python package name.
"""

from data.pipelines.bronze_ingest import main

if __name__ == "__main__":
    main()
