"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { login } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("exec");
  const [password, setPassword] = useState("datapulse-exec");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const tok = await login(username, password);
      localStorage.setItem("dp_token", tok.access_token);
      localStorage.setItem("dp_roles", JSON.stringify(tok.roles));
      router.push("/executive");
    } catch {
      setError("Authentication failed. Use demo users from SECURITY docs.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ minHeight: "100vh", display: "grid", gridTemplateColumns: "1.1fr 0.9fr" }}>
      <section style={{ background: "linear-gradient(160deg, #0b1f33, #12304a 55%, #0f766e)", color: "white", padding: "4rem" }}>
        <p style={{ letterSpacing: "0.18em", textTransform: "uppercase", opacity: 0.8, fontSize: 12 }}>EuroTrans Group</p>
        <h1 style={{ fontFamily: '"Source Serif 4", serif', fontSize: "3.4rem", margin: "1rem 0 0.5rem", lineHeight: 1.05 }}>
          DataPulse 360
        </h1>
        <p style={{ maxWidth: 440, opacity: 0.9, fontSize: 18 }}>
          Application portfolio intelligence, license optimization, SLA and risk analytics — verified metrics, not invented AI figures.
        </p>
      </section>
      <section style={{ display: "grid", placeItems: "center", padding: "2rem" }}>
        <form onSubmit={onSubmit} style={{ width: "min(420px, 100%)", background: "white", border: "1px solid #dbe3ee", padding: "2rem", borderRadius: 8 }}>
          <h2 style={{ marginTop: 0 }}>Sign in</h2>
          <label style={{ display: "block", marginBottom: 12, fontSize: 14 }}>
            Username
            <input value={username} onChange={(e) => setUsername(e.target.value)} style={inputStyle} />
          </label>
          <label style={{ display: "block", marginBottom: 12, fontSize: 14 }}>
            Password
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} style={inputStyle} />
          </label>
          {error && <p style={{ color: "#b91c1c", fontSize: 14 }}>{error}</p>}
          <button disabled={loading} type="submit" style={buttonStyle}>
            {loading ? "Signing in…" : "Continue"}
          </button>
          <p style={{ color: "#64748b", fontSize: 12, marginBottom: 0 }}>
            Demo: exec / datapulse-exec · admin / datapulse-admin
          </p>
        </form>
      </section>
    </main>
  );
}

const inputStyle: React.CSSProperties = {
  display: "block",
  width: "100%",
  marginTop: 6,
  padding: "0.7rem 0.8rem",
  border: "1px solid #dbe3ee",
  borderRadius: 6,
  font: "inherit",
};

const buttonStyle: React.CSSProperties = {
  width: "100%",
  marginTop: 8,
  marginBottom: 12,
  padding: "0.8rem 1rem",
  border: 0,
  borderRadius: 6,
  background: "#0f766e",
  color: "white",
  fontWeight: 600,
  cursor: "pointer",
};
