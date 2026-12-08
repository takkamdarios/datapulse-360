"use client";

import { useEffect, useState } from "react";
import { Shell } from "@/components/Shell";
import { apiGet } from "@/lib/api";

type Row = Record<string, string | number>;

export default function LicensesPage() {
  const [items, setItems] = useState<Row[]>([]);
  useEffect(() => {
    const token = localStorage.getItem("dp_token");
    if (!token) return;
    apiGet<{ items: Row[]; disclaimer: string }>("/api/v1/portfolio/license-optimization-candidates?limit=20", token)
      .then((r) => setItems(r.items));
  }, []);
  return (
    <Shell title="License optimization candidates">
      <p style={{ color: "#64748b" }}>Potential savings are conditional — not guaranteed cash recovery.</p>
      <table style={{ width: "100%", borderCollapse: "collapse", background: "white", border: "1px solid #dbe3ee" }}>
        <thead>
          <tr style={{ background: "#f8fafc", textAlign: "left" }}>
            {["Application", "Inactive", "Purchased", "Potential EUR"].map((h) => (
              <th key={h} style={{ padding: 12, borderBottom: "1px solid #dbe3ee", fontSize: 13 }}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((r) => (
            <tr key={String(r.application_id)}>
              <td style={td}>{String(r.application_name)}</td>
              <td style={td}>{String(r.inactive_candidates)}</td>
              <td style={td}>{String(r.purchased_seats)}</td>
              <td style={td}>{Number(r.potential_annual_savings_eur).toLocaleString("en-BE")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Shell>
  );
}
const td: React.CSSProperties = { padding: 12, borderBottom: "1px solid #eef2f7", fontSize: 14 };
