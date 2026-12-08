"""Fixed-seed synthetic enterprise datasets for EuroTrans Group (fictional).

All values are synthetic. Currency is EUR. Event timestamps are UTC.
Display timezone for humans: Europe/Brussels.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DEFAULT_SEED = 360
ORGANIZATION_ID = "eurotrans-group"
PROVENANCE = "synthetic-eurotrans-fictional"

DEPARTMENTS = [
    ("DEP-FIN", "Finance"),
    ("DEP-IT", "Information Technology"),
    ("DEP-OPS", "Operations"),
    ("DEP-HR", "Human Resources"),
    ("DEP-LOG", "Logistics"),
    ("DEP-SEC", "Security"),
    ("DEP-PRO", "Procurement"),
    ("DEP-ENG", "Engineering"),
]

HOSTING = ["saas", "on_prem", "hybrid", "iaas"]
CRITICALITY = ["critical", "high", "medium", "low"]
LIFECYCLE = ["introduction", "growth", "maturity", "decline", "retirement"]
INCIDENT_CATEGORIES = [
    "access",
    "performance",
    "availability",
    "data_quality",
    "security",
    "change_failure",
    "request",
]
PRIORITIES = ["P1", "P2", "P3", "P4"]
LICENSE_TYPES = ["named_user", "concurrent", "subscription", "perpetual"]
SUPPLIER_NAMES = [
    "Nordic Soft AB",
    "Rhein Cloud GmbH",
    "Seine Analytics SAS",
    "Alpine Ops AG",
    "Benelux Systems BV",
    "Iberia Data SL",
    "Baltic Secure OÜ",
    "Danube Stack SRL",
]


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def _utc(ts: datetime) -> str:
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=UTC)
    return ts.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_applications(rng: np.random.Generator, n: int = 150) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    base = datetime(2026, 1, 1, tzinfo=UTC)
    for i in range(1, n + 1):
        dep_id, dep_name = DEPARTMENTS[int(rng.integers(0, len(DEPARTMENTS)))]
        criticality = CRITICALITY[int(rng.choice(len(CRITICALITY), p=[0.12, 0.28, 0.4, 0.2]))]
        lifecycle = LIFECYCLE[int(rng.choice(len(LIFECYCLE), p=[0.08, 0.22, 0.45, 0.15, 0.1]))]
        annual_cost = float(rng.integers(5_000, 450_000))
        renewal = base + timedelta(days=int(rng.integers(10, 400)))
        rows.append(
            {
                "organization_id": ORGANIZATION_ID,
                "application_id": f"APP-{i:04d}",
                "application_name": f"EuroApp {i:04d}",
                "department_id": dep_id,
                "department_name": dep_name,
                "owner_id": f"USR-OWN-{int(rng.integers(1, 301)):04d}",
                "criticality": criticality,
                "lifecycle_status": lifecycle,
                "supplier_id": f"SUP-{int(rng.integers(1, len(SUPPLIER_NAMES) + 1)):03d}",
                "hosting_model": HOSTING[int(rng.integers(0, len(HOSTING)))],
                "annual_cost_eur": annual_cost,
                "renewal_date": renewal.date().isoformat(),
                "provenance": PROVENANCE,
            }
        )
    return pd.DataFrame(rows)


def generate_licenses(
    rng: np.random.Generator, applications: pd.DataFrame, assignments_per_app: tuple[int, int] = (5, 40)
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (purchased_capacity, assignments). Capacity is separate from assignments."""
    capacity_rows: list[dict[str, Any]] = []
    assignment_rows: list[dict[str, Any]] = []
    now = datetime(2026, 12, 1, tzinfo=UTC)

    for _, app in applications.iterrows():
        app_id = app["application_id"]
        purchased = int(rng.integers(20, 220))
        license_type = LICENSE_TYPES[int(rng.integers(0, len(LICENSE_TYPES)))]
        unit_cost = float(rng.integers(80, 1800))
        capacity_rows.append(
            {
                "organization_id": ORGANIZATION_ID,
                "license_capacity_id": f"LICCAP-{app_id[4:]}",
                "application_id": app_id,
                "subscription_type": license_type,
                "purchased_seats": purchased,
                "unit_cost_eur": unit_cost,
                "annual_capacity_cost_eur": round(purchased * unit_cost, 2),
                "status": "active",
                "provenance": PROVENANCE,
            }
        )
        n_assign = int(rng.integers(assignments_per_app[0], min(assignments_per_app[1], purchased) + 1))
        for j in range(1, n_assign + 1):
            last_activity_days = int(rng.integers(0, 180))
            status = "active" if last_activity_days < 60 else "inactive_candidate"
            assignment_rows.append(
                {
                    "organization_id": ORGANIZATION_ID,
                    "license_assignment_id": f"LICASN-{app_id[4:]}-{j:04d}",
                    "application_id": app_id,
                    "license_capacity_id": f"LICCAP-{app_id[4:]}",
                    "user_id": f"USR-{int(rng.integers(1, 3001)):05d}",
                    "assignment_date": (now - timedelta(days=int(rng.integers(30, 700)))).date().isoformat(),
                    "last_activity_at": _utc(now - timedelta(days=last_activity_days)),
                    "subscription_type": license_type,
                    "unit_cost_eur": unit_cost,
                    "status": status,
                    "provenance": PROVENANCE,
                }
            )
    return pd.DataFrame(capacity_rows), pd.DataFrame(assignment_rows)


