# Analysis Plan

## Objective

Build a reproducible growth analytics quality workbench that validates multi-source GA4, GTM, CRM, ads, order, and KPI definition data; sizes revenue leakage exposure; and produces executive-ready recommendations.

## Scope

The workbench covers:

- source-style synthetic data generation;
- tracking validation pass, warning, and failure rates;
- CRM and order attribution coverage;
- GA4 versus CRM revenue reconciliation;
- paid campaign ROAS target attainment;
- KPI definition and lineage readiness;
- rendered evidence images and executive findings.

## Method

1. Generate deterministic synthetic source tables using `scripts/build_growth_quality_workbench.py`.
2. Create validation scorecards from GTM event-quality checks.
3. Estimate revenue leakage by combining CRM/GA4 discrepancy, order tracking gaps, duplicate-purchase exposure, and consent/event-loss pressure.
4. Build a KPI backlog score from definition gaps, lineage gaps, ownership, stale review dates, and Excel lookup usage.
5. Reconcile ad platform performance against CRM-matched revenue to calculate ROAS gaps.
6. Render evidence images for the most important source risk, leakage, KPI backlog, and channel-efficiency findings.
7. Translate findings into recommended analyst actions and caveats.

## EDA Coverage Checklist

- Row counts and table coverage across all source-style CSVs.
- Distribution of validation statuses by source platform and check type.
- Client-level revenue leakage ranking and outlier review.
- KPI definition, lineage, ownership, and staleness coverage.
- Paid channel and campaign performance against target ROAS.
- Order tracking and CRM match rates.
- Caveat review for synthetic data and non-production assumptions.

## Expected Outputs

- `analysis/outputs/source_validation_scorecard.csv`
- `analysis/outputs/revenue_leakage_estimates.csv`
- `analysis/outputs/kpi_quality_backlog.csv`
- `analysis/outputs/channel_efficiency_summary.csv`
- `analysis/outputs/tracking_gap_samples.csv`
- `analysis/outputs/summary_metrics.json`
- `docs/images/tracking_validation_risk.png`
- `docs/images/revenue_leakage_by_client.png`
- `docs/images/kpi_quality_backlog.png`
- `docs/images/channel_roas_gap.png`

## Success Criteria

The artifact is successful if a reviewer can inspect the source tables, rerun the pipeline, understand the validation logic, see the generated evidence, and explain which fixes should be prioritized first.
