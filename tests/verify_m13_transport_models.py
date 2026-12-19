"""Small invariants for M13 empirical T0/T1 comparisons and T2 evidence gate."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))

from m13_competing_transport_models import compare_models, load_danalou  # noqa: E402


def main() -> None:
    support, tfc = load_danalou()
    points, summary = compare_models(support, tfc)
    assert [float(p["pressure_bar"]) for p in points] == [0.0, 55.0, 80.0, 100.0]
    assert all(p["evaluation"] == "held_out" for p in points[1:])
    assert abs(float(points[0]["T0_error_lmh_bar"])) < 1e-12
    assert abs(float(points[0]["T1_error_lmh_bar"])) < 1e-12
    assert summary["held_out_metrics"]["T1"]["rmse_lmh_bar"] < summary["held_out_metrics"]["T0"]["rmse_lmh_bar"]
    assert all(float(p["T1_error_lmh_bar"]) > 0.0 for p in points[1:])
    assert summary["uncertainty"]["experimental_standard_errors"] is None
    assert "not fit" in summary["T2_status"]
    print("M13 transport model checks: 8/8 PASS")


if __name__ == "__main__":
    main()
