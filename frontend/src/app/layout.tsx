import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DataPulse 360",
  description: "Enterprise intelligence for EuroTrans Group (fictional)",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
