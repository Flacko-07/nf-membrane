"""Profile a representative prefix of the layered-history loading protocol.

This is a performance diagnostic with synthetic model parameters; it does not modify
or downsample the production benchmark. Run from the repository root, e.g.:
    python3 benchmarks/profile_layered_step.py --steps 80
"""
from __future__ import annotations

import argparse
import cProfile
import pstats
import runpy
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=80)
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")

    helpers = runpy.run_path(str(ROOT / "benchmarks" / "layered_history.py"),
                             run_name="m10_profile_target")
    stack = helpers["make_stack"](4, "full")
    protocol = helpers["protocol"]("A", T=args.steps * 10.0, dp_max=1e6)
    state = stack.initial()
    inner_counts = []
    profiler = cProfile.Profile()
    start = time.perf_counter()
    profiler.enable()
    for i in range(args.steps):
        state, diagnostics = stack.step(float(protocol((i + 1) * 10.0)), 10.0, state)
        inner_counts.append(diagnostics["inner"])
    profiler.disable()
    elapsed = time.perf_counter() - start
    print(f"Synthetic profile slice: {args.steps} loading steps, dt=10 s; "
          f"{elapsed:.3f} s ({1000 * elapsed / args.steps:.2f} ms/step); "
          f"flux iterations mean/max={sum(inner_counts)/len(inner_counts):.2f}/"
          f"{max(inner_counts)}")
    pstats.Stats(profiler).sort_stats("cumtime").print_stats(25)


if __name__ == "__main__":
    main()
