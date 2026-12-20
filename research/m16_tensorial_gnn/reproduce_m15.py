"""Reproduce M15 while archiving rerun outputs and restoring its baseline files."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
M15_RESULTS = ROOT / "results" / "m15"
OUT = ROOT / "results" / "reproduction" / "m16" / "m15_baseline_rerun"
COMMANDS = [
    ("m15_verification", "research.m15_tensorial_gnn.verify_m15"),
    ("m15_training_benchmark", "research.m15_tensorial_gnn.train_benchmark"),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_lf(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(content.replace("\r\n", "\n").replace("\r", "\n"))


def file_hashes(directory: Path) -> dict[str, str]:
    return {p.relative_to(directory).as_posix(): sha256(p)
            for p in sorted(directory.rglob("*")) if p.is_file()}


def compare_npz(left: Path, right: Path) -> bool:
    with np.load(left, allow_pickle=False) as a, np.load(right, allow_pickle=False) as b:
        return a.files == b.files and all(np.array_equal(a[key], b[key]) for key in a.files)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    baseline_hashes = file_hashes(M15_RESULTS)
    baseline_results = json.loads((M15_RESULTS / "benchmark_results.json").read_text(encoding="utf-8"))
    baseline_manifest = json.loads((M15_RESULTS / "dataset_manifest.json").read_text(encoding="utf-8"))
    records = []
    with tempfile.TemporaryDirectory(prefix="m16-m15-backup-") as tmp:
        backup = Path(tmp) / "m15"
        shutil.copytree(M15_RESULTS, backup)
        try:
            for name, module in COMMANDS:
                proc = subprocess.run([sys.executable, "-m", module], cwd=ROOT,
                                      capture_output=True, text=True)
                combined = proc.stdout + ("\n[stderr]\n" + proc.stderr if proc.stderr else "")
                log = OUT / f"{name}.log"
                write_lf(log, combined)
                records.append({"name": name, "module": module, "exit_code": proc.returncode,
                                "status": "PASS" if proc.returncode == 0 else "FAIL",
                                "log": log.relative_to(ROOT).as_posix(), "log_sha256": sha256(log)})
                print(f"{'PASS' if proc.returncode == 0 else 'FAIL'} {module}")
                if proc.returncode != 0:
                    break
            regenerated = OUT / "regenerated_m15_outputs"
            if regenerated.exists():
                resolved_out, resolved_regenerated = OUT.resolve(), regenerated.resolve()
                if not resolved_regenerated.is_relative_to(resolved_out):
                    raise RuntimeError("refusing to replace a path outside the M16 reproduction folder")
                shutil.rmtree(regenerated)
            shutil.copytree(M15_RESULTS, regenerated)
            after = json.loads((regenerated / "benchmark_results.json").read_text(encoding="utf-8"))
            manifest_after = json.loads((regenerated / "dataset_manifest.json").read_text(encoding="utf-8"))
            numeric_keys = ["model_metrics_normalized_K", "parent_bootstrap_uncertainty",
                            "synthetic_distribution_shift_metrics_normalized_K",
                            "minimum_predicted_tensor_eigenvalue_normalized", "rotation_equivariance"]
            baseline_equal = all(after.get(key) == baseline_results.get(key) for key in numeric_keys)
            manifest_equal = manifest_after == baseline_manifest
            dataset_equal = compare_npz(M15_RESULTS / "synthetic_pore_benchmark.npz",
                                        regenerated / "synthetic_pore_benchmark.npz")
            predictions_equal = ((M15_RESULTS / "test_predictions.csv").read_bytes()
                                 == (regenerated / "test_predictions.csv").read_bytes())
        finally:
            # Restore the protected M15 result tree even if a subprocess or comparison fails.
            resolved_results, resolved_m15 = (ROOT / "results").resolve(), M15_RESULTS.resolve()
            if resolved_m15.parent != resolved_results:
                raise RuntimeError("unexpected M15 result path; restoration aborted")
            if M15_RESULTS.exists():
                shutil.rmtree(M15_RESULTS)
            shutil.copytree(backup, M15_RESULTS)

    restored_hashes = file_hashes(M15_RESULTS)
    restored = restored_hashes == baseline_hashes
    verified_json = json.loads((regenerated / "verification.json").read_text(encoding="utf-8"))
    all_pass = all(row["status"] == "PASS" for row in records)
    summary = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "baseline_m15_head": "dc3e55bf5fe80b10616d3c40cee826b166cc3e27",
        "python": sys.version,
        "commands": records,
        "m15_verification": {"status": verified_json.get("status"), "check_count": verified_json.get("check_count")},
        "stored_m15_metrics_reproduced_exactly": baseline_equal,
        "stored_manifest_reproduced_exactly": manifest_equal,
        "stored_npz_arrays_reproduced_exactly": dataset_equal,
        "stored_test_predictions_reproduced_byte_exactly": predictions_equal,
        "m15_results_restored_byte_exactly": restored,
        "m15_baseline_sha256": baseline_hashes,
        "m15_restored_sha256": restored_hashes,
        "overall": "PASS" if all_pass and baseline_equal and manifest_equal and dataset_equal and predictions_equal and restored else "REVIEW_REQUIRED",
        "regenerated_outputs": (regenerated.relative_to(ROOT).as_posix()),
    }
    write_lf(OUT / "run_summary.json", json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: summary[k] for k in ("overall", "m15_verification", "stored_m15_metrics_reproduced_exactly",
                                               "stored_manifest_reproduced_exactly", "stored_npz_arrays_reproduced_exactly",
                                               "stored_test_predictions_reproduced_byte_exactly", "m15_results_restored_byte_exactly")}, indent=2))
    return 0 if summary["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
