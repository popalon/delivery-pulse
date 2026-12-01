"""Export HH-ready project cards, architecture and source-backed charts."""

import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(os.environ["PORTFOLIO_OUTPUT"])
OUT = ROOT / "hh"
NAVY, TEAL, BLUE = "#14283F", "#16817A", "#215B88"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    delivery = (ROOT / "run-summary.json").exists()
    name = "DeliveryPulse" if delivery else "A/B Test Lab"
    slug = "delivery-pulse" if delivery else "ab-test-lab"
    data = json.loads(
        (ROOT / ("run-summary.json" if delivery else "results.json")).read_text()
    )
    values = (
        [f"{data['orders']:,} заказов", "5 SQL-витрин", "6 гипотез"]
        if delivery
        else [
            f"{data['runs'][0]['dataset']['row_count']:,} пользователей",
            "2 варианта",
            "Конверсия + RPU",
        ]
    )
    goal = (
        "Почему доставки опаздывают и где возникает убыток?"
        if delivery
        else "Как проверить эффект продуктового изменения?"
    )
    stack = (
        "Python · SQL · DuckDB · PostgreSQL · Metabase"
        if delivery
        else "Python · SciPy · DuckDB · Streamlit · Plotly"
    )
    fig, ax = plt.subplots(figsize=(12.8, 7.2), facecolor=NAVY)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    ax.text(0.05, 0.91, "ПОРТФОЛИО АНАЛИТИКА ДАННЫХ", fontsize=15, color="#77D2C7")
    ax.text(0.05, 0.74, name, fontsize=46, color="white", weight="bold")
    ax.text(0.05, 0.60, goal, fontsize=20, color="white")
    ax.text(0.05, 0.49, stack, fontsize=17, color="#B6C8DD")
    for i, value in enumerate(values):
        x = 0.05 + i * 0.31
        ax.add_patch(
            FancyBboxPatch(
                (x, 0.25),
                0.28,
                0.13,
                boxstyle="round,pad=0.01",
                facecolor="#213C57",
                edgecolor="#386383",
            )
        )
        ax.text(
            x + 0.14, 0.315, value, fontsize=17, color="white", ha="center", va="center"
        )
    ax.text(
        0.05,
        0.13,
        "Учебный проект · синтетические данные · без коммерческих обещаний",
        fontsize=13,
        color="#B6C8DD",
    )
    ax.text(0.05, 0.045, f"github.com/popalon/{slug}", fontsize=15, color="white")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(OUT / "project-card.png", dpi=120, facecolor=NAVY)
    plt.close(fig)
    labels = (
        [
            "Synthetic CSV",
            "Data quality gate",
            "DuckDB warehouse",
            "5 SQL marts",
            "EDA + H1-H6",
            "Evidence / pilots",
            "PostgreSQL",
            "Metabase",
        ]
        if delivery
        else [
            "Synthetic CSV",
            "Schema + SRM",
            "Shared engines",
            "DuckDB registry",
            "JSON + HTML",
            "Streamlit UI",
        ]
    )
    fig, ax = plt.subplots(figsize=(12.8, 7.2))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    ax.set_title(f"{name} - архитектура", fontsize=24, pad=20)
    positions = [(0.06 + i * 0.235, 0.65) for i in range(4)] + [
        (0.06 + (3 - i) * 0.235, 0.28) for i in range(4)
    ]
    if not delivery:
        positions = [(0.08 + i * 0.32, 0.65) for i in range(3)] + [
            (0.08 + (2 - i) * 0.32, 0.28) for i in range(3)
        ]
    for label, (x, y) in zip(labels, positions, strict=True):
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                0.19,
                0.15,
                boxstyle="round,pad=0.012",
                facecolor="#EFF5FA",
                edgecolor=BLUE,
                linewidth=2,
            )
        )
        ax.text(
            x + 0.095,
            y + 0.075,
            label,
            ha="center",
            va="center",
            fontsize=13,
            color=NAVY,
        )
    edges = (
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7)]
        if delivery
        else [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]
    )
    for source, target in edges:
        x, y = positions[source]
        u, v = positions[target]
        if abs(y - v) < 0.01:
            if abs(x - u) > 0.4:
                ax.plot([x + 0.095, x + 0.095, u + 0.095], [y, 0.16, 0.16], color=TEAL)
                start, end = (u + 0.095, 0.16), (u + 0.095, v)
            elif u > x:
                start, end = (x + 0.19, y + 0.075), (u, v + 0.075)
            else:
                start, end = (x, y + 0.075), (u + 0.19, v + 0.075)
        else:
            start, end = (x + 0.095, y), (u + 0.095, v + 0.15)
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 2},
        )
    ax.text(
        0.02,
        0.07,
        "Данные синтетические. Компоненты соответствуют исходному коду.",
        fontsize=12,
        color="#526176",
    )
    fig.savefig(OUT / "architecture.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    if not delivery:
        for index, kind in [(0, "conversion"), (2, "continuous")]:
            result = data["runs"][index]["run"]["result"]
            conversion = kind == "conversion"
            key = "conversion_rate" if conversion else "mean"
            groups = [result["control"], result["treatment"]]
            scale = 100 if conversion else 1
            means = [g[key] * scale for g in groups]
            lows = [(g[key] - g["confidence_interval_low"]) * scale for g in groups]
            highs = [(g["confidence_interval_high"] - g[key]) * scale for g in groups]
            fig, axes = plt.subplots(1, 2, figsize=(12, 6))
            axes[0].bar(
                ["Control", "Treatment"],
                means,
                yerr=[lows, highs],
                color=[BLUE, TEAL],
                capsize=6,
            )
            axes[0].set(
                title="Conversion · Wilson 95% CI" if conversion else "RPU · t 95% CI",
                ylabel="Conversion, %"
                if conversion
                else "Revenue / user, synthetic units",
            )
            diffkey = "absolute_uplift" if conversion else "mean_difference"
            difference = result[diffkey] * scale
            low, high = (
                result["difference_ci_low"] * scale,
                result["difference_ci_high"] * scale,
            )
            axes[1].errorbar(
                difference,
                0,
                xerr=[[difference - low], [high - difference]],
                fmt="o",
                color=TEAL,
                capsize=6,
            )
            axes[1].axvline(0, color=BLUE, linestyle="--")
            axes[1].set(
                yticks=[],
                xlabel="Difference, percentage points"
                if conversion
                else "RPU difference",
                title=f"95% CI · p={result['p_value']:.4g}",
            )
            fig.suptitle("A/B Test Lab · " + result["decision"], fontsize=18)
            fig.text(
                0.03,
                0.02,
                "Synthetic committed demo CSV · independent groups · "
                "no commercial outcome claim",
                fontsize=10,
            )
            fig.tight_layout(rect=(0, 0.06, 1, 0.94))
            fig.savefig(OUT / f"{kind}-analysis.png", dpi=150)
            plt.close(fig)
    print("HH_GRAPHICS_PASS", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
