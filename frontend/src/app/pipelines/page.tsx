"use client";

import { Shell } from "@/components/Shell";

export default function PipelinesPage() {
  return (
    <Shell title="Pipeline monitoring">
      <div style={{ background: "white", border: "1px solid #dbe3ee", borderRadius: 8, padding: "1.2rem" }}>
        <h2 style={{ marginTop: 0 }}>Local medallion</h2>
        <p>Environment: <strong>local</strong> (pandas/parquet). Not a Databricks job success claim.</p>
        <ul>
          <li>Command: <code>python -m data.pipelines.run_medallion --with-ml</code></li>
          <li>Quality report: <code>data/silver/quality_report.json</code></li>
          <li>Gold manifest: <code>data/gold/manifest.json</code></li>
        </ul>
        <h2>Databricks</h2>
        <p>Status: <strong>blocked pending Free Edition auth</strong>. Notebooks ready under <code>databricks/notebooks/</code>.</p>
      </div>
    </Shell>
  );
}
