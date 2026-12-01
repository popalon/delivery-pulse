"""Regressions for reference effects and infeasible-only reports."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from delivery_pulse.hypotheses.h5_customer_margin import run_h5
from delivery_pulse.hypotheses.models import FeasibilityResult, HypothesisConfig
from delivery_pulse.hypotheses.pipeline import run_hypotheses
from test_hypotheses import small_warehouse  # noqa: F401


@pytest.mark.parametrize("difference", [-6000.0, 6000.0])
def test_h5_range_includes_zero_reference(difference: float) -> None:
    rng = np.random.default_rng(42)
    customer = np.repeat(["a", "b"], 100)
    frame = pd.DataFrame(
        {
            "customer_id": customer,
            "delivery_profit": 10000
            + (customer == "b") * difference
            + rng.normal(0, 100, 200),
            "financial_data_complete": 1,
            "distance_planned_1000km": rng.uniform(1, 2, 200),
            "route_id": "r",
            "priority": "standard",
            "cargo_type": "general",
            "vehicle_type": "truck",
            "calendar_month": "2024-01",
            "has_loading_delay": 0,
            "has_traffic": 0,
            "has_weather": 0,
            "has_breakdown": 0,
            "has_route_deviation": 0,
        }
    )
    feasibility = FeasibilityResult("H5", True, 200, 0, 2, 0, 0, 0.0, 2, None, "test")
    output = run_h5(frame, feasibility, min_group_size=30, alpha=0.05)
    assert output.result.adjusted_effect == pytest.approx(abs(difference), abs=100)


@pytest.mark.parametrize("selected", [("H1",), ("H1", "H2", "H3", "H4", "H5", "H6")])
def test_all_models_infeasible_produces_readable_reports(
    selected: tuple[str, ...], small_warehouse: tuple[Path, Path], tmp_path: Path
) -> None:
    _, database = small_warehouse
    result = run_hypotheses(
        HypothesisConfig(
            database,
            tmp_path / "infeasible",
            min_group_size=100000,
            hypotheses=selected,
        )
    )
    assert len(result.results) == len(selected)
    assert all(item.status == "inconclusive" for item in result.results)
    if selected == ("H1",):
        assert result.coefficients.empty and result.diagnostics.empty
    assert result.output_paths["coefficients"].read_text().startswith("hypothesis_id,")
    assert result.output_paths["report"].is_file()
