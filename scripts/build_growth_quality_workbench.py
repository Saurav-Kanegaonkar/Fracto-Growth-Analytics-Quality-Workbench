from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "analysis" / "outputs"
IMAGES = ROOT / "docs" / "images"


def ensure_dirs() -> None:
    for folder in [DATA, OUTPUTS, IMAGES]:
        folder.mkdir(parents=True, exist_ok=True)


def weighted_choice(rng: np.random.Generator, choices: list[str], weights: list[float]) -> str:
    return str(rng.choice(choices, p=np.array(weights) / np.sum(weights)))


def build_clients(rng: np.random.Generator) -> pd.DataFrame:
    industries = ["E-commerce", "B2B SaaS", "Healthcare Services", "Local Services", "Education", "Fintech"]
    packages = ["Analytics Foundation", "Growth Optimization", "Managed Performance"]
    records = []
    for idx in range(1, 37):
        package = weighted_choice(rng, packages, [0.34, 0.44, 0.22])
        maturity = {
            "Analytics Foundation": rng.normal(0.54, 0.12),
            "Growth Optimization": rng.normal(0.66, 0.10),
            "Managed Performance": rng.normal(0.76, 0.09),
        }[package]
        monthly_revenue = {
            "Analytics Foundation": rng.normal(54000, 13000),
            "Growth Optimization": rng.normal(112000, 26000),
            "Managed Performance": rng.normal(205000, 46000),
        }[package]
        records.append(
            {
                "client_id": f"FRC{idx:03d}",
                "client_name": f"Client {idx:03d}",
                "industry": weighted_choice(rng, industries, [0.30, 0.22, 0.12, 0.14, 0.10, 0.12]),
                "service_package": package,
                "account_owner": weighted_choice(rng, ["Avery", "Blake", "Casey", "Devon", "Emerson", "Finley"], [0.17, 0.18, 0.16, 0.18, 0.16, 0.15]),
                "primary_bi_tool": weighted_choice(rng, ["Looker Studio", "Power BI", "Tableau", "Excel Workbook"], [0.34, 0.30, 0.20, 0.16]),
                "monthly_revenue_baseline": round(float(max(22000, monthly_revenue)), 2),
                "tracking_maturity_score": round(float(np.clip(maturity, 0.25, 0.96)), 3),
                "go_live_date": str(pd.Timestamp("2024-01-01") + pd.Timedelta(days=int(rng.integers(0, 760)))),
            }
        )
    return pd.DataFrame(records)


def build_ga4_sessions(rng: np.random.Generator, clients: pd.DataFrame) -> pd.DataFrame:
    channels = ["Paid Search", "Organic Search", "Paid Social", "Email", "Referral", "Direct"]
    devices = ["desktop", "mobile", "tablet"]
    records = []
    idx = 1
    days = pd.date_range("2026-01-01", periods=90, freq="D")
    for _, client in clients.iterrows():
        maturity = float(client["tracking_maturity_score"])
        for day in rng.choice(days, size=110, replace=True):
            channel = weighted_choice(rng, channels, [0.28, 0.23, 0.18, 0.11, 0.08, 0.12])
            sessions = int(max(20, rng.normal(420 if channel.startswith("Paid") else 300, 120)))
            conversion_rate = np.clip(rng.normal(0.026 + maturity * 0.018 + (channel == "Email") * 0.008, 0.011), 0.002, 0.090)
            purchases = int(rng.binomial(sessions, conversion_rate))
            consent_loss = np.clip(rng.normal(0.055 + (1 - maturity) * 0.10 + (channel == "Paid Social") * 0.025, 0.025), 0.0, 0.30)
            event_loss = np.clip(rng.normal(0.035 + (1 - maturity) * 0.09, 0.025), 0.0, 0.26)
            records.append(
                {
                    "ga4_row_id": f"GA4{idx:05d}",
                    "client_id": client["client_id"],
                    "event_date": str(pd.Timestamp(day).date()),
                    "channel_group": channel,
                    "device_category": weighted_choice(rng, devices, [0.42, 0.51, 0.07]),
                    "sessions": sessions,
                    "engaged_sessions": int(sessions * np.clip(rng.normal(0.58 + maturity * 0.10, 0.06), 0.30, 0.86)),
                    "purchase_events": purchases,
                    "lead_submit_events": int(rng.binomial(sessions, np.clip(conversion_rate * 1.9, 0.004, 0.14))),
                    "consent_mode_drop_pct": round(float(consent_loss), 4),
                    "estimated_event_loss_pct": round(float(event_loss), 4),
                }
            )
            idx += 1
    return pd.DataFrame(records)


