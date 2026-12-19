# M15 scientific report — tensorial pore-network learning

## Status and evidence boundary

M15 adds an isolated, synthetic research prototype under `research/m15_tensorial_gnn/`. It does not import or modify the active M2 material-point or layered solver. The measured NF/RO repository contains no state-matched 3D pore graph, loaded directional morphology, or pore-scale hydraulic labels. Every M15 graph, deformation variant, conductance, and target in this report is therefore synthetic. No experimental membrane validation is claimed.

The computational checks support tensor conventions, a finite-network hydraulic energy map, and algebraic rotation behavior of the neural tensor outputs. The learned prediction result is a feasibility demonstration on 8 held-out synthetic parent networks. It degrades under a deliberately shifted synthetic test. This does **not** establish a validated M15 membrane predictor, a continuum homogenization theorem, or an improvement to M2.

## Mechanics conventions

Use column vectors and `F` mapping reference to spatial coordinates. With the existing split `F = Fe Fv Fc`, the isotropic compaction factor remains `Fc = exp(-kappa/3) I`. M15 does not replace that law. The module exposes `C=F.T F`, `B=F F.T`, `E=(C-I)/2`, `L=Fdot F^-1`, `d=sym(L)`, and `w=skew(L)`. It distinguishes the material stress `S=F^-1 P`, Kirchhoff stress `tau=P F.T`, Cauchy stress `sigma=tau/J`, and Mandel stress `M=F.T P`.

For an objective hyperelastic energy, `P=dPsi/dF`; isotropy gives symmetric `S`, `M`, `tau` and `sigma` while `P` need not be symmetric. The verified material derivative is `A_iJkL=dP_iJ/dF_kL`. The pushed-forward derivative is `c_ijkl=J^-1 F_jJ F_lL A_iJkL`; it is explicitly not the complete tangent for an objective spatial stress-rate update. Power checks compare `P:Fdot = S:Edot = J sigma:d`.

An exploratory transversely isotropic fiber energy is implemented separately:

`Psi = Psi0(F) + k1/(2 k2) [ exp(k2 <I4-1>_+^2) - 1 ]`, where `I4=a0.C.a0`.

Its fiber stress follows `Pf=2 k1 <I4-1>_+ exp(k2 <I4-1>_+^2) F (a0 outer a0)`; the `k2=0` energy limit is `k1/2 <I4-1>_+^2`. Reference stress, energy derivative, objectivity and transverse material symmetry were checked. The law is a synthetic example, is not calibrated, and has not been shown polyconvex or experimentally admissible for a commercial membrane. It is not connected to M2.

## Pore graph and hydraulic map

The synthetic graph has pore-body nodes and undirected throat edges. Node channels are normalized degree and boundary membership. Edge scalar channels are log conductance, log length, log radius and the explicitly synthetic history factor. Spatial edge directions are separate equivariant vectors. There are no polymer chemistry or PA/support interface graphs because the repository lacks actual structures and independently measured interface features.

For an edge with cylindrical radius `r`, length `L`, viscosity `mu`, pressure difference `Delta p`, use `G=pi r^4/(8 mu L)` and `qij=G(pi-pj)`. Interior pressures solve the graph Laplacian so `sum_j qij=0`. For deformation, `x=F X`, edge length becomes `|F dX|`, and an equal-area circular throat approximation uses `r'=r sqrt(J |F^-T n0|)`. Returning `F` to identity restores that affine geometry; a separate seeded 0.35 conductance multiplier on 8% of throats persists in the synthetic post-compaction-unloaded state.

The effective network tensor is reconstructed by energy solves: `sum_e G_e (Delta p_e)^2 = (V/mu) g.K.g` for affine cell-boundary pressure `p=-g.x`. Three basis gradients and three pairwise sums identify the symmetric tensor. This is a well-defined finite-network Dirichlet effective coefficient for the stated cell and boundary condition. It is not by itself a representative-volume convergence study or a proof of continuum homogenization. The Poiseuille approximation omits noncircular throats, entrance losses, slip, surface chemistry, inertia, unresolved variability and electrochemical effects.

## Synthetic benchmark and model comparison

The generator creates independent 4-by-4-by-4 cubic parent graphs with seeded throat-radius variability, optional face-diagonal edges, two affine deformation states, a damaged loaded state and a damaged unloaded state per parent. Group splitting is by the parent graph, so no deformation/history variant of a test topology appears in training. The fixed seed is 1515. See the machine-readable [`dataset_manifest.json`](../results/m15/dataset_manifest.json) for exact counts and split IDs.

