-- Fracto Growth Analytics Quality Workbench
-- SQL-style validation checks for GA4, GTM, CRM, ads, KPI, and order-source QA.

-- 1. Tag and event validation fail rate by platform and check type.
SELECT
  source_platform,
  check_type,
  COUNT(*) AS checks,
  AVG(CASE WHEN check_status = 'fail' THEN 1.0 ELSE 0.0 END) AS fail_rate,
  AVG(CASE WHEN check_status IN ('fail', 'warn') THEN 1.0 ELSE 0.0 END) AS exception_rate,
  SUM(affected_events) AS affected_events
FROM gtm_event_quality
GROUP BY source_platform, check_type
ORDER BY fail_rate DESC, affected_events DESC;

-- 2. CRM attribution coverage for opportunities.
SELECT
  client_id,
  COUNT(*) AS opportunities,
  AVG(CASE WHEN has_ga_client_id THEN 1.0 ELSE 0.0 END) AS ga_client_id_coverage,
  AVG(CASE WHEN has_gclid_or_fbclid THEN 1.0 ELSE 0.0 END) AS paid_click_id_coverage
FROM crm_opportunities
GROUP BY client_id
HAVING ga_client_id_coverage < 0.80 OR paid_click_id_coverage < 0.75
ORDER BY ga_client_id_coverage ASC;

-- 3. Revenue discrepancy between ad-platform reporting and CRM matched revenue.
SELECT
  client_id,
  platform,
  SUM(spend) AS spend,
  SUM(ga4_attributed_revenue) AS ga4_revenue,
  SUM(crm_matched_revenue) AS crm_revenue,
  ABS(SUM(crm_matched_revenue) - SUM(ga4_attributed_revenue)) AS revenue_discrepancy,
  SUM(crm_matched_revenue) / NULLIF(SUM(spend), 0) AS actual_roas
FROM ad_spend_weekly
GROUP BY client_id, platform
HAVING revenue_discrepancy > 10000
ORDER BY revenue_discrepancy DESC;

-- 4. Product/order tracking leakage.
SELECT
  client_id,
  COUNT(*) AS orders,
  AVG(CASE WHEN tracked_in_ga4 THEN 1.0 ELSE 0.0 END) AS ga4_order_tracking_rate,
  AVG(CASE WHEN matched_to_crm THEN 1.0 ELSE 0.0 END) AS crm_order_match_rate,
  AVG(CASE WHEN duplicate_purchase_flag THEN 1.0 ELSE 0.0 END) AS duplicate_purchase_rate,
  SUM(gross_revenue) AS gross_revenue
FROM product_orders
GROUP BY client_id
HAVING ga4_order_tracking_rate < 0.85
   OR crm_order_match_rate < 0.82
   OR duplicate_purchase_rate > 0.05
ORDER BY duplicate_purchase_rate DESC, gross_revenue DESC;

-- 5. KPI definitions that should not feed executive reports until resolved.
SELECT
  client_id,
  kpi_name,
  definition_state,
  lineage_state,
  owner_confirmed,
  last_reviewed_days,
  uses_excel_lookup
FROM kpi_definition_registry
WHERE definition_state <> 'approved'
   OR lineage_state <> 'mapped'
   OR owner_confirmed = FALSE
   OR last_reviewed_days > 90
ORDER BY last_reviewed_days DESC;

-- 6. GA4 event-loss pressure by channel and device.
SELECT
  channel_group,
  device_category,
  SUM(sessions) AS sessions,
  SUM(purchase_events) AS purchase_events,
  AVG(consent_mode_drop_pct) AS avg_consent_drop_pct,
  AVG(estimated_event_loss_pct) AS avg_event_loss_pct
FROM ga4_sessions
GROUP BY channel_group, device_category
ORDER BY avg_event_loss_pct DESC, sessions DESC;
