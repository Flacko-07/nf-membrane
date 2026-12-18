"""Capture runtime, host resources and installed Python packages for M10."""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "reproduction" / "m10"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True, choices=("windows", "wsl"))
    args = parser.parse_args()
    mem = {}
    if Path("/proc/meminfo").exists():
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, _, v = line.partition(":")
            if k in {"MemTotal", "MemAvailable", "SwapTotal", "SwapFree"}:
                mem[k] = v.strip()
    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                            capture_output=True, text=True)
    info = {
        "label": args.label,
        "captured_at": "M10 execution on 2026-12-19 local date",
        "baseline_commit": "4aa9186f926b06195a2a205679b4d1e75a371a29",
        "baseline_branch": "codex/rebuild-nf-membrane",
        "baseline_worktree_before_M10": "clean (Windows Git status at turn start)",
        "python_executable": sys.executable,
        "python": sys.version,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "cpu_logical_count": os.cpu_count(),
        "memory": mem,
        "declared_requirements": (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines(),
        "pip_freeze_exit_code": freeze.returncode,
        "installed_packages": freeze.stdout.splitlines() if freeze.returncode == 0 else [],
    }
    path = OUT / f"environment_{args.label}.json"
    path.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path.relative_to(ROOT)}; Python {platform.python_version()}, NumPy {np.__version__}, "
          f"logical CPUs={os.cpu_count()}, installed packages={len(info['installed_packages'])}")


if __name__ == "__main__":
    main()
