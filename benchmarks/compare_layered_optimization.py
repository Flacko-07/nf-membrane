"""Controlled old-vs-new layered trace and runtime comparison (synthetic inputs)."""
from __future__ import annotations

import runpy
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
from verify_m10_optimizations import reference_newton, reference_state
import core.visco_compaction as vc


def run_trace(steps: int, legacy: bool) -> tuple[np.ndarray, float]:
    helpers = runpy.run_path(str(ROOT / "benchmarks" / "layered_history.py"),
                             run_name="m10_compare_target")
    stack = helpers["make_stack"](4, "full")
    pressure = helpers["protocol"]("A", T=steps * 10.0, dp_max=1e6)
    state = stack.initial()
    trace = []
    original_state, original_newton = vc._state, vc._newton
    if legacy:
        vc._state = reference_state

        def original_safeguarded_newton(*args, **kwargs):
            x, it, residual, _ = reference_newton(*args, **kwargs)
            return x, it, residual

        vc._newton = original_safeguarded_newton
    start = time.perf_counter()
    try:
        for i in range(steps):
            state, diag = stack.step(float(pressure((i + 1) * 10.0)), 10.0, state)
            trace.append(np.concatenate((state["lam"], state["ev"], state["kap"],
                                        [state["q"], diag["inner"], diag["dq"],
                                         diag["force_res"], diag["closure"]])))
    finally:
        elapsed = time.perf_counter() - start
        vc._state, vc._newton = original_state, original_newton
    return np.asarray(trace), elapsed


def main():
    steps = 80
    old_trace, old_seconds = run_trace(steps, legacy=True)
    new_trace, new_seconds = run_trace(steps, legacy=False)
    difference = np.abs(new_trace - old_trace)
    # First 24 entries are lambda, ev and kappa; q is entry 24. Normalize q by
    # its physical magnitude. Force and flux closure are residuals in Pa and are
    # normalized by the imposed 1 MPa scale rather than by themselves near zero.
    state_scaled = difference[:, :24] / np.maximum(1.0, np.abs(old_trace[:, :24]))
    q_scaled = difference[:, 24] / np.maximum(1e-30, np.abs(old_trace[:, 24]))
    iteration_difference = np.max(difference[:, 25])
    closure_scaled = np.max(difference[:, 26] / 1e-11)
    force_scaled = np.max(difference[:, 27] / 1e6)
    hydraulic_closure_scaled = np.max(difference[:, 28] / 1e6)
    max_state = float(np.max(state_scaled))
    max_q = float(np.max(q_scaled))
    if max_state > 2e-12 or max_q > 2e-12 or iteration_difference != 0:
        raise SystemExit(f"physical trajectory differs: state={max_state:.3e}, "
                         f"q={max_q:.3e}, iteration delta={iteration_difference}")
    print(f"PASS: {steps} synthetic steps; max state relative difference={max_state:.3e}, "
          f"max relative q difference={max_q:.3e}; outer iteration counts identical")
    print(f"Residual differences normalized by scales: dq/tol={closure_scaled:.3e}, "
          f"force/1MPa={force_scaled:.3e}, flux-closure/1MPa={hydraulic_closure_scaled:.3e}")
    print(f"Legacy matrix+Newton: {old_seconds:.3f}s; optimized: {new_seconds:.3f}s; "
          f"speed-up={old_seconds/new_seconds:.2f}x")
    print("Same N=4 cells/layer, dt=10s, pressure schedule, tolerance, and flux iteration.")


if __name__ == "__main__":
    main()