def generate_incidents(
    rng: np.random.Generator, applications: pd.DataFrame, n: int = 2500
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    start = datetime(2025, 1, 1, tzinfo=UTC)
    for i in range(1, n + 1):
        app = applications.iloc[int(rng.integers(0, len(applications)))]
        created = start + timedelta(days=float(rng.uniform(0, 680)), hours=float(rng.uniform(0, 23)))
        priority = PRIORITIES[int(rng.choice(len(PRIORITIES), p=[0.05, 0.15, 0.4, 0.4]))]
        sla_hours = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}[priority]
        resolved = None
        status = "open"
        if rng.random() < 0.82:
            resolve_hours = float(rng.uniform(0.5, sla_hours * 1.8))
            resolved = created + timedelta(hours=resolve_hours)
            status = "resolved"
        rows.append(
            {
                "organization_id": ORGANIZATION_ID,
                "incident_id": f"INC-{i:06d}",
                "application_id": app["application_id"],
                "category": INCIDENT_CATEGORIES[int(rng.integers(0, len(INCIDENT_CATEGORIES)))],
                "priority": priority,
                "created_at": _utc(created),
                "resolved_at": _utc(resolved) if resolved else None,
                "team": f"TEAM-{int(rng.integers(1, 13)):02d}",
                "status": status,
                "sla_target_hours": sla_hours,
                "provenance": PROVENANCE,
            }
        )
    return pd.DataFrame(rows)


