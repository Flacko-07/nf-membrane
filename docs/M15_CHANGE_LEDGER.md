# M15 change ledger — tensorial graph mechanics and transport prototype

## Baseline and protection

- Repository: `~/nf_membrane`.
- Branch: `codex/rebuild-nf-membrane`.
- Baseline HEAD: M14 `997a3403befe4759fb8ab881cd665b480cac2ef3`.
- Baseline worktree was clean.
- `core/hyperelastic.py`, `core/viscoelastic.py` and `core/visco_compaction.py` remain unchanged. M2 equations and solver interfaces remain intact.
- New code is confined to `research/m15_tensorial_gnn/`; documentation and results are M15 additions.

## Implementation

- Configuration-aware tensor kinematics, stress conversions, work identity, complex-step material tangent and push-forward tangent in `mechanics.py`.
- Exploratory transverse-isotropic tension-only fiber energy and analytical stress in `anisotropy.py`; explicitly synthetic and not wired into M2.
- Affine pore graph and equal-area throat deformation, cylindrical Poiseuille conductances, Kirchhoff pressure solution and energy-derived symmetric permeability tensor in `pore_network.py`.
- Conventional scalar, rotation-equivariant tensor and tensor-state message-passing networks in `models.py`, using PyTorch native aggregation without PyG/e3nn.
- Seeded graph generator, explicit loaded/damaged/unloaded variants, parent-level split IDs and no-pickle NPZ dataset in `data.py`.
- Full deterministic training/evaluation/cluster-bootstrap/distribution-shift runner in `train_benchmark.py`.
- Independent mathematical, analytical network-flow, transformation, positivity and group-split checks in `verify_m15.py`.

## Verification result

Environment: Windows 11; Python 3.14.5; NumPy 2.4.4; SciPy 1.17.1; PyTorch 2.13.0.dev20260516+cu132. Training was CPU-only with one Torch thread and deterministic algorithms; CUDA was available. Process peak working set was 1,095,155,712 bytes; the pre-dataset/import baseline peak was 628,432,896 bytes.

- `py -3.14 -m research.m15_tensorial_gnn.verify_m15`: **27 checks passed**. Key maximum errors: isotropic stress/objectivity ~1e-15, work conjugacy 0, analytic cubic network relative permeability error 1.6e-15, spatial tangent rotation ~1.3e-14, trained GNN rotation <4.6e-7 relative.
- Synthetic benchmark: 48 independent parent networks × 4 states = 192 examples; grouped splits 128 train / 32 validation / 32 test, with 8 parent graphs in the held-out test.
- Held-out relative tensor RMSE: scalar MPNN 0.626; equivariant MPNN 0.454; tensorial 3-seed mean 0.390; tensorial member selected by validation only 0.380. Cluster-bootstrap 95% interval for selected member: 0.221–0.462 over 8 test parents.
- Shifted synthetic topology/radius/deformation set: selected tensorial relative tensor RMSE 0.777. This documents weak extrapolation and is not experimental validation.
- Canonical measured data and all pre-M15 results are unchanged. M15 artifacts are under `results/m15/`.

## Scientific limitations and open work

- No real membrane pore graphs, loaded 3D morphology, directional aqueous permeability tensors, molecular identity or independently measured interface features were available. All training labels are synthetic network solves.
- Poiseuille edges and affine equal-area throat sections are assumptions; boundary-size convergence and non-affine pore closure are not established.
- Only one parent-level split and eight held-out synthetic parent graphs were used. The bootstrap is not a measurement-error interval.
- M2 was preserved and not invoked for an apples-to-apples numerical comparison; the isotropic true-tensor projection is an oracle diagnostic, not an M2 result.
- No claim of experimental validation, continuum homogenization proof or production-model readiness is made.

## M15 files

Implementation: `research/m15_tensorial_gnn/__init__.py`, `mechanics.py`, `anisotropy.py`, `pore_network.py`, `models.py`, `data.py`, `train_benchmark.py`, `verify_m15.py`, `requirements.txt`.

Documentation: `docs/M15_SCIENTIFIC_REPORT.md`, `M15_TENSOR_DERIVATIONS.md`, `M15_GRAPH_REPRESENTATION.md`, `M15_GNN_ARCHITECTURE.md`, `M15_DATA_PROVENANCE.md`, this ledger, and the M15 links in `README.md`/`MILESTONE_COMPLETION_MATRIX.md`.

Machine results and generated data: `results/m15/benchmark_results.json`, `dataset_manifest.json`, `synthetic_pore_benchmark.npz`, `test_predictions.csv` and `verification.json`; provenance summary: `research_data/metadata/m15_dataset_provenance.csv`.

No push is performed by M15. This experimental prototype is intended for a local commit only; review its scientific and data limitations before considering any public push.
