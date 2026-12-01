"""Reproduce the full synthetic case and export honest Python figures."""

import json
import os
import platform
from dataclasses import asdict
from datetime import date
from importlib.metadata import version
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

from delivery_pulse.analysis.pipeline import run_eda
from delivery_pulse.generation import GenerationConfig, generate_dataset
from delivery_pulse.hypotheses.models import HypothesisConfig
from delivery_pulse.hypotheses.pipeline import run_hypotheses
from delivery_pulse.publish import PublishConfig, publish_postgres
from delivery_pulse.publish.config import PostgresConfig
from delivery_pulse.quality import run_quality
from delivery_pulse.recommendations import run_recommendations
from delivery_pulse.recommendations.models import RecommendationConfig
from delivery_pulse.warehouse import BuildConfig, build_warehouse
from delivery_pulse.warehouse.pipeline import get_baseline_metrics

ROOT = Path(os.environ.get("PORTFOLIO_OUTPUT", "portfolio-output")).resolve()
FIGURES = ROOT / "figures"
BLUE, TEAL, ORANGE = "#215B88", "#16817A", "#C97C35"


def save(figure: plt.Figure, name: str) -> None:
    figure.text(
        0.02,
        0.015,
        "Synthetic logistics · 50,000 orders · seed 42 · "
        "Python/Matplotlib · not Metabase",
        fontsize=10,
        color="#526176",
    )
    figure.tight_layout(rect=(0, 0.055, 1, 0.97))
    figure.savefig(FIGURES / name, dpi=150, facecolor="white")
    plt.close(figure)