The local run used Python 3.14.5, NumPy 2.4.4, SciPy 1.17.1 and PyTorch 2.13.0.dev20260516+cu132. It was intentionally run on CPU with one Torch thread and deterministic algorithms; CUDA was available but was not used. Metrics are on normalized `K/(1e-16 m^2)` and the held-out set contains parent graphs not used for fitting or validation.

| Model | Held-out relative tensor RMSE | Trace relative RMSE | Meaning |
|---|---:|---:|---|
| Conventional scalar MPNN | 0.626 | 0.419 | Predicts `k I`; cannot represent anisotropy. |
| Equivariant tensor MPNN | 0.454 | 0.150 | One seeded run; strict tensor covariance by construction. |
| Tensorial MPNN, mean of 3 seeds | 0.390 | 0.148 | Three independently initialized members. |
| Tensorial MPNN, member selected on validation | 0.380 | 0.158 | Lowest validation loss; test labels were not used for selection. |
| Isotropic projection of true test tensors | 0.512 | approximately 0 | Oracle diagnostic, not a predictive model or an M2 result. |

For the validation-selected tensorial member, a 1000-replicate cluster bootstrap over the 8 test parents gives a 95% interval of 0.221–0.462 for relative tensor RMSE (median 0.380). This interval reflects only sampling of these synthetic parent graphs, not measurement uncertainty or full model uncertainty. The standard deviation across the three tensorial seed predictions is retained in the prediction CSV and JSON. The tensorial ensemble and validation-selected model outperform the scalar/equivariant baselines and the oracle isotropic projection on this fixed synthetic distribution; the small parent count and one split still limit the conclusion.

All three neural outputs are symmetric positive definite by parameterization: a positive isotropic term plus nonnegative weighted edge dyads. Numerical trained-model rotation errors are below `5e-7` relative. The neural equivariance test exercises superposed rotations of the same input graph; it does not establish accuracy under new experimental morphologies.

An additional 8-parent synthetic distribution-shift test uses larger throats and stronger transverse compression. The validation-selected tensorial model's relative tensor RMSE rises to 0.777. That is a clear extrapolation limitation, not a successful generalization result. Dataset size, only 8 held-out parents, a single fixed split, limited graph families and the chosen Dirichlet boundary condition prevent broad claims.

The three tensorial members each ran 120 epochs in about 62–63 seconds. Across the full run, the Windows process peak working set was 1,095,155,712 bytes (about 1.02 GiB); the pre-dataset/import baseline peak was 628,432,896 bytes. These are host-specific process measurements, not GPU memory or a scaling estimate for image-scale pore graphs.

## M2 comparison and experimental data gap

M2 remains the validated scalar constitutive/layered reference and is unchanged. The conventional scalar MPNN is an isotropic prediction baseline, not an M2 simulation. The isotropic projection row uses the true test tensor and is only a diagnostic. A quantitative M2-versus-graph comparison is not scientifically identified until the graph output is connected to M2's scalar permeability closure with independently measured morphology and matched transport labels. No such coupling is introduced here.

Existing source records provide bulk support resistance, surface porosity, post-unloading thickness, surface OCT intrusion and separate dry loaded support images. They do not provide the same specimen's state-matched three-dimensional throat connectivity, loaded deformation, aqueous support permeability tensor, selective-layer/interface graph and composite transport with uncertainties. The commercial membrane chemistry is not specified sufficiently to construct a molecular graph. Gas transport labels are not used.

## Verification

`verify_m15.py` passes 27 checks covering tensor symmetry/positive-definiteness, nonpositive-J rejection, objectivity and material invariance, stress-energy derivative agreement, major symmetry and rotation covariance of the material/spatial tangent, work conjugacy, transverse material symmetry, the analytic cubic network result, interior/global mass balance, `r^4` conductance scaling, viscosity cancellation, network tensor covariance, group-split disjointness, GNN tensor symmetry/positivity and rotation laws.

The current successful criteria are limited to those mathematical/synthetic checks and within-distribution synthetic topology testing. Experimental compatibility, robust seed-independent learning, shifted-distribution accuracy, actual homogenization convergence and a quantitative M2 coupling remain open. The next decisive work is state-matched loaded 3D morphology plus independent support transport and mechanical measurements with uncertainty, followed by repeated parent-level validation across membrane families.
