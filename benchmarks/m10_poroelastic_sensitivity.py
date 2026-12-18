"""Stress-target sensitivity to Biot-Willis alpha in a fixed Darcy pressure field.

This isolates only the effective-stress boundary mapping. It does not solve a
poroelastic initial-boundary-value problem or predict deformation, and it does not
calibrate alpha from membrane data.
"""
from __future__ import annotations

import csv
import runpy
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "m10"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    helpers = runpy.run_path(str(ROOT / "benchmarks" / "layered_history.py"),
                             run_name="m10_alpha_sensitivity_target")
    stack = helpers["make_stack"](4, "full")
    state = stack.initial()
    delta, _, k = stack.geometry(state["lam"])
    pf = 1e6
    q = pf / (stack.mu_w * np.sum(delta / k))
    pore_pressure = pf - (stack.mu_w * q * delta / k).cumsum() + 0.5 * stack.mu_w*q*delta/k
    alpha_values = np.linspace(0.0, 1.0, 5)
    rows = []
    for alpha in alpha_values:
        # Tension-positive Biot effective stress for uniform total axial stress -pf.
        sigma_eff = -pf + alpha * pore_pressure
        for j, stress in enumerate(sigma_eff):
            rows.append({"alpha": alpha, "cell": j, "pore_pressure_Pa": pore_pressure[j],
                         "skeleton_stress_target_Pa": stress,
                         "stress_target_ratio_to_pf": stress / pf,
                         "calculation_scope": "fixed-geometry steady Darcy field only"})
        if alpha == 1.0:
            current = pore_pressure - pf
            if not np.allclose(sigma_eff, current, rtol=0.0, atol=1e-10):
                raise AssertionError("alpha=1 must reproduce current Stack effective-stress target")
        if alpha == 0.0 and not np.allclose(sigma_eff, -pf, rtol=0.0, atol=1e-10):
            raise AssertionError("alpha=0 must leave uniform total skeleton traction")
    with (OUT / "poroelastic_alpha_sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    means = [np.mean([r["skeleton_stress_target_Pa"] for r in rows if r["alpha"] == a])
             for a in alpha_values]
    print("Fixed-geometry stress mapping only; 1 MPa feed, synthetic stack, no deformation solved")
    for a, mean in zip(alpha_values, means):
        print(f"alpha={a:.2f}: mean target={mean/1e6:.4f} MPa; "
              f"range={min(r['skeleton_stress_target_Pa'] for r in rows if r['alpha']==a)/1e6:.4f}.."
              f"{max(r['skeleton_stress_target_Pa'] for r in rows if r['alpha']==a)/1e6:.4f} MPa")
    print("PASS: alpha=0 and alpha=1 limits; no fitting performed")


if __name__ == "__main__":
    main()
