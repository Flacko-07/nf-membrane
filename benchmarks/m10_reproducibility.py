"""Run and time the M10 verification suite and standard benchmarks; save all logs."""
from __future__ import annotations

import json
import argparse
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = [
    "benchmarks/verify_data_contract.py",
    "tests/verify_core.py",
    "tests/verify_membrane_base.py",
    "tests/verify_viscoelastic.py",
    "tests/verify_compaction.py",
    "tests/verify_layered.py",
    "tests/verify_m10_optimizations.py",
    "benchmarks/elastic_two_layer.py",
    "benchmarks/visco_relaxation.py",
    "benchmarks/history_dependence.py",
    "benchmarks/profile_layered_step.py --steps 80",
    "benchmarks/compare_layered_optimization.py",
    "benchmarks/layered_history.py",
    "benchmarks/verify_m9_final.py",
    "benchmarks/check_m9_manifest.py",
    "benchmarks/m10_a2_discrimination.py",
    "benchmarks/m10_synthetic_identifiability.py",
    "benchmarks/m10_poroelastic_sensitivity.py",
]


def memory_info():
    info = {}
    path = Path("/proc/meminfo")
    if path.exists():
        for line in path.read_text().splitlines():
            key, _, rest = line.partition(":")
            if key in {"MemTotal", "MemAvailable", "SwapTotal", "SwapFree"}:
                info[key] = rest.strip()
    return info


def git_output(*args):
    p = subprocess.run(["git", "-c", "core.autocrlf=true",
                        "-c", f"safe.directory={ROOT.as_posix()}", *args], cwd=ROOT,
                       capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", choices=("wsl", "windows"), default="wsl")
    args = parser.parse_args()
    out = ROOT / "results" / "reproduction" / "m10" / args.label
    out.mkdir(parents=True, exist_ok=True)
    run = {
        "label": args.label,
        "baseline_commit": "4aa9186f926b06195a2a205679b4d1e75a371a29",
        "head_at_run": git_output("rev-parse", "HEAD"),
        "branch": git_output("branch", "--show-current"),
        "status_at_run": git_output("status", "--short", "--branch"),
        "python": sys.version,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "memory": memory_info(),
        "declared_requirements": (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines(),
        "commands": [],
    }
    ok_all = True
    for index, command in enumerate(COMMANDS, start=1):
        argv = [sys.executable, *command.split()]
        start = time.perf_counter()
        try:
            p = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True)
            elapsed = time.perf_counter() - start
            output = p.stdout + ("\nSTDERR:\n" + p.stderr if p.stderr else "")
            status = "PASS" if p.returncode == 0 else "FAIL"
            code = p.returncode
        except Exception as exc:
            elapsed = time.perf_counter() - start
            output = repr(exc)
            status = "ERROR"
            code = None
        log_name = f"{index:02d}_{Path(command.split()[0]).stem}.log"
        (out / log_name).write_text(output, encoding="utf-8")
        record = {"command": command, "exit_code": code, "status": status,
                  "runtime_seconds": round(elapsed, 6), "log": log_name}
        run["commands"].append(record)
        ok_all &= status == "PASS"
        print(f"{status:5s} {elapsed:8.3f}s  {command}  [{log_name}]")
    run["overall"] = "PASS" if ok_all else "INCOMPLETE_OR_FAIL"
    (out / "run_summary.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    print(f"Overall: {run['overall']}; detailed logs: {out.relative_to(ROOT)}")
    raise SystemExit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