def figures(eda: object, quality: object, hypotheses: object, database: Path) -> None:
    tables = eda.tables
    monthly, priority = tables["monthly"], tables["priority"]
    months = pd.to_datetime(monthly["calendar_month"]).dt.strftime("%b")
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    axes[0].plot(months, monthly["on_time_delivery_rate"] * 100, marker="o", color=BLUE)
    axes[0].set(
        title="Executive Dashboard", ylabel="On-time / delivered, %", ylim=(0, 100)
    )
    axes[1].bar(
        months, monthly["total_delivery_profit"].astype(float) / 1e6, color=TEAL
    )
    axes[1].set(ylabel="Delivery profit, million RUB", xlabel="Business month, 2024")
    save(fig, "01-executive-dashboard.png")
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    axes[0].bar(
        priority["priority"], priority["on_time_delivery_rate"] * 100, color=BLUE
    )
    axes[0].set(
        title="Delivery Performance", ylabel="On-time / delivered, %", ylim=(0, 100)
    )
    axes[1].bar(priority["priority"], priority["p90_delay_minutes"], color=ORANGE)
    axes[1].set(title="Late deliveries only", ylabel="p90 positive delay, minutes")
    save(fig, "02-delivery-performance.png")
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    axes[0].bar(
        months, monthly["total_delivery_profit"].astype(float) / 1e6, color=TEAL
    )
    axes[0].set(title="Profitability Analysis", ylabel="Delivery profit, million RUB")
    financial = tables["profitability"]
    valid = financial.loc[
        financial["financial_data_complete"], "delivery_profit"
    ].astype(float)
    axes[1].hist(valid, bins=60, color=BLUE)
    axes[1].axvline(0, color=ORANGE)
    axes[1].set(
        title=f"Complete financial records: n={len(valid):,}",
        xlabel="Delivery profit, RUB",
        ylabel="Deliveries",
    )
    save(fig, "03-profitability-analysis.png")
    with duckdb.connect(str(database), read_only=True) as connection:
        fleet = connection.execute("""
            SELECT calendar_month, SUM(breakdown_count) AS breakdowns,
            SUM(breakdown_count) / NULLIF(SUM(actual_distance_km), 0) * 10000 AS rate
            FROM vehicle_reliability_mart
            GROUP BY calendar_month ORDER BY calendar_month
        """).fetchdf()
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    labels = pd.to_datetime(fleet["calendar_month"]).dt.strftime("%Y-%m")
    axes[0].bar(labels, fleet["breakdowns"], color=ORANGE)
    axes[0].set(title="Fleet Reliability", ylabel="Breakdown events")
    axes[1].plot(labels, fleet["rate"], marker="o", color=BLUE)
    axes[1].set(title="Exposure-adjusted rate", ylabel="Breakdowns / 10,000 actual km")
    for axis in axes:
        axis.tick_params(axis="x", labelrotation=60)
        axis.set_ylim(bottom=0)
    save(fig, "04-fleet-reliability.png")
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    counts = [quality.critical_count, quality.error_count, quality.warning_count]
    axes[0].bar(["Critical", "Error", "Warning"], counts, color=[ORANGE, ORANGE, BLUE])
    axes[0].set(
        title=f"Data Quality: {quality.status.value}",
        ylabel="Findings, not affected rows",
    )
    for i, count in enumerate(counts):
        axes[0].text(i, count, str(count), ha="center", va="bottom")
    axes[1].axis("off")
    axes[1].text(
        0,
        0.8,
        f"Checks run: {quality.checks_run}\n"
        f"Orders: {quality.row_counts['orders']:,}\n"
        f"Warehouse validation: PASS\nAll 5 mart grains checked",
        fontsize=18,
        va="top",
    )
    save(fig, "05-data-quality.png")
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.axis("off")
    rows = []
    for item in hypotheses.results:
        effect = "—" if item.adjusted_effect is None else f"{item.adjusted_effect:.4g}"
        interval = (
            "not estimated"
            if item.adjusted_ci_low is None
            else (f"[{item.adjusted_ci_low:.3g}, {item.adjusted_ci_high:.3g}]")
        )
        p = (
            "—"
            if item.p_value_adjusted is None
            else "< machine precision"
            if item.p_value_adjusted == 0
            else f"{item.p_value_adjusted:.3g}"
        )
        rows.append(
            [
                item.hypothesis_id,
                str(item.observations),
                effect,
                interval,
                p,
                item.status,
            ]
        )
    table = ax.table(
        cellText=rows,
        colLabels=["ID", "n", "Adjusted effect*", "95% CI", "BH p", "Decision"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1, 2.4)
    ax.set_title("Hypothesis Testing — six pre-specified hypotheses", fontsize=20)
    ax.text(
        0,
        0.12,
        "*H1–H3: odds ratio; H4: IRR; H5: FE range (RUB); H6: infeasible.\n"
        "Observational synthetic case; no causal claims. H5 range CI is not estimated.",
        fontsize=11,
    )
    save(fig, "06-hypothesis-testing.png")


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    raw = generate_dataset(
        GenerationConfig(
            profile="full",
            orders=50000,
            seed=42,
            start_date=date(2024, 1, 1),
            months=12,
            output_dir=ROOT / "raw",
        )
    ).output_dir
    quality, _, _ = run_quality(raw, ROOT / "quality")
    assert quality.critical_count == quality.error_count == 0
    database = ROOT / "warehouse.duckdb"
    warehouse = build_warehouse(BuildConfig(raw, database))
    assert warehouse.validation.passed and len(warehouse.mart_row_counts) == 5
    eda = run_eda(database, ROOT / "eda", min_group_size=90)
    hypotheses = run_hypotheses(HypothesisConfig(database, ROOT / "hypotheses"))
    recommendations = run_recommendations(
        RecommendationConfig(database, ROOT / "hypotheses", ROOT / "recommendations")
    )
    source = pd.read_csv(raw / "deliveries.csv")
    with duckdb.connect(str(database), read_only=True) as connection:
        stored = connection.execute(
            "SELECT delivery_status, COUNT(*) FROM delivery_performance_mart GROUP BY 1"
        ).fetchall()
    assert source["delivery_status"].value_counts().to_dict() == dict(stored)
    assert len(source) == 50000
    postgres = publish_postgres(
        PublishConfig(
            database,
            PostgresConfig(
                host="127.0.0.1",
                port=5432,
                dbname="delivery_pulse",
                user="portfolio_ci",
                password=os.environ["POSTGRES_PASSWORD"],
                schema="analytics",
            ),
        )
    )
    assert postgres.validation.passed
    figures(eda, quality, hypotheses, database)
    results = [asdict(item) for item in hypotheses.results]
    expected_n = {
        "H1": 45506,
        "H2": 45506,
        "H3": 50000,
        "H4": 5263,
        "H5": 48831,
        "H6": 50000,
    }
    summary = {
        "commit": os.environ.get("GITHUB_SHA"),
        "python": platform.python_version(),
        "versions": {
            p: version(p) for p in ("pandas", "numpy", "duckdb", "statsmodels", "scipy")
        },
        "synthetic": True,
        "seed": 42,
        "orders": len(source),
        "months": 12,
        "quality": quality.to_dict(),
        "mart_counts": warehouse.mart_row_counts,
        "baseline": get_baseline_metrics(database),
        "source_status_counts": dict(stored),
        "hypotheses": results,
        "documentation_n_comparison": {
            r["hypothesis_id"]: {
                "documented": expected_n[r["hypothesis_id"]],
                "observed": r["observations"],
                "match": expected_n[r["hypothesis_id"]] == r["observations"],
            }
            for r in results
        },
        "recommendations": [r.to_dict() for r in recommendations.recommendations],
        "postgres": {"status": "PASS", "counts": postgres.table_counts},
        "figures_origin": "Python/Matplotlib from this run; not Metabase screenshots",
    }
    (ROOT / "run-summary.json").write_text(
        json.dumps(summary, indent=2, default=str) + "\n"
    )
    print("FULL_DEMO_SUMMARY", json.dumps(summary, default=str))


if __name__ == "__main__":
    main()
