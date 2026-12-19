# NF_MEMBRANE research project

This repository studies pressure driven compaction in thin film composite reverse
osmosis membranes. Its active computational engine is the finite strain hyperelastic,
Maxwell and compaction implementation under `core/`, assembled in `membrane/`. The
experimental record keeps Davenport A1 (commercial SW30-XLE) separate from A2
(laboratory PA/PSf on Sepro PS20).

## Start here

- [Final research report](docs/FINAL_RESEARCH_REPORT.md): current findings, evidence
  classes, limitations and next experiments.
- [Source traceability](docs/SOURCE_TRACEABILITY.md): primary sources, equations and
  dataset mappings.
- [Assumption register](docs/ASSUMPTION_REGISTER.md): model choices, identifiability,
  consequences and measurements that would discriminate alternatives.
- [Multiscale research architecture](docs/MULTISCALE_RESEARCH_ARCHITECTURE.md): evidence
  gates for tensorial mechanics, morphology, transport and chemistry/ML.
- [GNN reference audit](docs/GNN_REFERENCE_AUDIT.md): pinned gas-separation reference
  findings and transfer limits for aqueous NF.
- [M10 model discrimination](docs/M10_MODEL_DISCRIMINATION.md): mechanical hierarchy,
  tensorial alternatives and evidence gates.
- [M10 transport discrimination](docs/M10_TRANSPORT_DISCRIMINATION.md): A2 LOO results,
  covariance sensitivity and scalar/tensorial Darcy limits.
- [M10 identifiability report](docs/M10_IDENTIFIABILITY_REPORT.md): observation-rank
  bounds and synthetic recovery-time study.
- [M10 experimental design](docs/M10_EXPERIMENTAL_DESIGN.md): ranked measurements and
  controls needed to separate the remaining models.
- [M11 forward observation model](docs/M11_FORWARD_OBSERVATION_MODEL.md): loaded,
  pressure-hold, residual and recovery operators on the actual layered solver.
- [M11 model-based experimental design](docs/M11_MODEL_BASED_EXPERIMENTAL_DESIGN.md):
  controlled M0/M1/M2 scenarios and the minimum decisive synthetic protocol.
- [M11 identifiability and sensitivity](docs/M11_IDENTIFIABILITY_AND_SENSITIVITY.md):
  forward-model Fisher rank, nullspaces and measurement-noise sensitivity.
- [M11 change ledger](docs/M11_CHANGE_LEDGER.md): baseline, verification and source
  changes.
- [M12 external validation](docs/M12_EXTERNAL_VALIDATION_REPORT.md): independent
  membrane deformation and transport-resistance evidence, with a held-out bulk-support
  comparison.
- [M13 transport discrimination and experimental design](docs/M13_TRANSPORT_DISCRIMINATION_AND_EXPERIMENTAL_DESIGN.md): held-out T0/T1 results, why T2 is not identifiable, and a paired measurement protocol.
- [Milestone completion matrix](docs/MILESTONE_COMPLETION_MATRIX.md): auditable M0–M15 status and project readiness.
- [M13 change ledger](docs/M13_CHANGE_LEDGER.md): implementation scope and verification record.
- [M14 reproduction guide](docs/REPRODUCING_RESEARCH_RESULTS.md): environment setup, full milestone reruns and stored-output comparisons.
- [M14 release checklist](docs/RELEASE_CHECKLIST.md): scientific readiness, source policy and license/citation actions before a public release.
- [M14 change ledger](docs/M14_CHANGE_LEDGER.md): final audit, quality gates and release-preparation commit.
- [M15 scientific report](docs/M15_SCIENTIFIC_REPORT.md): synthetic tensorial pore-network/GNN results, limits and experimental gaps.
- [M15 tensor derivations](docs/M15_TENSOR_DERIVATIONS.md): configuration-aware kinematics, stress maps, work and tangent transformations.
- [M15 graph specification](docs/M15_GRAPH_REPRESENTATION.md): pore graph contract, Kirchhoff solver and affine throat assumptions.
- [M15 GNN architecture](docs/M15_GNN_ARCHITECTURE.md): conventional/equivariant/tensorial models and reproduction configuration.
- [M15 data provenance](docs/M15_DATA_PROVENANCE.md): synthetic benchmark provenance and compatibility audit for existing experiments.
- [M15 change ledger](docs/M15_CHANGE_LEDGER.md): baseline, implementation, test record and remaining gates.
- [Constitutive equation audit](docs/M9_EQUATION_AUDIT.md): derivation to implementation
  checks.
- [Dataset pairing audit](docs/M9_10_DATASET_PAIRING_AUDIT.md): A1/A2 separation.
- [Source register](research_data/literature/source_register.csv): literature and access.

