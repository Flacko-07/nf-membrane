"""Run and log the M13-relevant CI verification set without losing old audit records."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "reproduction" / "m13"
COMMANDS = [
    ("verify_data_contract", "benchmarks/verify_data_contract.py"),
    ("verify_core", "tests/verify_core.py"),
    ("verify_membrane_base", "tests/verify_membrane_base.py"),
    ("verify_viscoelastic", "tests/verify_viscoelastic.py"),
    ("verify_compaction", "tests/verify_compaction.py"),
    ("verify_layered", "tests/verify_layered.py"),
    ("m9_constitutive_audit", "benchmarks/m9_constitutive_audit.py"),
    ("verify_m9_final", "benchmarks/verify_m9_final.py"),
    ("check_m9_manifest", "benchmarks/check_m9_manifest.py"),
    ("verify_m10_optimizations", "tests/verify_m10_optimizations.py"),
    ("verify_m10_fisher_identifiability", "tests/verify_m10_fisher_identifiability.py"),
    ("verify_m11_forward_observation_model", "tests/verify_m11_forward_observation_model.py"),
    ("m12_danalou_bulk_resistance", "benchmarks/m12_danalou_bulk_resistance.py"),
    ("m13_competing_transport_models", "benchmarks/m13_competing_transport_models.py"),
    ("verify_m13_transport_models", "tests/verify_m13_transport_models.py"),
]
HISTORIC_OUTPUTS = (
    ROOT / "results/audit/m9_constitutive_audit.json",
    ROOT / "results/audit/m9_conjugacy_admissible_path.csv",
    ROOT / "results/audit/m9_audit_final.json",
    ROOT / "results/audit/m9_final_verification.json",
    ROOT / "results/m12/danalou_bulk_only_predictions.csv",
    ROOT / "results/m12/danalou_bulk_only_summary.json",
)


def wsl_git(*args: str) -> str | None:
    root_text = ROOT.as_posix()
    safe_path = (
        f"%(prefix)///{root_text.lstrip('/')}"
        if root_text.startswith("//") else root_text
    )
    try:
        proc = subprocess.run(
            ["git", "-c", f"safe.directory={safe_path}", "-C", str(ROOT), *args],
            capture_output=True, text=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return proc.stdout.strip()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    initial_worktree_status = wsl_git("status", "--short")
    records: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(prefix="nf-m13-audit-") as backup_dir:
        backups: dict[Path, Path] = {}
        for index, path in enumerate(HISTORIC_OUTPUTS):
            if path.exists():
                backup = Path(backup_dir) / f"historic-{index}-{path.name}"
                shutil.copy2(path, backup)
                backups[path] = backup
        try:
            for index, (name, relative_script) in enumerate(COMMANDS, start=1):
                started = time.perf_counter()
                proc = subprocess.run(
                    [sys.executable, str(ROOT / relative_script)],
                    cwd=ROOT, capture_output=True, text=True,
                )
                elapsed = time.perf_counter() - started
                combined = proc.stdout + ("\n[stderr]\n" + proc.stderr if proc.stderr else "")
                log_path = OUT / f"{index:02d}_{name}.log"
                log_path.write_text(combined, encoding="utf-8")
                record = {
                    "name": name,
                    "command": [sys.executable, relative_script],
                    "exit_code": proc.returncode,
                    "status": "PASS" if proc.returncode == 0 else "FAIL",
                    "runtime_seconds": elapsed,
                    "log": str(log_path.relative_to(ROOT)).replace(os.sep, "/"),
                    "log_sha256": hashlib.sha256(log_path.read_bytes()).hexdigest(),
                }
                records.append(record)
                print(f"{record['status']} {name} ({elapsed:.2f} s)")
        finally:
            for target, backup in backups.items():
                shutil.copy2(backup, target)

    summary = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "tested_commit": wsl_git("rev-parse", "HEAD"),
        "tested_tree": wsl_git("rev-parse", "HEAD^{tree}"),
        "branch": wsl_git("branch", "--show-current"),
        "tested_worktree_status_before_run": initial_worktree_status,
        "note": "Tests ran against the current working tree, including uncommitted M13 files; tested_commit is its HEAD base, not a commit containing these edits.",
        "runtime": sys.version,
        "numpy": None,
        "commands": records,
        "pass_count": sum(r["status"] == "PASS" for r in records),
        "fail_count": sum(r["status"] == "FAIL" for r in records),
        "historical_m9_audit_outputs_restored": [str(p.relative_to(ROOT)).replace(os.sep, "/") for p in backups],
    }
    try:
        import numpy as np
        summary["numpy"] = np.__version__
    except ImportError:
        pass
    (OUT / "run_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Summary: {OUT / 'run_summary.json'}")
    return 0 if summary["fail_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
