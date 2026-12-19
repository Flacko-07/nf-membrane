# Reproducing NF Membrane results

Run commands from the repository root. The verified release environment is Windows Python 3.14.5 with NumPy 2.4.4; `requirements.txt` declares the supported range `numpy>=2.0,<3`. No path under a user's home directory is required.

## Environment setup

PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -c "import sys, numpy; print(sys.version); print(numpy.__version__)"
```

For exact environment reproduction, use Python 3.14.5 and install `numpy==2.4.4`. On Linux or WSL, create/activate a virtual environment and use `python -m pip install -r requirements.txt`; keep NumPy in the declared major-version range. Native WSL Python 3.12 / NumPy 1.26 was used in older compatibility records and is below the current declared dependency.

## Quick verification

```powershell
python tests/verify_core.py
python tests/verify_membrane_base.py
python tests/verify_viscoelastic.py
python tests/verify_compaction.py
python tests/verify_layered.py
python benchmarks/verify_data_contract.py
python benchmarks/verify_m9_final.py
python benchmarks/check_m9_manifest.py
python tests/verify_m10_optimizations.py
python tests/verify_m10_fisher_identifiability.py
python tests/verify_m11_forward_observation_model.py
python tests/verify_m13_transport_models.py
```

## Complete M9–M14 reproduction and stored-output comparison

Run:

```powershell
python benchmarks/check_release_docs.py
python benchmarks/m14_release_reproducibility.py
```

The release runner invokes:

- The M10 Windows runner, including the layered-history benchmark, A2 LOO transport comparison, synthetic identifiability and poroelastic sensitivity.
- The M11 forward trajectory and design-analysis scripts plus the M11 verification runner.
- The M13 runner, including M9 equation audits, M10/M11 tests, the M12 Danalou baseline, and M13 T0/T1 benchmark and assertions.
- Canonical Davenport data regeneration and the provenance data-contract check.
- Local Markdown link verification.

It logs command exit codes, runtimes, output hashes, exact Python/NumPy versions, repository HEAD and worktree state in `results/reproduction/m14/run_summary.json`. Regenerated scientific outputs are compared byte-for-byte with the tracked outputs. If an output differs, the newly generated copy is retained under `results/reproduction/m14/regenerated_outputs/`, the historical artifact is restored, and the mismatch is listed in the summary for review. Timing logs naturally vary and are not treated as scientific-output mismatches. The runner does not rewrite Git history or push changes.

The M9–M13 milestone reports and their original per-milestone logs remain the authoritative historical records. M14's runner adds a fresh release-level reproduction record without replacing them.

## Individual milestone runs

For focused reruns, use the scripts and outputs recorded in:

- M10: `python benchmarks/m10_reproducibility.py --label windows` → `results/reproduction/m10/windows/`.
- M11: `python benchmarks/m11_forward_observation_model.py`, `python benchmarks/m11_design_analysis.py`, and `python benchmarks/m11_reproducibility.py --label release_check` → `results/m11/` and `results/reproduction/m11/`.
- M12: `python benchmarks/m12_danalou_bulk_resistance.py` → `results/m12/`.
- M13: `python benchmarks/m13_competing_transport_models.py`, `python tests/verify_m13_transport_models.py`, and `python benchmarks/m13_reproducibility.py` → `results/m13/` and `results/reproduction/m13/`.

## Evidence and interpretation

The automated scripts verify mathematical identities, solver behavior, data contracts and deterministic calculations. They do not create new experimental validation. M11 outputs are synthetic design/sensitivity analyses. M13 T0/T1 predictions use three held-out Danalou pressure means without reported replicate uncertainty; T2 remains unfit because independently observed pressure-matched interface connectivity is absent. Read `FINAL_RESEARCH_REPORT.md` before interpreting model scores.