The M9.15 report at `docs/M9_FINAL_REPORT.md` is retained as the detailed audit log.
Its amendment history is subordinate to the consolidated report above where wording
differs. Rejected foam implementations remain under `prototype/quarantine/` and are not
part of the active API.

## Reproduce the verification

The verified environment is Python 3.14.5 with NumPy 2.4.4. The concise setup and
supported command set is in [Reproducing research results](docs/REPRODUCING_RESEARCH_RESULTS.md).
For a complete release-level rerun, use:

```bash
python benchmarks/check_release_docs.py
python benchmarks/m14_release_reproducibility.py
```

The M14 runner executes the M10/M11 long analyses and the M13 reproduction suite,
compares regenerated scientific artifacts with stored versions, and retains
per-command logs under `results/reproduction/m14/` while restoring historical outputs.

## M15 tensorial graph prototype

The M15 models are isolated from `core/` and the active M2 solver. They use optional
PyTorch dependencies (`research/m15_tensorial_gnn/requirements.txt`) and only synthetic
pore networks; they do not constitute membrane validation. Reproduce the independent
tensor/network checks and deterministic graph-learning benchmark from the repository
root with:

```bash
py -3.14 -m research.m15_tensorial_gnn.verify_m15
py -3.14 -m research.m15_tensorial_gnn.train_benchmark
```

Machine-readable synthetic data, provenance, prediction metrics, bootstrap uncertainty
and training environment are written to `results/m15/`.

For A2 transport results, run `benchmarks/calibration/a2_tier2_integration.py`,
`a2_tier2_assessment.py`, `a2_predictive_test.py` and `a2_null_comparison.py` from the
repository root. The benchmark scripts document their inputs and write reproducible
CSV records under `results/calibration/`.

Reproduce the M12 and M13 Danalou resistance comparisons from the tracked Table S3
transcription with:

```bash
python benchmarks/m12_danalou_bulk_resistance.py
python benchmarks/m13_competing_transport_models.py
python tests/verify_m13_transport_models.py
python benchmarks/m13_reproducibility.py
```

M13 outputs are written to `results/m13/`. T0/T1 scores are point comparisons because
the source table does not report replicate counts or uncertainty. T2 is intentionally
not fit: independent state-matched interface-connectivity data are unavailable.

Run the complete M10 suite, including per-command runtimes and logs, on native WSL with
`python3 benchmarks/m10_reproducibility.py --label wsl`, or on Windows with
`py -3.14 benchmarks/m10_reproducibility.py --label windows`. It runs the five core suites, M10
optimization/data checks, standard benchmarks, the full `layered_history.py` benchmark,
and the M10 A2/synthetic/poroelastic analyses. The exact Python/NumPy environment and
each command's exit code are saved under `results/reproduction/m10/`.

Regenerate the unified, provenance-rich A1/A2 long-form data table with
`py -3.14 benchmarks/build_davenport_canonical.py`. It combines the original digitized
and transcribed source tables without changing measurements and preserves state,
uncertainty type, units and per-row source information.

Check its A1/A2 identity and provenance invariants with
`py -3.14 benchmarks/verify_data_contract.py`.

## M11 forward-model design

Run the actual-solver trajectory checks with py -3.14
tests/verify_m11_forward_observation_model.py, generate trajectories with py -3.14
benchmarks/m11_forward_observation_model.py, and run the full finite-difference design
and noise analysis with py -3.14 benchmarks/m11_design_analysis.py. The latter is
CPU-intensive and also runs in the scheduled/manual GitHub Actions workflow; ordinary
pull requests run the supported core, M9, data-contract, M10 and M11 forward-operator
checks. Run all supported local verification commands with
py -3.14 benchmarks/m11_reproducibility.py; it records the exact HEAD, environment,
per-command logs and runtimes under results/reproduction/m11/.

## Evidence boundary

The constitutive identities and numerical contracts are verified against analytical or
independent numerical checks. A2's path length is reconstructed from published inputs
using Ramon et al.'s approximate square array equation and predicts held out A2
permeance rows from one calibration point. Davenport's effective thickness is itself
calculated, so this is not independent experimental validation. The coupled quantitative
A1 mechanics transport model remains unvalidated because the study does not report the
isolated SW30 support properties it would require.

The Davenport supplementary information was not recovered. The source register and
SHA-256 records are under `research_data/`; the original papers are not tracked in this
public repository. Generated ZIP bundles and local recovery archives are also excluded
from version control. Rebuild the transferable review bundle locally with
`py -3.14 benchmarks/make_project_review_bundle.py`; use `--with-pdfs` only when making
a private local bundle from legally obtained source copies.
