# Dataset Registry — DataPulse 360

Currency for enterprise synthetics: **EUR**. Event timestamps: **UTC**. Display: **Europe/Brussels**.

| Name | URL / source | License | Download date | Schema summary | Row count | Use in DataPulse | Limitations | Provenance |
|------|--------------|---------|---------------|----------------|-----------|------------------|-------------|------------|
| EuroTrans synthetic applications | `data/generators/generate.py` | MIT (project) | 2026-12-08 | application_id, dept, owner, criticality, lifecycle, supplier, hosting, annual_cost_eur, renewal | 150 | Portfolio, cost, renewals | Fictional; not real enterprise data | `synthetic-eurotrans-fictional` |
| EuroTrans synthetic licenses | same | MIT (project) | 2026-12-08 | capacity vs assignments, last_activity_at, unit_cost_eur, status | capacity=150; assignments≈variable | License utilization & optimization candidates | Savings are conditional, not guaranteed | `synthetic-eurotrans-fictional` |
| EuroTrans synthetic incidents | same | MIT (project) | 2026-12-08 | incident_id, app, category, priority, created/resolved, SLA | 2500 | SLA, MTTR, IT ops | Synthetic workload only | `synthetic-eurotrans-fictional` |
| EuroTrans synthetic suppliers/contracts | same | MIT (project) | 2026-12-08 | supplier + contract value/dates | 8 suppliers; 150 contracts | Renewals, supplier risk | Fictional vendors | `synthetic-eurotrans-fictional` |
| EuroTrans synthetic monitoring | same | MIT (project) | 2026-12-08 | availability, response_time_ms, error_rate | ~sample of apps × 14d | Health signals | Not production APM | `synthetic-eurotrans-fictional` |
| EuroTrans synthetic security risks | same | MIT (project) | 2026-12-08 | risk_id, severity, remediation | 180 | CISO views | Not real vulns | `synthetic-eurotrans-fictional` |
| IT Service Ticket Classification | https://www.kaggle.com/datasets/adisongoh/it-service-ticket-classification-dataset | *pending verify after download* | *pending* | ticket text/categories (verify on download) | *pending* | Incident taxonomy enrichment | Must verify license; may need mapping to synthetic apps | Kaggle — not downloaded yet |
| AI4I 2020 Predictive Maintenance | UCI https://archive.ics.uci.edu/dataset/601/ai4i · DOI https://doi.org/10.24432/C5HS5C · Kaggle mirror https://www.kaggle.com/datasets/stephanmatzka/predictive-maintenance-dataset-ai4i-2020 | UCI dataset citation / open research use (confirm current UCI license text locally); citation: Matzka, S. (2020) | 2026-12-08 | UDI, Product ID, Type, Air/Process temperature [K], Rotational speed [rpm], Torque [Nm], Tool wear [min], Machine failure, TWF, HDF, PWF, OSF, RNF | 10,000 × 14 | Predictive maintenance benchmark (exclude failure-mode columns from features to prevent leakage) | **Synthetic industrial benchmark — not railway/safety-critical EuroTrans assets** | Downloaded from UCI zip to `data/raw/ai4i/` (gitignored). SHA256(zip)=`F601F14294BCF190F9D720676B7F0AEA46A26CDE9AB8EBC7B4F8174D9D26B252`. Kaggle CLI download still optional once `kaggle.json` is configured. |
| UNSW-NB15 | https://research.unsw.edu.au/projects/unsw-nb15-dataset | Research license — verify before use | *pending* | network flow + attack labels | large | Security analytics enrichment | May use CyberShield mock exports if direct access constrained | Not downloaded yet |

## Download policy

- Prefer official Kaggle CLI with personal account credentials stored **outside Git** (`%USERPROFILE%\.kaggle\kaggle.json`).
- Never commit raw restricted datasets. Store under `data/raw/` (gitignored).
- Record license, download date, row count, and checksum after each genuine download.
- If a field required by Gold KPIs is missing, add a **clearly labeled** synthetic support table; do not pretend public datasets describe EuroTrans operations.

## Generator command

```bash
python -m data.generators.generate --seed 360 --output data/samples
```
