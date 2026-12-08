"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Shell } from "@/components/Shell";
import { apiGet } from "@/lib/api";

type AppRow = {
  application_id: string;
  application_name: string;
  department_name: string;
  criticality: string;
  annual_cost_eur: number;
  lifecycle_status: string;
};

export default function PortfolioPage() {
  const [q, setQ] = useState("");
  const [items, setItems] = useState<AppRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("dp_token");
    if (!token) return;
    const params = new URLSearchParams({ limit: "50" });
    if (q) params.set("q", q);
    apiGet<{ items: AppRow[] }>(`/api/v1/portfolio/applications?${params}`, token)
      .then((r) => setItems(r.items))
      .catch((e) => setError(String(e.message || e)));
  }, [q]);

  return (
    <Shell title="Application portfolio">
      <input
        placeholder="Search application…"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        style={{ width: "100%", maxWidth: 420, padding: "0.7rem 0.8rem", borderRadius: 6, border: "1px solid #dbe3ee", marginBottom: 16 }}
      />
      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}
      <table style={{ width: "100%", borderCollapse: "collapse", background: "white", border: "1px solid #dbe3ee" }}>
        <thead>
          <tr style={{ textAlign: "left", background: "#f8fafc" }}>
            {["ID", "Name", "Department", "Criticality", "Lifecycle", "Annual cost"].map((h) => (
              <th key={h} style={{ padding: "0.75rem", borderBottom: "1px solid #dbe3ee", fontSize: 13 }}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((a) => (
            <tr key={a.application_id}>
              <td style={td}><Link href={`/portfolio/${a.application_id}`} style={{ color: "#0f766e" }}>{a.application_id}</Link></td>
              <td style={td}>{a.application_name}</td>
              <td style={td}>{a.department_name}</td>
              <td style={td}>{a.criticality}</td>
              <td style={td}>{a.lifecycle_status}</td>
              <td style={td}>{Number(a.annual_cost_eur).toLocaleString("en-BE")} EUR</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Shell>
  );
}

const td: React.CSSProperties = { padding: "0.7rem 0.75rem", borderBottom: "1px solid #eef2f7", fontSize: 14 };
