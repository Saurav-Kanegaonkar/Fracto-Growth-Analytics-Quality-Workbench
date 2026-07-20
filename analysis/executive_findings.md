# Executive Findings

## Summary

The generated workbench contains 16,306 synthetic source rows across client accounts, GA4 sessions, GTM validation checks, CRM opportunities, ad spend, product orders, and KPI definitions. It identifies a growth reporting workflow with reasonable overall tracking coverage but material gaps in order matching, CRM matching, KPI governance, and paid-channel target review.

## Key Findings

### Tracking validation risk is concentrated in order and CRM matching

`GTM Web order_match` is the highest-risk validation check, with a 22.78% fail rate, 33.54% exception rate, and 9,828 affected synthetic events. `GTM Server crm_match` follows with a 20.12% fail rate and 8,667 affected events.

### Estimated leakage exposure is large enough to require a prioritized queue

The generated client set has $940,316.90 in estimated revenue leakage exposure. `FRC005` leads the queue with $60,765.35 in estimated exposure, followed by `FRC032` and `FRC036`.

### KPI governance is the largest reporting-readiness gap

68.61% of KPI records have either a definition or lineage gap. The backlog contains 147 high-priority KPI items with scores of 50 or higher, including dashboard refresh SLA, refund rate, ROAS, CAC, sessions, and lead submit rate definitions.

### CRM-matched revenue changes the paid-performance review

LinkedIn Ads retargeting is 0.57 ROAS points below target after CRM revenue reconciliation. The analysis treats GA4 revenue as useful directional evidence, but CRM-matched revenue is the safer source for budget and client reporting decisions.

## Recommendations

1. Move order-match and CRM-match checks before recurring KPI report publication. These checks affect the same revenue and conversion metrics stakeholders use for budget decisions.
2. Build a two-week KPI governance sprint for high-priority backlog items. Start with KPI rows that combine missing/conflicting definitions, unknown lineage, stale review dates, and no confirmed owner.
3. Review paid performance using a CRM-reconciled ROAS table. Campaign types below target should receive budget or tracking review only after the reconciliation method is agreed.
4. Escalate `FRC005`, `FRC032`, and `FRC036` first because they have the highest generated leakage priority scores.
5. Keep the workbench as a recurring QA pack: rerun the pipeline after source fixes and use the same outputs to measure change in tracking coverage, KPI backlog, order match rate, and ROAS target attainment.

## Caveats

The dataset is synthetic and should not be interpreted as Fracto Solutions performance, client data, or proprietary campaign information. The leakage formula is a prioritization model, not an accounting calculation. A production version would require agreed metric definitions, warehouse lineage, privacy review, and source-system ownership.