def build_gtm_event_quality(rng: np.random.Generator, ga4: pd.DataFrame, clients: pd.DataFrame) -> pd.DataFrame:
    event_names = ["page_view", "lead_submit", "purchase", "begin_checkout", "add_to_cart", "qualified_call"]
    check_types = ["tag_fires", "required_params", "dedupe_key", "crm_match", "order_match", "server_side_match"]
    maturity = clients.set_index("client_id")["tracking_maturity_score"].to_dict()
    records = []
    idx = 1
    sample = ga4.sample(n=2400, random_state=10)
    for _, row in sample.iterrows():
        client_maturity = float(maturity[row["client_id"]])
        for check in rng.choice(check_types, size=2, replace=False):
            event = weighted_choice(rng, event_names, [0.20, 0.18, 0.20, 0.16, 0.15, 0.11])
            fail_prob = np.clip(0.035 + (1 - client_maturity) * 0.17 + (check in {"crm_match", "order_match"}) * 0.055, 0.02, 0.36)
            warn_prob = np.clip(0.08 + (1 - client_maturity) * 0.11, 0.04, 0.28)
            draw = rng.random()
            if draw < fail_prob:
                status = "fail"
            elif draw < fail_prob + warn_prob:
                status = "warn"
            else:
                status = "pass"
            affected = int(max(0, rng.normal(row["purchase_events"] * 8 + row["lead_submit_events"] * 2, 11)))
            records.append(
                {
                    "check_id": f"GTM{idx:05d}",
                    "client_id": row["client_id"],
                    "event_date": row["event_date"],
                    "event_name": event,
                    "check_type": check,
                    "source_platform": weighted_choice(rng, ["GA4", "GTM Web", "GTM Server", "CRM", "Orders"], [0.25, 0.22, 0.18, 0.18, 0.17]),
                    "check_status": status,
                    "affected_events": affected if status != "pass" else int(max(0, affected * 0.08)),
                    "root_cause": weighted_choice(rng, ["missing parameter", "duplicate conversion", "late import", "consent gap", "lookup mismatch", "expected variance"], [0.18, 0.18, 0.16, 0.18, 0.18, 0.12]),
                }
            )
            idx += 1
    return pd.DataFrame(records)


def build_ads_spend(rng: np.random.Generator, clients: pd.DataFrame) -> pd.DataFrame:
    platforms = ["Google Ads", "Meta Ads", "LinkedIn Ads"]
    records = []
    idx = 1
    weeks = pd.date_range("2026-01-05", periods=13, freq="W-MON")
    for _, client in clients.iterrows():
        maturity = float(client["tracking_maturity_score"])
        for platform in platforms:
            for week in weeks:
                spend = max(900, rng.normal(client["monthly_revenue_baseline"] * (0.040 if platform != "LinkedIn Ads" else 0.024), 1800))
                attributed_revenue = max(0, rng.normal(spend * (2.15 + maturity * 1.9 - (platform == "LinkedIn Ads") * 0.55), spend * 0.55))
                crm_revenue = attributed_revenue * np.clip(rng.normal(1.0 + (1 - maturity) * 0.11, 0.13), 0.55, 1.55)
                records.append(
                    {
                        "ad_row_id": f"ADS{idx:05d}",
                        "client_id": client["client_id"],
                        "week_start": str(week.date()),
                        "platform": platform,
                        "campaign_type": weighted_choice(rng, ["Brand", "Nonbrand", "Retargeting", "Lead Gen", "Shopping"], [0.16, 0.26, 0.19, 0.17, 0.22]),
                        "spend": round(float(spend), 2),
                        "clicks": int(max(10, rng.normal(spend / rng.uniform(2.0, 8.5), 55))),
                        "ga4_attributed_revenue": round(float(attributed_revenue), 2),
                        "crm_matched_revenue": round(float(crm_revenue), 2),
                        "target_roas": round(float(rng.uniform(2.6, 4.2)), 2),
                    }
                )
                idx += 1
    return pd.DataFrame(records)


