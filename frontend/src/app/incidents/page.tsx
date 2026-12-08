"use client";

import { useEffect, useState } from "react";
import { Shell } from "@/components/Shell";
import { apiGet } from "@/lib/api";

export default function IncidentsPage() {
  const [items, setItems] = useState<Record<string, string | number>[]>([]);
  useEffect(() => {
    const token = localStorage.getItem("dp_token");
    if (!token) return;
    apiGet<{ items: Record<string, string | number>[] }>("/api/v1/analytics/incidents?limit=30", token).then((r) => setItems(r.items));
  }, []);
  return (
    <Shell title="IT incident analytics">
      <table style={{ width: "100%", borderCollapse: "collapse", background: "white", border: "1px solid #dbe3ee" }}>
        <thead>
          <tr style={{ background: "#f8fafc", textAlign: "left" }}>
            {["Application", "Total", "Open", "MTTR (h)", "SLA"].map((h) => (
              <th key={h} style={{ padding: 12, borderBottom: "1px solid #dbe3ee", fontSize: 13 }}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((r) => (
            <tr key={String(r.application_id)}>
              <td style={td}>{String(r.application_id)}</td>
              <td style={td}>{String(r.total_incidents)}</td>
              <td style={td}>{String(r.open_incidents)}</td>
              <td style={td}>{r.mttr_hours == null ? "—" : Number(r.mttr_hours).toFixed(2)}</td>
              <td style={td}>{r.sla_compliance_rate == null ? "—" : `${(Number(r.sla_compliance_rate) * 100).toFixed(1)}%`}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Shell>
  );
}
const td: React.CSSProperties = { padding: 12, borderBottom: "1px solid #eef2f7", fontSize: 14 };
