# M10 change ledger

## Baseline and scope

- Baseline commit: `4aa9186f926b06195a2a205679b4d1e75a371a29`.
- Baseline branch: `codex/rebuild-nf-membrane`, tracking `origin/codex/rebuild-nf-membrane`.
- Baseline Windows Git worktree was clean before M10 edits. No push is authorized by
  the M10 directive.
- Reference runtime at baseline inspection: Windows Python 3.14.5 / NumPy 2.4.4;
  native Ubuntu WSL runtime used for CPU profiling and the long benchmark: Python
  3.12.3 / NumPy 1.26.4. Machine: AMD Ryzen 7 4800H, 8 cores / 16 logical CPUs,
  approximately 15.4 GiB physical RAM; WSL reported 9.6 GiB available at inspection.
- The worktree's WSL Git view reports CRLF/LF-only changes for pre-existing CSV/log
  files; `git diff --ignore-space-at-eol` showed no content delta. Windows Git applies
  the repository's working-tree normalization. Those files were not reset or staged.
- The first Windows runner could not read Git metadata through the WSL UNC path. HEAD
  and branch were independently verified afterward as the baseline commit and
  `codex/rebuild-nf-membrane`; the runner now supplies `safe.directory` for future runs.

## Source/code changes

| File | Change | Verification / output |
|---|---|---|
| `core/visco_compaction.py` | Replaced 3×3 diagonal matrix determinant/inverse work inside the confined `_state` with exact scalar neo-Hookean diagonal formulas. Reused the accepted safeguarded-Newton residual at the next iterate. No constitutive equation, Newton tolerance, line-search criterion, flux tolerance or spatial/time resolution changed. | `tests/verify_m10_optimizations.py`: matrix-oracle relative error `7.67e-15`, implicit update max absolute difference `2.22e-16`; generic Newton root/iterations unchanged and residual evaluations 21→16. Controlled 80-step full layered trajectory: max state relative difference `2.18e-13`, flux difference `1.97e-13`, outer iteration counts identical. Runtime: WSL 4.894→1.205 s (4.06×); supported Windows 15.390→3.000 s (5.13×). |
| `benchmarks/verify_data_contract.py` | Requires exactly 9 A1_SW30 + 28 A2 rows; validates finite numeric values, units, nonnegative uncertainties, duplicate keys, states and dataset identities. Separately checks CSV checksum strings, `raw_sha256.txt` record, and actual PDF SHA-256 when that file exists. | Passes before and after regeneration; exact 37 rows. Actual local PDF was present and independently rehashed successfully. |
| `benchmarks/profile_layered_step.py` | cProfile of a representative 80-step loading prefix; records flux outer-iteration counts. | WSL profile before/after: 6.772→1.508 s, 6.36M→1.01M calls; supported Windows profile after: 4.298 s, 1.05M calls, mean/max 9.01/10 flux iterations. Timings are profile-instrumented and not a full benchmark. |
| `benchmarks/compare_layered_optimization.py`, `tests/verify_m10_optimizations.py` | Added independent old-matrix/Newton reference and long-prefix equivalence check. | Controlled same input and settings; no solver branch/iteration changes in the 80-step trace. |
| `benchmarks/m10_a2_discrimination.py` | Added A2-only T0/T2 four-fold LOO and 50k-draw covariance-sensitivity analysis. | Point LOO RMSE 0.28529 vs 0.023866 LMH/bar. Correlation scenarios and outputs in `results/m10/`; SD-scale intervals are not CIs/posteriors. |
| `benchmarks/m10_synthetic_identifiability.py` | Added reduced synthetic reversible-vs-plateau model recovery, withheld recovery windows, finite-difference Jacobian rank/condition, and noise sensitivity. | Synthetic-only results in `results/m10/synthetic_identifiability.json`; not used to fit the membrane engine or empirical datasets. |
| `benchmarks/m10_poroelastic_sensitivity.py` | Added fixed-geometry stress-map sensitivity for alpha 0–1; no deformation solve. | Checks alpha endpoints; output `results/m10/poroelastic_alpha_sensitivity.csv`. |
| `benchmarks/m10_reproducibility.py` | Added timed runner with per-command logs, environment metadata, exit codes and JSON summary; Git metadata capture handles the WSL UNC worktree. | Supported Windows Python 3.14.5 / NumPy 2.4.4: all 18 commands PASS; `layered_history.py` 156.624 s. Native WSL Python 3.12.3 / NumPy 1.26.4: all 18 PASS as a compatibility run, but this NumPy is below `requirements.txt` (`numpy>=2.0,<3`). Logs and timings are under `results/reproduction/m10/{windows,wsl}/`. |

## Documentation changes

- Added `M10_MODEL_DISCRIMINATION.md`, `M10_TRANSPORT_DISCRIMINATION.md`,
  `M10_IDENTIFIABILITY_REPORT.md`, `M10_EXPERIMENTAL_DESIGN.md`.
- Updated `ASSUMPTION_REGISTER.md`, `MULTISCALE_RESEARCH_ARCHITECTURE.md`, and
  `FINAL_RESEARCH_REPORT.md`.
- Updated README links and reproduction instructions.
- Scientific claims distinguish equation derivation, code verification, synthetic
  recovery, A2 within-series prediction, calibration, and independent validation.

## Data and publishing controls

- Source observation tables were not edited. The canonical table was regenerated from
  its traceable input tables and checked before/after.
- No GNN was trained or imported.
- No tensor-valued transport or anisotropic constitutive state was added because the
  current experiments do not identify those quantities.
- No external push or publication was made.
