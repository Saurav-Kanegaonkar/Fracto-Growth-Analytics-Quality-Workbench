# Fracto Growth Analytics Quality Workbench

## Motivation

Growth analytics work becomes expensive when every stakeholder sees a different version of revenue, conversion, or campaign performance. A consulting analyst may be asked to explain a ROAS miss, a CRM attribution gap, a broken GA4 conversion, and a stale executive dashboard in the same week. The useful answer is not just another chart; it is a repeatable quality workflow that connects source validation, KPI definitions, revenue exposure, and next-step recommendations.

This workbench models that operating problem for a digital-first IT services and analytics consulting environment. It shows how an analyst can validate multi-source growth data, size reporting risk, and produce an executive-ready findings pack from reproducible checks.

## What this project is

Fracto Growth Analytics Quality Workbench is a data-backed quality and KPI reporting pack for GA4, GTM, CRM, ads, product order, and KPI definition data. It combines synthetic source-style CSVs, SQL validation checks, Python analysis, generated scorecards, executive findings, and rendered evidence images.

The workbench answers five practical questions:

- Which tracking checks create the most trust risk across GA4, GTM, CRM, and order sources?
- Which clients have the largest estimated revenue leakage from attribution gaps, duplicate events, and order-match issues?
- Which KPI definitions should not feed executive reporting until ownership, lineage, or stale-review issues are resolved?
- Which campaign types are missing ROAS targets after CRM revenue reconciliation?
- What should an analyst prioritize before expanding dashboards or recurring reports?

## Why this problem matters

For an IT services and consulting firm, analytics quality is client trust. If conversion events are duplicated, CRM records do not carry click IDs, or orders do not match back to source reporting, teams can overstate paid performance, miss revenue leakage, or spend stakeholder time reconciling reports instead of making decisions. The project therefore treats validation, KPI documentation, and executive reporting as one workflow.

## Data or evidence used

The project uses deterministic synthetic data because Fracto client GA4, GTM, CRM, advertising, and order-level data is not public. The tables are shaped like source exports an analyst could receive from marketing analytics, product analytics, sales operations, and BI workflows.

Generated source files:

- `data/client_accounts.csv`: 36 client records with industry, service package, BI tool, revenue baseline, owner, and tracking maturity.
- `data/ga4_sessions.csv`: 3,960 GA4-style daily rows with channel, device, sessions, conversions, consent-mode drop, and event-loss estimates.
- `data/gtm_event_quality.csv`: 4,800 validation rows across event names, source platforms, check types, statuses, affected events, and root causes.
- `data/ad_spend_weekly.csv`: 1,404 weekly platform/campaign records with spend, clicks, GA4 revenue, CRM-matched revenue, and target ROAS.
- `data/crm_opportunities.csv`: 1,799 CRM opportunity records with stages, source, amount, click/client-ID coverage, and touch timing.
- `data/product_orders.csv`: 3,947 order records with revenue, refunds, GA4 tracking flags, CRM match flags, duplicate-purchase flags, and payment status.
- `data/kpi_definition_registry.csv`: 360 KPI governance records with definition state, lineage, cadence, ownership, review age, and Excel lookup usage.

The generated dataset contains 16,306 source rows.

## How the project works

1. `scripts/build_growth_quality_workbench.py` creates deterministic synthetic source tables from a fixed seed.
2. The script writes generated analysis outputs to `analysis/outputs/`.
3. `analysis/sql_checks.sql` expresses the core QA logic in SQL-style checks.
4. The script renders evidence images to `docs/images/`.
5. `analysis/executive_findings.md` turns the output files into recommendations and caveats.

## Outputs or views

### Tracking validation risk

![Tracking validation risk](docs/images/tracking_validation_risk.png)

The highest-risk generated validation area is `GTM Web order_match`, with a 22.78% fail rate and 9,828 affected synthetic events. This points to order and conversion reconciliation before leadership-facing growth reporting.

### Revenue leakage by client

![Revenue leakage by client](docs/images/revenue_leakage_by_client.png)

The workbench estimates $940,316.90 in synthetic leakage exposure across the generated client set. `FRC005` ranks first with $60,765.35 in exposure from CRM/GA4 revenue discrepancy, order tracking gaps, duplicate-purchase pressure, and consent/event loss.

### KPI definition and lineage backlog

![KPI quality backlog](docs/images/kpi_quality_backlog.png)

The generated KPI registry shows 68.61% of KPI rows with either a definition or lineage gap. There are 147 high-priority backlog items scoring 50 or higher, led by dashboard refresh SLA, refund rate, ROAS, and CAC definitions.

### Channel ROAS gap

![Channel ROAS gap](docs/images/channel_roas_gap.png)

LinkedIn Ads retargeting has the weakest generated target attainment, landing 0.57 ROAS points below target after CRM revenue reconciliation. This is a reporting and budget-allocation signal, not a claim about any real campaign.

## What the analysis says

The generated workflow is mostly operational, but not yet trustworthy enough for unmanaged executive reporting:

- Trusted tracking coverage is 90.86%, with 10.98% GTM validation failures and 11.69% warnings.
- Product orders match back to CRM 77.88% of the time and appear in GA4 84.95% of the time.
- KPI governance is the largest reporting-readiness gap: 68.61% of KPI rows have a definition or lineage issue.
- The generated leakage estimate is $940,316.90 across 36 clients.
- Paid-channel review should start with campaign types that miss target after CRM revenue reconciliation, not only GA4-reported ROAS.

## Recommendations

Prioritize order-match and CRM-match validation before expanding dashboards. The highest-risk checks are GTM Web order matching and GTM Server CRM matching, both of which directly affect revenue reporting trust.

Create a KPI owner and lineage sprint for high-value executive metrics. The backlog shows 147 high-priority items, so dashboards should not be treated as final until definitions, lineage, owners, and review dates are current.

Use CRM-matched revenue as the paid-performance review source when ROAS decisions change spend. GA4 remains useful for behavior analysis, but budget decisions need reconciled revenue and explicit discrepancy tracking.

Escalate `FRC005`, `FRC032`, and `FRC036` first in the generated queue. They combine larger leakage exposure with lower match/coverage signals, making them better first targets than broad dashboard redesign.

## Repository structure

```text
.
|-- README.md
|-- STATUS.md
|-- project_discovery_brief.md
|-- data/
|-- data_dictionary.md
|-- analysis/
|   |-- analysis_plan.md
|   |-- executive_findings.md
|   |-- sql_checks.sql
|   `-- outputs/
|-- docs/images/
|-- scripts/build_growth_quality_workbench.py
`-- requirements.txt
```

## How to run or inspect

Create an environment with the dependencies in `requirements.txt`, then run:

```bash
python3 scripts/build_growth_quality_workbench.py
```

The command regenerates the source CSVs, generated output CSVs, `analysis/outputs/summary_metrics.json`, and evidence images in `docs/images/`.

To inspect without running code, start with:

- `analysis/executive_findings.md`
- `analysis/outputs/source_validation_scorecard.csv`
- `analysis/outputs/revenue_leakage_estimates.csv`
- `analysis/outputs/kpi_quality_backlog.csv`
- `analysis/outputs/channel_efficiency_summary.csv`
- `analysis/sql_checks.sql`

## Caveats and limitations

This project uses synthetic data and does not claim to represent Fracto Solutions proprietary systems, customers, campaigns, or business performance. The metrics are defensible within the generated dataset only. A real client implementation would require source-system access, stakeholder-approved KPI definitions, warehouse lineage, privacy review, and production monitoring before being used for operational decisions.
