import { chromium } from "playwright";
import fs from "fs";
import path from "path";

const outDir = path.resolve("docs/screenshots");
fs.mkdirSync(outDir, { recursive: true });
const base = process.env.WEB_BASE || "http://127.0.0.1:3000";
const api = process.env.API_BASE || "http://127.0.0.1:8360";

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

await page.goto(base, { waitUntil: "networkidle" });
await page.screenshot({ path: path.join(outDir, "web-login.png"), fullPage: true });

const inputs = page.locator("input");
await inputs.nth(0).fill("exec");
await inputs.nth(1).fill("datapulse-exec");
await page.getByRole("button", { name: /continue/i }).click();
await page.waitForURL("**/executive", { timeout: 20000 });
await page.waitForTimeout(2000);
await page.screenshot({ path: path.join(outDir, "web-executive.png"), fullPage: true });

await page.goto(`${base}/portfolio`, { waitUntil: "networkidle" });
await page.waitForTimeout(1500);
await page.screenshot({ path: path.join(outDir, "web-portfolio.png"), fullPage: true });

await page.goto(`${base}/licenses`, { waitUntil: "networkidle" });
await page.waitForTimeout(1500);
await page.screenshot({ path: path.join(outDir, "web-licenses.png"), fullPage: true });

fs.writeFileSync(
  path.join(outDir, "runtime-evidence.txt"),
  `api_health=${api}/health k8s_port_forward=http://127.0.0.1:8361/health captured_at=${new Date().toISOString()}\n`
);

await browser.close();
console.log("Screenshots written to", outDir);
