"use client";

import { useEffect, useState } from "react";
import { Shell } from "@/components/Shell";
import { apiGet } from "@/lib/api";

type KpiRow = Record<string, string | number>;

export default function ExecutivePage() {
  const [kpis, setKpis] = useState<KpiRow | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("dp_token");
    if (!token) return;
    apiGet<{ items: KpiRow[] }>("/api/v1/analytics/management-kpis", token)
      .then((r) => setKpis(r.items[0] || null))
      .catch((e) => setError(String(e.message || e)));
  }, []);

  const cards = kpis
    ? [
        ["Annual app cost (EUR)", Number(kpis.total_annual_application_cost_eur).toLocaleString("en-BE")],
        ["Applications", kpis.total_applications],
        ["Inactive license candidates", kpis.inactive_license_candidates],
        ["Open incidents", kpis.open_incidents],
        ["Critical risks", kpis.critical_security_risks],
        ["Renewals (90d)", kpis.upcoming_contract_renewals_90d],
      ]
    : [];

  return (
    <Shell title="Executive overview">
      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}
      {!kpis && !error && <p>Loading verified Gold KPIs…</p>}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, minmax(0, 1fr))", gap: 16 }}>
        {cards.map(([label, value]) => (
          <div key={String(label)} style={{ background: "white", border: "1px solid #dbe3ee", borderRadius: 8, padding: "1.1rem 1.2rem" }}>
            <div style={{ color: "#64748b", fontSize: 13 }}>{label}</div>
            <div style={{ fontSize: 28, fontWeight: 700, marginTop: 8 }}>{value}</div>
          </div>
        ))}
      </div>
    </Shell>
  );
}