def build_crm_opportunities(rng: np.random.Generator, clients: pd.DataFrame) -> pd.DataFrame:
    stages = ["new", "qualified", "proposal", "won", "lost"]
    sources = ["Paid Search", "Organic Search", "Paid Social", "Email", "Referral", "Direct"]
    records = []
    idx = 1
    for _, client in clients.iterrows():
        count = int(rng.integers(35, 72))
        maturity = float(client["tracking_maturity_score"])
        for _ in range(count):
            created = pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(rng.integers(0, 90)))
            amount = max(400, rng.lognormal(mean=np.log(client["monthly_revenue_baseline"] / 95), sigma=0.60))
            stage = weighted_choice(rng, stages, [0.19, 0.26, 0.18, 0.22, 0.15])
            records.append(
                {
                    "opportunity_id": f"OPP{idx:05d}",
                    "client_id": client["client_id"],
                    "created_date": str(created.date()),
                    "lead_source": weighted_choice(rng, sources, [0.27, 0.20, 0.18, 0.12, 0.10, 0.13]),
                    "stage": stage,
                    "amount": round(float(amount), 2),
                    "has_ga_client_id": bool(rng.random() < (0.55 + maturity * 0.35)),
                    "has_gclid_or_fbclid": bool(rng.random() < (0.50 + maturity * 0.30)),
                    "expected_close_days": int(max(3, rng.normal(24 + (stage in {"proposal", "won"}) * 12, 9))),
                    "last_touched_by_ops": str(created.date() + pd.Timedelta(days=int(rng.integers(0, 28)))),
                }
            )
            idx += 1
    return pd.DataFrame(records)


def build_orders(rng: np.random.Generator, clients: pd.DataFrame) -> pd.DataFrame:
    records = []
    idx = 1
    for _, client in clients.iterrows():
        maturity = float(client["tracking_maturity_score"])
        count = int(rng.integers(70, 140))
        for _ in range(count):
            order_date = pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(rng.integers(0, 90)))
            gross = max(25, rng.lognormal(mean=np.log(client["monthly_revenue_baseline"] / 360), sigma=0.58))
            refund_prob = np.clip(0.035 + (1 - maturity) * 0.035, 0.01, 0.14)
            tracked = bool(rng.random() < (0.70 + maturity * 0.22))
            records.append(
                {
                    "order_id": f"ORD{idx:05d}",
                    "client_id": client["client_id"],
                    "order_date": str(order_date.date()),
                    "gross_revenue": round(float(gross), 2),
                    "refund_amount": round(float(gross * rng.uniform(0.20, 1.0)), 2) if rng.random() < refund_prob else 0.0,
                    "tracked_in_ga4": tracked,
                    "matched_to_crm": bool(rng.random() < (0.62 + maturity * 0.25)),
                    "duplicate_purchase_flag": bool(rng.random() < np.clip(0.018 + (1 - maturity) * 0.045, 0.005, 0.10)),
                    "payment_status": weighted_choice(rng, ["paid", "pending", "failed", "refunded"], [0.83, 0.06, 0.06, 0.05]),
                }
            )
            idx += 1
    return pd.DataFrame(records)


def build_kpi_registry(rng: np.random.Generator, clients: pd.DataFrame) -> pd.DataFrame:
    kpis = ["Sessions", "Lead Submit Rate", "Purchase Conversion Rate", "ROAS", "CAC", "Revenue", "Refund Rate", "Qualified Pipeline", "Order Match Rate", "Dashboard Refresh SLA"]
    records = []
    idx = 1
    for _, client in clients.iterrows():
        maturity = float(client["tracking_maturity_score"])
        for kpi in kpis:
            records.append(
                {
                    "kpi_id": f"KPI{idx:04d}",
                    "client_id": client["client_id"],
                    "kpi_name": kpi,
                    "definition_state": weighted_choice(rng, ["approved", "draft", "conflicting", "missing"], [0.42 + maturity * 0.28, 0.22, 0.18 - maturity * 0.08, 0.18 - maturity * 0.10]),
                    "lineage_state": weighted_choice(rng, ["mapped", "partial", "unknown"], [0.50 + maturity * 0.25, 0.31, 0.19 - maturity * 0.10]),
                    "refresh_cadence": weighted_choice(rng, ["daily", "weekly", "monthly"], [0.58, 0.28, 0.14]),
                    "owner_confirmed": bool(rng.random() < (0.58 + maturity * 0.32)),
                    "last_reviewed_days": int(rng.integers(3, 220)),
                    "uses_excel_lookup": bool(rng.random() < 0.24),
                }
            )
            idx += 1
    return pd.DataFrame(records)


def write_sources(tables: dict[str, pd.DataFrame]) -> None:
    for name, frame in tables.items():
        frame.to_csv(DATA / f"{name}.csv", index=False)


