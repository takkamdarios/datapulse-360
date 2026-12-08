"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { ReactNode, useEffect } from "react";

const links = [
  { href: "/executive", label: "Executive" },
  { href: "/portfolio", label: "Portfolio" },
  { href: "/licenses", label: "Licenses" },
  { href: "/incidents", label: "Incidents" },
  { href: "/pipelines", label: "Pipelines" },
];

export function Shell({ children, title }: { children: ReactNode; title: string }) {
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    if (!localStorage.getItem("dp_token")) router.replace("/");
  }, [router]);

  return (
    <div style={{ display: "grid", gridTemplateColumns: "240px 1fr", minHeight: "100vh" }}>
      <aside style={{ background: "#0b1f33", color: "white", padding: "1.5rem 1rem" }}>
        <div style={{ fontFamily: '"Source Serif 4", serif', fontSize: 22, marginBottom: 24 }}>DataPulse 360</div>
        <nav style={{ display: "grid", gap: 8 }}>
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              style={{
                padding: "0.65rem 0.8rem",
                borderRadius: 6,
                background: pathname === l.href ? "#0f766e" : "transparent",
              }}
            >
              {l.label}
            </Link>
          ))}
        </nav>
        <button
          onClick={() => {
            localStorage.removeItem("dp_token");
            router.push("/");
          }}
          style={{ marginTop: 32, background: "transparent", color: "#94a3b8", border: "1px solid #334155", borderRadius: 6, padding: "0.5rem 0.8rem", cursor: "pointer" }}
        >
          Sign out
        </button>
      </aside>
      <div>
        <header style={{ padding: "1.25rem 2rem", borderBottom: "1px solid #dbe3ee", background: "rgba(255,255,255,0.7)", backdropFilter: "blur(8px)" }}>
          <h1 style={{ margin: 0, fontSize: 22 }}>{title}</h1>
          <p style={{ margin: "0.35rem 0 0", color: "#64748b", fontSize: 13 }}>Synthetic EuroTrans demonstration data · EUR · UTC metrics</p>
        </header>
        <div style={{ padding: "1.5rem 2rem" }}>{children}</div>
      </div>
    </div>
  );
}
