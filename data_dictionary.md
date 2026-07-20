# Data Dictionary

The dataset is deterministic synthetic data. It models source exports and governance records that could exist in a growth analytics consulting workflow.

## `data/client_accounts.csv`

- `client_id`: Synthetic client identifier.
- `client_name`: Synthetic client label.
- `industry`: Client industry segment.
- `service_package`: Analytics service package.
- `account_owner`: Internal owner for the client relationship.
- `primary_bi_tool`: BI or reporting tool used most often.
- `monthly_revenue_baseline`: Synthetic monthly revenue baseline used for exposure sizing.
- `tracking_maturity_score`: Generated score from 0 to 1 representing source and tracking maturity.
- `go_live_date`: Synthetic analytics go-live date.

## `data/ga4_sessions.csv`

- `ga4_row_id`: Row identifier.
- `client_id`: Client foreign key.
- `event_date`: GA4-style event date.
- `channel_group`: Acquisition channel grouping.
- `device_category`: Device category.
- `sessions`: Session count.
- `engaged_sessions`: Engaged session count.
- `purchase_events`: Purchase conversion events.
- `lead_submit_events`: Lead submission events.
- `consent_mode_drop_pct`: Estimated consent-mode measurement drop.
- `estimated_event_loss_pct`: Estimated event-loss pressure from tracking gaps.

## `data/gtm_event_quality.csv`

- `check_id`: Validation check identifier.
- `client_id`: Client foreign key.
- `event_date`: Check date.
- `event_name`: Event under validation.
- `check_type`: Validation category.
- `source_platform`: Source or platform being checked.
- `check_status`: `pass`, `warn`, or `fail`.
- `affected_events`: Synthetic event volume affected by the result.
- `root_cause`: Generated root-cause category.

## `data/ad_spend_weekly.csv`

- `ad_row_id`: Ad spend row identifier.
- `client_id`: Client foreign key.
- `week_start`: Reporting week start.
- `platform`: Advertising platform.
- `campaign_type`: Campaign grouping.
- `spend`: Weekly spend.
- `clicks`: Weekly clicks.
- `ga4_attributed_revenue`: Revenue attributed in GA4-style reporting.
- `crm_matched_revenue`: Revenue reconciled through CRM matching.
- `target_roas`: Synthetic target return on ad spend.

## `data/crm_opportunities.csv`

- `opportunity_id`: CRM opportunity identifier.
- `client_id`: Client foreign key.
- `created_date`: Opportunity creation date.
- `lead_source`: Source recorded in CRM.
- `stage`: Funnel stage.
- `amount`: Opportunity amount.
- `has_ga_client_id`: Whether a GA client ID exists for attribution matching.
- `has_gclid_or_fbclid`: Whether paid click IDs exist.
- `expected_close_days`: Expected close timing.
- `last_touched_by_ops`: Last operational review date.

## `data/product_orders.csv`

- `order_id`: Product order identifier.
- `client_id`: Client foreign key.
- `order_date`: Order date.
- `gross_revenue`: Gross order revenue.
- `refund_amount`: Refund amount.
- `tracked_in_ga4`: Whether the order appeared in GA4 tracking.
- `matched_to_crm`: Whether the order matched CRM records.
- `duplicate_purchase_flag`: Whether duplicate conversion pressure is present.
- `payment_status`: Payment status.

## `data/kpi_definition_registry.csv`

- `kpi_id`: KPI registry row identifier.
- `client_id`: Client foreign key.
- `kpi_name`: KPI name.
- `definition_state`: KPI definition approval state.
- `lineage_state`: KPI lineage mapping state.
- `refresh_cadence`: Expected KPI refresh cadence.
- `owner_confirmed`: Whether a KPI owner is confirmed.
- `last_reviewed_days`: Days since KPI review.
- `uses_excel_lookup`: Whether a spreadsheet lookup remains in the reporting path.

## Generated Output Files

- `analysis/outputs/source_validation_scorecard.csv`: Validation risk score by source platform and check type.
- `analysis/outputs/revenue_leakage_estimates.csv`: Client-level revenue leakage estimate and priority score.
- `analysis/outputs/kpi_quality_backlog.csv`: KPI definition, lineage, ownership, staleness, and spreadsheet risk backlog.
- `analysis/outputs/channel_efficiency_summary.csv`: Platform and campaign ROAS gap summary.
- `analysis/outputs/tracking_gap_samples.csv`: Sample failed or warning validation records for inspection.
- `analysis/outputs/summary_metrics.json`: Topline metrics used in README and findings.
