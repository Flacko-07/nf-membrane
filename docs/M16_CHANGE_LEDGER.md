# M16 Change Ledger

## Baseline and protection

- Baseline HEAD: `dc3e55bf5fe80b10616d3c40cee826b166cc3e27` on `codex/rebuild-nf-membrane`.
- M15 verification and benchmark reproduced exactly; original `results/m15` artifacts restored byte-for-byte by `reproduce_m15.py`.
- M2 source files were not edited. Their initial SHA-256 values are recorded in the task audit: `core/hyperelastic.py` `2f0837f9cbec0463dff012b84cbf5b7e846aba69f364f33af6da9af42096ea77`; `core/viscoelastic.py` `66f6e19bc32a2333e12e2f2f703738863f36846b411446d535e18c4c7431ef3c`; `core/visco_compaction.py` `b72a630857335954e7c50948c1981033d0acd3e464a92b941cc53e0b132698bf`.

## Added implementation

- `research/m16_tensorial_gnn/reproduce_m15.py`: reproducible, restoring M15 baseline runner.
- `research/m16_tensorial_gnn/transport.py`: spatial/reference Darcy permeability and flux mappings.
- `research/m16_tensorial_gnn/deformation.py`: affine reuse, explicitly synthetic non-affine kinematics and independent damage intervention.
- `research/m16_tensorial_gnn/run_study.py`: grouped distribution shifts, model comparisons, solver sensitivities, deformation trajectories and an isolated M2 coupling probe.
- `research/m16_tensorial_gnn/verify_m16.py`: deterministic fast mathematical and M2 interface checks.
- `results/reproduction/m16/`: baseline logs, regenerated archive and exact comparison summary.
- `results/m16/m16_results.json`: machine-readable study outputs (written by the study runner).
- Five M16 reports under `docs/`.

## Verification and known constraints

M15 baseline reproduction: PASS, 27 checks, exact stored metric/array/prediction reproduction and byte-exact output restoration. M16 checks: PASS, including symmetry, positive definiteness, arbitrary 3D affine and non-affine rotation covariance, reference/spatial Darcy mapping, continuity probe, non-affine zero-amplitude agreement and M2 `Stack.step` closure. M16 shift uncertainty is summarized by both a three-member tensorial ensemble and parent-cluster bootstrap intervals.

The first M16 metric run was discarded after review found that predictions were normalized by the M15 permeability scale while solver labels were in SI m². The comparison now converts model outputs to SI before every error calculation; no metrics from that rejected run are used. Sensitivity results include finite-difference learned-model response alongside independent solver response.

No experimental data were supplied. M15 lacks pore-body size, explicit porosity and measured tortuosity inputs; M16 reports throat-based proxies and records this limitation. Non-affine deformation is a sensitivity probe rather than a solved material response. M2/GNN coupling is an interface construction and is not claimed to improve prediction.

No commit or push is part of M16 execution.
