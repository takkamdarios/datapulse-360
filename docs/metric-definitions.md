# Metric Definitions — DataPulse 360

Business figures must come from approved datasets/tools. AI may explain but must not invent values.

| Metric | Definition | Notes |
|--------|------------|-------|
| Total Applications | Count of distinct `application_id` | Synthetic inventory = 150 |
| Total Annual Application Cost | Sum of `annual_cost_eur` | EUR |
| Purchased Licenses | Sum of `purchased_seats` in license capacity | Capacity ≠ assignments |
| Assigned Licenses | Count of license assignments | |
| Active Licenses | Assignments with recent activity (`status=active`) | Threshold: activity < 60 days in generator |
| Inactive License Candidates | Assignments with `status=inactive_candidate` | Review required |
| License Utilization Rate | Assigned / Purchased | Guard zero purchased |
| Potential Annual License Savings | Inactive candidates × unit cost | **Conditional**, not guaranteed |
| Total / Resolved / Open Incidents | Counts by `status` | Open have null `resolved_at` |
| MTTR | Avg(resolved_at − created_at) for resolved | Hours; exclude open |
| SLA Compliance Rate | Share of resolved incidents within `sla_target_hours` | |
| Critical Security Risks | Count where severity=`critical` and not mitigated | |
| Upcoming Contract Renewals | Contracts with renewal within N days | Default N=90 |
| Model Flagged Equipment | AI4I predictions above review threshold | Label as benchmark, not safety-critical |

DAX formulas and SQL/Python cross-checks will be added with Power BI work (Objectives 6–7).
