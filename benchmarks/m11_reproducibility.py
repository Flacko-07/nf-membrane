"""Run the M11 supported-environment verification suite and retain all logs."""
from __future__ import annotations

import argparse
import json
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
    "tests/verify_m10_fisher_identifiability.py",
    "tests/verify_m11_forward_observation_model.py",
    "benchmarks/m9_constitutive_audit.py",
    "benchmarks/verify_m9_final.py",
    "benchmarks/check_m9_manifest.py",
    "benchmarks/m10_synthetic_identifiability.py",
]


def git_output(*args):
    p = subprocess.run(
        ["git", "-c", f"safe.directory={ROOT.as_posix()}", *args],
        cwd=ROOT, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="local", help="Short name for the execution record")
    args = parser.parse_args()
    head = git_output("rev-parse", "HEAD")
    tree = git_output("rev-parse", "HEAD^{tree}")
    branch = git_output("branch", "--show-current")
    status_before = git_output("status", "--short", "--branch")
    out = ROOT / "results" / "reproduction" / "m11" / f"{args.label}_{(head or 'unknown')[:7]}"
    out.mkdir(parents=True, exist_ok=True)
    summary = {
        "label": args.label,
        "tested_commit": head,
        "tested_tree": tree,
        "branch": branch,
        "working_tree_clean_before_tests": False,
        "status_before_tests": status_before,
        "python": sys.version,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "declared_requirements": (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines(),
        "commands": [],
    }
    expected_prefix = f"## {branch}...origin/{branch}"
    clean_before = (status_before is not None and len(status_before.splitlines()) == 1
                    and status_before.startswith(expected_prefix))
    summary["working_tree_clean_before_tests"] = clean_before
    ok_all = True
    for index, command in enumerate(COMMANDS, start=1):
        argv = [sys.executable, *command.split()]
        started = time.perf_counter()
        try:
            proc = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True)
            output = proc.stdout + ("\nSTDERR:\n" + proc.stderr if proc.stderr else "")
            code = proc.returncode
            status = "PASS" if code == 0 else "FAIL"
        except Exception as exc:
            output = repr(exc)
            code = None
            status = "ERROR"
        elapsed = time.perf_counter() - started
        log = f"{index:02d}_{Path(command.split()[0]).stem}.log"
        (out / log).write_text(output, encoding="utf-8")
        summary["commands"].append({
            "command": command, "exit_code": code, "status": status,
            "runtime_seconds": round(elapsed, 6), "log": log})
        ok_all &= status == "PASS"
        print(f"{status:5s} {elapsed:8.3f}s {command}")
        if status != "PASS":
            break
    summary["overall"] = "PASS" if ok_all and len(summary["commands"]) == len(COMMANDS) else "FAIL"
    summary["status_after_tests"] = git_output("status", "--short", "--branch")
    (out / "run_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Overall: {summary['overall']}; logs: {out.relative_to(ROOT)}")
    raise SystemExit(0 if summary["overall"] == "PASS" else 1)


if __name__ == "__main__":
    main()