def analyze(tables: dict[str, pd.DataFrame]) -> dict[str, float | int | str]:
    clients = tables["client_accounts"]
    ga4 = tables["ga4_sessions"]
    gtm = tables["gtm_event_quality"]
    ads = tables["ad_spend_weekly"]
    crm = tables["crm_opportunities"]
    orders = tables["product_orders"]
    kpis = tables["kpi_definition_registry"]

    client_maturity = clients.set_index("client_id")["tracking_maturity_score"]

    quality = (
        gtm.assign(exception=lambda d: d["check_status"].isin(["fail", "warn"]), failed=lambda d: d["check_status"].eq("fail"))
        .groupby(["source_platform", "check_type"], as_index=False)
        .agg(checks=("check_id", "count"), fail_rate=("failed", "mean"), exception_rate=("exception", "mean"), affected_events=("affected_events", "sum"))
    )
    quality["risk_score"] = (quality["fail_rate"] * 62 + quality["exception_rate"] * 28 + np.log1p(quality["affected_events"]) * 2.2).round(2)
    quality = quality.sort_values("risk_score", ascending=False)
    quality.to_csv(OUTPUTS / "source_validation_scorecard.csv", index=False)

    ads_client = ads.groupby("client_id", as_index=False).agg(spend=("spend", "sum"), ga4_revenue=("ga4_attributed_revenue", "sum"), crm_revenue=("crm_matched_revenue", "sum"), target_roas=("target_roas", "mean"))
    order_client = orders.groupby("client_id", as_index=False).agg(order_revenue=("gross_revenue", "sum"), refunds=("refund_amount", "sum"), tracked_orders=("tracked_in_ga4", "mean"), duplicate_rate=("duplicate_purchase_flag", "mean"), match_rate=("matched_to_crm", "mean"))
    crm_client = crm.groupby("client_id", as_index=False).agg(open_pipeline=("amount", lambda s: float(s[crm.loc[s.index, "stage"].isin(["qualified", "proposal"])].sum())), won_pipeline=("amount", lambda s: float(s[crm.loc[s.index, "stage"].eq("won")].sum())), crm_rows=("opportunity_id", "count"), attribution_coverage=("has_ga_client_id", "mean"))
    ga4_client = ga4.groupby("client_id", as_index=False).agg(ga4_sessions=("sessions", "sum"), ga4_purchases=("purchase_events", "sum"), event_loss_pct=("estimated_event_loss_pct", "mean"), consent_drop_pct=("consent_mode_drop_pct", "mean"))
    leakage = clients[["client_id", "client_name", "industry", "service_package", "primary_bi_tool", "monthly_revenue_baseline"]].merge(ads_client, on="client_id").merge(order_client, on="client_id").merge(crm_client, on="client_id").merge(ga4_client, on="client_id")
    leakage["roas_actual"] = leakage["crm_revenue"] / leakage["spend"]
    leakage["revenue_discrepancy"] = (leakage["crm_revenue"] - leakage["ga4_revenue"]).abs()
    leakage["order_tracking_gap_value"] = leakage["order_revenue"] * (1 - leakage["tracked_orders"])
    leakage["duplicate_purchase_exposure"] = leakage["order_revenue"] * leakage["duplicate_rate"]
    leakage["consent_event_loss_value"] = leakage["order_revenue"] * (leakage["event_loss_pct"] + leakage["consent_drop_pct"]) * 0.38
    leakage["estimated_revenue_leakage"] = leakage[["revenue_discrepancy", "order_tracking_gap_value", "duplicate_purchase_exposure", "consent_event_loss_value"]].sum(axis=1)
    leakage["priority_score"] = (np.log1p(leakage["estimated_revenue_leakage"]) * 8 + (1 - leakage["tracked_orders"]) * 24 + (1 - leakage["match_rate"]) * 18 + leakage["duplicate_rate"] * 110).round(2)
    leakage = leakage.sort_values("priority_score", ascending=False)
    leakage.to_csv(OUTPUTS / "revenue_leakage_estimates.csv", index=False)

    kpi_backlog = kpis.assign(
        definition_gap=lambda d: ~d["definition_state"].eq("approved"),
        lineage_gap=lambda d: ~d["lineage_state"].eq("mapped"),
        stale=lambda d: d["last_reviewed_days"] > 90,
    )
    backlog = (
        kpi_backlog.groupby(["client_id", "kpi_name"], as_index=False)
        .agg(definition_gap=("definition_gap", "max"), lineage_gap=("lineage_gap", "max"), owner_confirmed=("owner_confirmed", "min"), stale=("stale", "max"), uses_excel_lookup=("uses_excel_lookup", "max"), last_reviewed_days=("last_reviewed_days", "max"))
        .merge(clients[["client_id", "client_name", "service_package", "primary_bi_tool"]], on="client_id")
    )
    backlog["backlog_score"] = (
        backlog["definition_gap"].astype(int) * 28
        + backlog["lineage_gap"].astype(int) * 24
        + (~backlog["owner_confirmed"]).astype(int) * 18
        + backlog["stale"].astype(int) * 16
        + backlog["uses_excel_lookup"].astype(int) * 8
        + np.clip(backlog["last_reviewed_days"] / 18, 0, 10)
    ).round(2)
    backlog = backlog.sort_values("backlog_score", ascending=False)
    backlog.to_csv(OUTPUTS / "kpi_quality_backlog.csv", index=False)

    channel = ads.merge(clients[["client_id", "industry"]], on="client_id")
    channel_summary = channel.groupby(["platform", "campaign_type"], as_index=False).agg(spend=("spend", "sum"), ga4_revenue=("ga4_attributed_revenue", "sum"), crm_revenue=("crm_matched_revenue", "sum"), target_roas=("target_roas", "mean"), clicks=("clicks", "sum"))
    channel_summary["actual_roas"] = channel_summary["crm_revenue"] / channel_summary["spend"]
    channel_summary["roas_gap_to_target"] = channel_summary["actual_roas"] - channel_summary["target_roas"]
    channel_summary["cpc"] = channel_summary["spend"] / channel_summary["clicks"]
    channel_summary = channel_summary.sort_values("roas_gap_to_target")
    channel_summary.to_csv(OUTPUTS / "channel_efficiency_summary.csv", index=False)

    exception_samples = gtm.loc[gtm["check_status"].isin(["fail", "warn"])].merge(clients[["client_id", "client_name", "service_package", "tracking_maturity_score"]], on="client_id")
    exception_samples = exception_samples.sort_values(["check_status", "affected_events"], ascending=[True, False]).head(150)
    exception_samples.to_csv(OUTPUTS / "tracking_gap_samples.csv", index=False)

    total_rows = sum(len(frame) for frame in tables.values())
    fail_rate = float((gtm["check_status"] == "fail").mean())
    warning_rate = float((gtm["check_status"] == "warn").mean())
    trusted_tracking_coverage = float(1 - ((gtm["check_status"] == "fail").mean() * 0.62 + (gtm["check_status"] == "warn").mean() * 0.20))
    kpi_gap_rate = float(((kpis["definition_state"] != "approved") | (kpis["lineage_state"] != "mapped")).mean())
    order_match_rate = float(orders["matched_to_crm"].mean())
    ga4_order_tracking_rate = float(orders["tracked_in_ga4"].mean())

    summary = {
        "total_source_rows": int(total_rows),
        "client_count": int(len(clients)),
        "ga4_session_rows": int(len(ga4)),
        "gtm_check_rows": int(len(gtm)),
        "crm_opportunity_rows": int(len(crm)),
        "ad_spend_rows": int(len(ads)),
        "product_order_rows": int(len(orders)),
        "kpi_registry_rows": int(len(kpis)),
        "gtm_fail_rate": round(fail_rate, 4),
        "gtm_warning_rate": round(warning_rate, 4),
        "trusted_tracking_coverage": round(trusted_tracking_coverage, 4),
        "kpi_gap_rate": round(kpi_gap_rate, 4),
        "order_match_rate": round(order_match_rate, 4),
        "ga4_order_tracking_rate": round(ga4_order_tracking_rate, 4),
        "estimated_revenue_leakage": round(float(leakage["estimated_revenue_leakage"].sum()), 2),
        "top_leakage_client": str(leakage.iloc[0]["client_id"]),
        "top_leakage_value": round(float(leakage.iloc[0]["estimated_revenue_leakage"]), 2),
        "highest_risk_source_check": f"{quality.iloc[0]['source_platform']} {quality.iloc[0]['check_type']}",
        "highest_risk_fail_rate": round(float(quality.iloc[0]["fail_rate"]), 4),
        "worst_channel": f"{channel_summary.iloc[0]['platform']} - {channel_summary.iloc[0]['campaign_type']}",
        "worst_channel_roas_gap": round(float(channel_summary.iloc[0]["roas_gap_to_target"]), 2),
        "kpi_backlog_items": int((backlog["backlog_score"] >= 50).sum()),
    }
    (OUTPUTS / "summary_metrics.json").write_text(json.dumps(summary, indent=2) + "\n")
    render_images(quality, leakage, backlog, channel_summary, summary)
    return summary