def generate_suppliers_contracts(
    rng: np.random.Generator, applications: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    suppliers = pd.DataFrame(
        [
            {
                "organization_id": ORGANIZATION_ID,
                "supplier_id": f"SUP-{i:03d}",
                "supplier_name": name,
                "country_code": rng.choice(["BE", "DE", "FR", "NL", "SE", "ES", "RO", "EE"]),
                "criticality": CRITICALITY[int(rng.integers(0, len(CRITICALITY)))],
                "provenance": PROVENANCE,
            }
            for i, name in enumerate(SUPPLIER_NAMES, start=1)
        ]
    )
    contracts: list[dict[str, Any]] = []
    base = datetime(2024, 6, 1, tzinfo=UTC)
    for idx, app in applications.iterrows():
        start = base + timedelta(days=int(rng.integers(0, 400)))
        end = start + timedelta(days=int(rng.integers(180, 900)))
        contracts.append(
            {
                "organization_id": ORGANIZATION_ID,
                "contract_id": f"CTR-{int(idx) + 1:04d}",
                "application_id": app["application_id"],
                "supplier_id": app["supplier_id"],
                "contract_value_eur": float(rng.integers(10_000, 800_000)),
                "start_date": start.date().isoformat(),
                "end_date": end.date().isoformat(),
                "renewal_date": end.date().isoformat(),
                "criticality": app["criticality"],
                "provenance": PROVENANCE,
            }
        )
    return suppliers, pd.DataFrame(contracts)


def generate_monitoring(
    rng: np.random.Generator, applications: pd.DataFrame, days: int = 14
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    start = datetime(2026, 11, 17, tzinfo=UTC)
    sample_apps = applications.sample(n=min(40, len(applications)), random_state=int(rng.integers(1, 10_000)))
    for _, app in sample_apps.iterrows():
        for d in range(days):
            for hour in (0, 6, 12, 18):
                ts = start + timedelta(days=d, hours=hour)
                availability = float(np.clip(rng.normal(99.2, 0.8), 92.0, 100.0))
                rows.append(
                    {
                        "organization_id": ORGANIZATION_ID,
                        "application_id": app["application_id"],
                        "observed_at": _utc(ts),
                        "availability_pct": round(availability, 3),
                        "response_time_ms": int(max(40, rng.normal(320, 90))),
                        "error_rate_pct": round(float(max(0.0, rng.normal(0.4, 0.35))), 3),
                        "status": "healthy" if availability >= 99 else "degraded",
                        "provenance": PROVENANCE,
                    }
                )
    return pd.DataFrame(rows)


def generate_security_risks(
    rng: np.random.Generator, applications: pd.DataFrame, n: int = 180
) -> pd.DataFrame:
    severities = ["critical", "high", "medium", "low"]
    rows: list[dict[str, Any]] = []
    base = datetime(2026, 6, 1, tzinfo=UTC)
    for i in range(1, n + 1):
        app = applications.iloc[int(rng.integers(0, len(applications)))]
        rows.append(
            {
                "organization_id": ORGANIZATION_ID,
                "risk_id": f"RISK-{i:04d}",
                "application_id": app["application_id"],
                "severity": severities[int(rng.choice(len(severities), p=[0.08, 0.22, 0.4, 0.3]))],
                "owner_id": f"USR-SEC-{int(rng.integers(1, 41)):03d}",
                "assessment_date": (base + timedelta(days=int(rng.integers(0, 180)))).date().isoformat(),
                "remediation_status": rng.choice(["open", "in_progress", "mitigated", "accepted"]),
                "provenance": PROVENANCE,
            }
        )
    return pd.DataFrame(rows)


def generate_all(seed: int = DEFAULT_SEED, output_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    rng = _rng(seed)
    applications = generate_applications(rng, n=150)
    license_capacity, license_assignments = generate_licenses(rng, applications)
    incidents = generate_incidents(rng, applications, n=2500)
    suppliers, contracts = generate_suppliers_contracts(rng, applications)
    monitoring = generate_monitoring(rng, applications)
    security = generate_security_risks(rng, applications)

    datasets = {
        "applications": applications,
        "license_capacity": license_capacity,
        "license_assignments": license_assignments,
        "incidents": incidents,
        "suppliers": suppliers,
        "contracts": contracts,
        "monitoring": monitoring,
        "security_risks": security,
    }

    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        manifest: dict[str, Any] = {
            "organization_id": ORGANIZATION_ID,
            "seed": seed,
            "generated_at_utc": _utc(datetime.now(UTC)),
            "currency": "EUR",
            "event_timezone": "UTC",
            "display_timezone": "Europe/Brussels",
            "provenance": PROVENANCE,
            "tables": {},
        }
        for name, df in datasets.items():
            path = output_dir / f"{name}.csv"
            df.to_csv(path, index=False)
            manifest["tables"][name] = {"rows": int(len(df)), "path": str(path).replace("\\", "/")}
        (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return datasets


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic EuroTrans datasets")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output", type=Path, default=Path("data/samples"))
    args = parser.parse_args()
    datasets = generate_all(seed=args.seed, output_dir=args.output)
    for name, df in datasets.items():
        print(f"{name}: {len(df)} rows")


if __name__ == "__main__":
    main()
