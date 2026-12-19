"""Release-level M9–M14 reproduction with historical-result preservation.

The milestone scripts write to their original fixed result paths. This wrapper
snapshots those paths, runs the full supported suite, records any generated
differences under results/reproduction/m14/, then restores the historical files.
"""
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
RESULTS = ROOT / "results"
OUT = RESULTS / "reproduction" / "m14"
CANONICAL = ROOT / "research_data" / "processed" / "davenport2020_canonical.csv"
COMMANDS = [
    ("release_docs", "benchmarks/check_release_docs.py"),
    ("rebuild_canonical_dataset", "benchmarks/build_davenport_canonical.py"),
    ("verify_data_contract", "benchmarks/verify_data_contract.py"),
    ("m10_full_reproduction", "benchmarks/m10_reproducibility.py --label windows"),
    ("m11_forward_trajectories", "benchmarks/m11_forward_observation_model.py"),
    ("m11_design_analysis", "benchmarks/m11_design_analysis.py"),
    ("m11_verification", "benchmarks/m11_reproducibility.py --label m14_release"),
    ("m13_full_reproduction", "benchmarks/m13_reproducibility.py"),
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def comparison_sha256(path: Path) -> str:
    """Hash text with normalized newlines so Windows/Linux runs compare fairly."""
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return hashlib.sha256(raw).hexdigest()
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    return hashlib.sha256(normalized).hexdigest()


def write_text_lf(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(value.replace("\r\n", "\n").replace("\r", "\n"))


def copy_normalized(source: Path, destination: Path) -> None:
    raw = source.read_bytes()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        shutil.copy2(source, destination)
        return
    write_text_lf(destination, content)


def git_output(*args: str) -> str | None:
    root_text = ROOT.as_posix()
    safe_path = f"%(prefix)///{root_text.lstrip('/')}" if root_text.startswith("//") else root_text
    try:
        proc = subprocess.run(
            ["git", "-c", f"safe.directory={safe_path}", "-C", str(ROOT), *args],
            capture_output=True, text=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return proc.stdout.strip()


def result_files() -> dict[str, Path]:
    files: dict[str, Path] = {}
    for path in RESULTS.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(RESULTS).as_posix()
        if relative == "reproduction/m14" or relative.startswith("reproduction/m14/"):
            continue
        files[relative] = path
    return files


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    regenerated_root = OUT / "regenerated_outputs"
    if regenerated_root.exists():
        resolved_out = OUT.resolve()
        resolved_regenerated = regenerated_root.resolve()
        if not resolved_regenerated.is_relative_to(resolved_out):
            raise RuntimeError(f"Refusing to clean an archive outside {OUT}: {regenerated_root}")
        shutil.rmtree(regenerated_root)
    initial_status = git_output("status", "--short", "--branch")
    start_head = git_output("rev-parse", "HEAD")
    start_tree = git_output("rev-parse", "HEAD^{tree}")
    baseline = result_files()
    baseline_hashes = {name: sha256(path) for name, path in baseline.items()}
    baseline_comparison_hashes = {name: comparison_sha256(path) for name, path in baseline.items()}
    canonical_hash = sha256(CANONICAL) if CANONICAL.exists() else None
    records: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="nf-m14-release-") as temp_dir:
        backup_root = Path(temp_dir) / "results"
        backup_root.mkdir()
        for name, source in baseline.items():
            backup = backup_root / name
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, backup)
        canonical_backup = Path(temp_dir) / "davenport2020_canonical.csv"
        if CANONICAL.exists():
            shutil.copy2(CANONICAL, canonical_backup)

        for index, (name, command) in enumerate(COMMANDS, start=1):
            started = time.perf_counter()
            try:
                proc = subprocess.run(
                    [sys.executable, *command.split()], cwd=ROOT,
                    capture_output=True, text=True,
                )
                output = proc.stdout + ("\n[stderr]\n" + proc.stderr if proc.stderr else "")
                code = proc.returncode
                status = "PASS" if code == 0 else "FAIL"
            except Exception as exc:
                output = repr(exc)
                code = None
                status = "ERROR"
            elapsed = time.perf_counter() - started
            log = OUT / f"{index:02d}_{name}.log"
            write_text_lf(log, output)
            records.append({
                "name": name,
                "command": command,
                "exit_code": code,
                "status": status,
                "runtime_seconds": round(elapsed, 4),
                "log": log.relative_to(ROOT).as_posix(),
                "log_sha256": comparison_sha256(log),
            })
            print(f"{status:5s} {elapsed:8.2f}s {command}")

        after = result_files()
        all_names = sorted(set(baseline) | set(after))
        comparisons: list[dict[str, object]] = []
        for name in all_names:
            before_path = baseline.get(name)
            after_path = after.get(name)
            before_hash = baseline_hashes.get(name)
            after_hash = sha256(after_path) if after_path else None
            after_comparison_hash = comparison_sha256(after_path) if after_path else None
            changed = baseline_comparison_hashes.get(name) != after_comparison_hash
            newline_only = before_hash != after_hash and not changed and before_path is not None and after_path is not None
            if changed:
                generated_copy = regenerated_root / name
                generated_copy.parent.mkdir(parents=True, exist_ok=True)
                if after_path:
                    copy_normalized(after_path, generated_copy)
                comparisons.append({
                    "path": f"results/{name}",
                    "status": "NEW" if before_path is None else ("MISSING" if after_path is None else "DIFFERENT"),
                    "baseline_sha256": before_hash,
                    "regenerated_sha256": after_comparison_hash,
                    "regenerated_raw_sha256": after_hash,
                    "regenerated_copy": generated_copy.relative_to(ROOT).as_posix() if after_path else None,
                })
            elif newline_only:
                comparisons.append({
                    "path": f"results/{name}",
                    "status": "LINE_ENDINGS_ONLY",
                    "baseline_sha256": before_hash,
                    "regenerated_sha256": after_comparison_hash,
                    "regenerated_raw_sha256": after_hash,
                    "comparison_sha256": after_comparison_hash,
                    "regenerated_copy": None,
                })
            # Restore every baseline file exactly; remove only files created by these scripts.
            if before_path:
                backup = backup_root / name
                shutil.copy2(backup, before_path)
            elif after_path:
                after_path.unlink()

        canonical_after_hash = sha256(CANONICAL) if CANONICAL.exists() else None
        canonical_match = canonical_hash == canonical_after_hash
        canonical_diff = None
        if not canonical_match:
            canonical_copy = regenerated_root / "research_data/processed/davenport2020_canonical.csv"
            canonical_copy.parent.mkdir(parents=True, exist_ok=True)
            if CANONICAL.exists():
                copy_normalized(CANONICAL, canonical_copy)
            canonical_diff = {
                "status": "MISSING" if canonical_after_hash is None else ("NEW" if canonical_hash is None else "DIFFERENT"),
                "baseline_sha256": canonical_hash,
                "regenerated_sha256": canonical_after_hash,
                "regenerated_copy": canonical_copy.relative_to(ROOT).as_posix() if canonical_after_hash else None,
            }
        if CANONICAL.exists() and canonical_backup.exists():
            shutil.copy2(canonical_backup, CANONICAL)
        elif canonical_after_hash is not None and canonical_hash is None:
            CANONICAL.unlink()

    scientific_mismatches = [
        entry for entry in comparisons
        if not entry["path"].startswith("results/reproduction/")
        and entry["status"] != "LINE_ENDINGS_ONLY"
    ]
    statuses_ok = all(row["status"] == "PASS" for row in records)
    summary = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "tested_commit": start_head,
        "tested_tree": start_tree,
        "branch": git_output("branch", "--show-current"),
        "worktree_before": initial_status,
        "python": sys.version,
        "numpy": None,
        "commands": records,
        "pass_count": sum(row["status"] == "PASS" for row in records),
        "fail_count": sum(row["status"] != "PASS" for row in records),
        "stored_result_file_count": len(baseline),
        "result_comparison_count": len(all_names),
        "result_comparison_changes": comparisons,
        "newline_only_change_count": sum(entry["status"] == "LINE_ENDINGS_ONLY" for entry in comparisons),
        "scientific_result_mismatches": scientific_mismatches,
        "canonical_dataset_matches_stored": canonical_match,
        "canonical_dataset_difference": canonical_diff,
        "historical_outputs_restored": True,
        "overall": "PASS" if statuses_ok and not scientific_mismatches and canonical_match else "REVIEW_REQUIRED",
    }
    try:
        import numpy as np
        summary["numpy"] = np.__version__
    except ImportError:
        pass
    write_text_lf(OUT / "run_summary.json", json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(f"M14 release run: {summary['overall']}; {summary['pass_count']}/{len(records)} command groups passed")
    print(f"Stored result mismatches: {len(scientific_mismatches)}; details: {OUT / 'run_summary.json'}")
    return 0 if summary["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
