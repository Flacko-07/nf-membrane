# M16 Generalisation Report

## Evaluation design

The M15 model families are trained from deterministic synthetic data with parent graph grouping. Every deformation of one parent remains in one partition. M16 shift groups use new, distinct parent IDs, six parents each, and each metric is calculated against a fresh Kirchhoff/Poiseuille solver target. No test group selects an epoch or model. Model training records, held-out parent IDs, absolute/relative tensor RMSE, eigenvalue errors, direction errors and ensemble spread are stored in `results/m16/m16_results.json`.

## Controlled shifts

Separate groups vary graph size (3³ and 5³), diagonal connectivity probability (0 and 0.75), throat radius (half and approximately double), throat anisotropy and orientation, bimodal throat radii, and throat-volume-fraction proxy. The sparse network remains connected by the axial lattice. The M15 feature schema has no pore-body size or explicit porosity, so true pore-size and porosity generalisation cannot be tested with this representation. No result is presented as if those missing fields were measured.

## Interpretation

Per-group metrics must be compared rather than pooled into a single OOD score. The JSON is the canonical numeric record and preserves all model/shift combinations. Direction error is omitted when the top two truth eigenvalues are within 5%, since a principal direction is then poorly defined. The ensemble disagreement is a three-member synthetic spread, not a calibrated predictive interval. Six parent clusters per shift give a limited synthetic sample and do not support broad population claims.

No validated shift detector or measurement-noise model is available in this synthetic setup. Parent bootstrap quantifies resampling of the six generated graphs; it does not account for experimental uncertainty or model misspecification.

The original M15 shifted-domain relative RMSE of 0.777 is retained as the M15 benchmark observation. M16 expands the shift matrix; it does not retroactively imply a mechanistic interpretation of that one score.

In M16, tensorial relative tensor RMSE ranges from 0.071 on the 5³ graph group to 2.205 on small throats. The low throat-volume proxy is also poor at 2.186, while the high proxy is 0.781. These results indicate substantial sensitivity to the generated distribution and should be read together with six-parent bootstrap intervals in the result bundle. The unusually low 5³ error does not establish broad size generalisation from one graph resolution and six synthetic parents.

## Reproduction

Run `py -3.14 -m research.m16_tensorial_gnn.run_study` from the root. The script sets deterministic PyTorch algorithms, fixed seeds and writes the complete results bundle. Synthetic-only status and missing morphology covariates are included in that bundle.
