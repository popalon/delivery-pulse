"""Regenerate reviewed figures from a saved full run; do not refit models."""

import json
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(sys.argv[1])
BLUE, ORANGE = "#215B88", "#C97C35"


def save(figure: plt.Figure, name: str) -> None:
    figure.text(
        0.02,
        0.015,
        "Synthetic logistics · 50,000 orders · seed 42 · "
        "Python/Matplotlib · not Metabase",
        fontsize=10,
        color="#526176",
    )
    figure.tight_layout(rect=(0, 0.06, 1, 0.97))
    figure.savefig(ROOT / "figures" / name, dpi=150, facecolor="white")
    plt.close(figure)


def main() -> None:
    with duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True) as db:
        fleet = db.execute("""
            SELECT calendar_month, SUM(breakdown_count) AS breakdowns,
            SUM(breakdown_count)/NULLIF(SUM(actual_distance_km),0)*10000 AS rate
            FROM vehicle_reliability_mart
            GROUP BY calendar_month ORDER BY calendar_month
        """).fetchdf()
    fleet.to_csv(ROOT / "fleet-plot-data.csv", index=False)
    labels = pd.to_datetime(fleet["calendar_month"]).dt.strftime("%Y-%m")
    assert labels.is_unique
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    axes[0].bar(labels, fleet["breakdowns"], color=ORANGE)
    axes[0].set(title="Fleet Reliability", ylabel="Breakdown events")
    axes[1].plot(labels, fleet["rate"], marker="o", color=BLUE)
    axes[1].set(title="Exposure-adjusted rate", ylabel="Breakdowns / 10,000 actual km")
    for axis in axes:
        axis.tick_params(axis="x", labelrotation=60)
        axis.set_ylim(bottom=0)
    save(fig, "04-fleet-reliability.png")
    summary = json.loads((ROOT / "run-summary.json").read_text())
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.axis("off")
    rows = []
    for item in summary["hypotheses"]:
        effect = item["adjusted_effect"]
        low, high = item["adjusted_ci_low"], item["adjusted_ci_high"]
        p = item["p_value_adjusted"]
        rows.append(
            [
                item["hypothesis_id"],
                str(item["observations"]),
                "—" if effect is None else f"{effect:.4g}",
                "not estimated" if low is None else f"[{low:.3g}, {high:.3g}]",
                "—" if p is None else "< machine precision" if p == 0 else f"{p:.3g}",
                item["status"],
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
        0.1,
        "*H1–H3: odds ratio; H4: IRR; H5: FE range (RUB); H6: infeasible.\n"
        "H5 p underflows numerically; range CI is not estimated.\n"
        "Observational synthetic case; no causal claims.",
        fontsize=11,
    )
    save(fig, "06-hypothesis-testing.png")
    print("FIGURE_REVIEW_PASS", len(fleet), "unique year-month labels")


if __name__ == "__main__":
    main()
