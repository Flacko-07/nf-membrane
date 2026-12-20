# M16 Scientific Report

## Scope and evidence class

M16 evaluates the M15 graph models against independently generated synthetic pore networks and the M15 Kirchhoff/Poiseuille solver. No experimental morphology or permeability data were available or used. Consequently, every number in the M16 result bundle is synthetic evidence. It is not validation for aqueous NF/RO supports.

The M15 tree and the validated M2 constitutive engine remain unchanged. M16 code is isolated in `research/m16_tensorial_gnn/`; results and exact M15 reproduction records are in `results/m16/` and `results/reproduction/m16/`.

## Baseline reproduction

At M15 baseline `dc3e55bf5fe80b10616d3c40cee826b166cc3e27`, the 27-check M15 verifier and benchmark both pass. The regenerated benchmark JSON, dataset manifest, NPZ arrays, test prediction CSV and verification JSON match the stored M15 outputs exactly; the wrapper records byte-exact restoration. Held-out relative tensor RMSE is 0.6259 for scalar MPNN, 0.4543 for equivariant MPNN, 0.3896 for the tensorial ensemble and 0.3800 for the validation-selected tensorial member. The isotropic projection oracle is 0.5118. M15's one shifted-domain score of 0.7773 remains a result for that original single synthetic shift, not a general OOD estimate.

## Methods

M16 retrains the scalar, equivariant and tensorial model families using the M15 generator, deterministic seeds and parent-level train/validation/test split. Three tensorial members provide a small ensemble spread estimate. Shift groups each use six fresh parent graphs and are reported separately. Each target tensor is calculated by the independent pore-network solver, not by a learned model. Tensor errors, eigenvalue errors, principal direction error where the largest eigenvalue is separated, and ensemble spread are emitted as JSON.

The graph generator controls graph size, diagonal edge probability, throat scale, anisotropic throat radii and bimodality. Because M15 stores no pore-body radius, pore-volume field, measured tortuosity or explicit porosity, M16 cannot claim a true pore-size or porosity shift; throat radius and throat-volume-fraction are explicitly named proxies. Connectivity remains connected through axial edges in the sparse and dense cases.

## Findings

See `results/m16/m16_results.json` for per-group metrics and training records. Tensorial relative tensor RMSE is 0.559 on the smaller 3³ graph, 0.071 on the larger 5³ graph, 0.304 with sparse diagonals, 0.297 with dense diagonals, 2.205 for small throats, 0.754 for large throats, 0.869 and 0.870 for aligned and rotated strong anisotropy, 0.778 for bimodal throats, and 0.781/2.186 for high/low throat-volume proxies. These six-parent groups show substantial shift dependence; the small-throat result is especially poor. The scalar/equivariant comparisons and full bootstrap intervals are in the JSON. Rotated anisotropy is a separate parent group under seeded proper rotations. Model uncertainty is three-member tensorial disagreement plus parent-cluster bootstrap; it is not calibrated experimental uncertainty.

Controlled sensitivity interventions compare changes in the independent solver tensor. Uniform throat radius changes follow the cylindrical Poiseuille fourth-power law (10% up gives a 46.41% conductance/permeability change when applied to every throat; 10% down gives a 34.39% decrease). Halving all history conductances halves effective K in the homogeneous intervention. Removing optional diagonal links is evaluated while preserving the axial connected backbone. These are causal statements about the specified synthetic solver interventions only; learned-feature association is not thereby causal.

## Continuum mapping

For spatial Darcy flux `q = -(K/mu) grad_x p`, the Piola flux is `Q = J F^-1 q`, while `grad_x p = F^-T Grad_X p`. Substitution gives `Q = -(J F^-1 K F^-T / mu) Grad_X p`, hence `K0 = J F^-1 K F^-T`; inversion gives `K = J^-1 F K0 F^T`. This is the permeability transformation for the chosen flux and gradient measures and includes the deformation Jacobian. M16 verifies the round trip and flux equality numerically for general nonsymmetric deformation gradients.

The coupling probe calls the existing M2 `membrane.layered.Stack` to obtain its scalar closure, then scales a predicted tensor to that scalar trace. On the synthetic probe, graph-only relative tensor error is 0.653 and coupled error is 0.583. This adapter is a synthetic interface experiment. The graph labels and M2 scalar closure are independently constructed closures, not jointly calibrated evidence. M16 therefore makes no claim that coupling improves prediction.

## Deformation and limitations

Affine deformations use M15's edge length and equal-area throat-section map. A separate non-affine probe applies a smooth boundary-vanishing displacement and an explicit local transverse-area approximation; it is kinematic, not a mechanical equilibrium or a continuum constitutive result. Connectivity changes are evaluated separately from geometry. Trajectories include uniaxial compression, biaxial deformation, shear, reversible loading/unloading and an irreversible synthetic conductance-history change. The M15 graph does not resolve changing pore-body shapes, membrane/support interfaces, contact, fluid-structure equilibrium or actual pore closure.

Experimental validation requires pressure-matched 3D loaded morphology, directional aqueous support permeability, measured loaded-state deformation, pore and throat size distributions, connectivity/tortuosity, interface accessibility and measurement uncertainty. Gas-permeability data are not transferred to aqueous NF/RO validation.

Robustness scope remains limited: parent-cluster bootstrap quantifies finite synthetic parent sampling, and the three-member tensorial ensemble reports disagreement. M16 does not provide calibrated extrapolation probabilities, a validated distribution-shift detector, measurement-noise propagation, or a global parameter-identifiability analysis. Those require richer covariates and independent measurements; ensemble spread must not be interpreted as those quantities.

## Reproduction

From the repository root with the M15 Python 3.14 environment:

```powershell
py -3.14 -m research.m16_tensorial_gnn.reproduce_m15
py -3.14 -m research.m16_tensorial_gnn.verify_m16
py -3.14 -m research.m16_tensorial_gnn.run_study
```

M15 regeneration takes several minutes because it trains the benchmark models. The seed, Python/NumPy/PyTorch versions, model training, shift-parent IDs and metrics are recorded in JSON. No external dataset is required.