def render_images(quality: pd.DataFrame, leakage: pd.DataFrame, backlog: pd.DataFrame, channel: pd.DataFrame, summary: dict[str, float | int | str]) -> None:
    plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "font.size": 10})

    top_quality = quality.head(10).copy()
    top_quality["label"] = top_quality["source_platform"] + "\n" + top_quality["check_type"]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bars = ax.bar(top_quality["label"], top_quality["risk_score"], color="#2f6f73")
    ax.set_title("Highest-Risk Tracking Validation Checks")
    ax.set_ylabel("Risk score")
    ax.tick_params(axis="x", rotation=35)
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
    ax.text(0.01, -0.24, "Risk score combines fail rate, warn rate, and affected synthetic events.", transform=ax.transAxes, fontsize=9)
    fig.tight_layout()
    fig.savefig(IMAGES / "tracking_validation_risk.png", dpi=170)
    plt.close(fig)

    top_leakage = leakage.head(12).sort_values("estimated_revenue_leakage")
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.barh(top_leakage["client_id"], top_leakage["estimated_revenue_leakage"], color="#9a5b2f")
    ax.set_title("Estimated Revenue Leakage by Client")
    ax.set_xlabel("Synthetic dollars")
    ax.xaxis.set_major_formatter(lambda x, pos: f"${x/1000:.0f}k")
    ax.text(0.01, -0.16, "Leakage estimate includes CRM/GA4 discrepancy, order tracking gaps, duplicate purchase pressure, and consent/event loss.", transform=ax.transAxes, fontsize=9)
    fig.tight_layout()
    fig.savefig(IMAGES / "revenue_leakage_by_client.png", dpi=170)
    plt.close(fig)

    top_backlog = backlog.head(14).copy()
    top_backlog["label"] = top_backlog["client_id"] + " " + top_backlog["kpi_name"]
    fig, ax = plt.subplots(figsize=(10.5, 6.0))
    colors = np.where(top_backlog["definition_gap"], "#6c5ce7", "#4682b4")
    ax.barh(top_backlog["label"][::-1], top_backlog["backlog_score"][::-1], color=colors[::-1])
    ax.set_title("KPI Definition and Lineage Backlog")
    ax.set_xlabel("Backlog score")
    ax.text(0.01, -0.14, "Purple bars include unapproved, missing, or conflicting KPI definitions.", transform=ax.transAxes, fontsize=9)
    fig.tight_layout()
    fig.savefig(IMAGES / "kpi_quality_backlog.png", dpi=170)
    plt.close(fig)

    channel_plot = channel.copy()
    channel_plot["label"] = channel_plot["platform"] + "\n" + channel_plot["campaign_type"]
    channel_plot = channel_plot.sort_values("roas_gap_to_target").head(12)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bar_colors = ["#b44d4d" if value < 0 else "#3f7d5f" for value in channel_plot["roas_gap_to_target"]]
    ax.bar(channel_plot["label"], channel_plot["roas_gap_to_target"], color=bar_colors)
    ax.axhline(0, color="#222222", linewidth=0.8)
    ax.set_title("ROAS Gap to Target by Platform and Campaign Type")
    ax.set_ylabel("Actual ROAS minus target ROAS")
    ax.tick_params(axis="x", rotation=35)
    ax.text(0.01, -0.22, f"Worst gap: {summary['worst_channel']} ({summary['worst_channel_roas_gap']} ROAS points below target).", transform=ax.transAxes, fontsize=9)
    fig.tight_layout()
    fig.savefig(IMAGES / "channel_roas_gap.png", dpi=170)
    plt.close(fig)


def main() -> None:
    ensure_dirs()
    rng = np.random.default_rng(20260720)
    clients = build_clients(rng)
    ga4 = build_ga4_sessions(rng, clients)
    gtm = build_gtm_event_quality(rng, ga4, clients)
    ads = build_ads_spend(rng, clients)
    crm = build_crm_opportunities(rng, clients)
    orders = build_orders(rng, clients)
    kpis = build_kpi_registry(rng, clients)
    tables = {
        "client_accounts": clients,
        "ga4_sessions": ga4,
        "gtm_event_quality": gtm,
        "ad_spend_weekly": ads,
        "crm_opportunities": crm,
        "product_orders": orders,
        "kpi_definition_registry": kpis,
    }
    write_sources(tables)
    summary = analyze(tables)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
