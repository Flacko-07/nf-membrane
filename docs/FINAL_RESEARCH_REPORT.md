# NF Membrane — final research report

**Scientific readiness: B — computationally complete for the implemented analyses; independent experimental validation remains required.** The evidence supports a verified finite-strain and layered-transport research framework, not a uniquely calibrated or independently validated A1 membrane model. The milestone audit is in [`MILESTONE_COMPLETION_MATRIX.md`](MILESTONE_COMPLETION_MATRIX.md); the M14 release audit is in [`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md).

## 1. Research question

The project asks how pressure-driven finite-strain deformation, viscoelastic relaxation and irreversible compaction can change transport through thin-film composite nanofiltration and reverse-osmosis membranes, and which parts of that description are supported by observations. The central unresolved question is whether measured support compaction predicts composite water-permeance loss, or whether additional selective-layer or support-interface resistance is needed.

## 2. Constitutive model and numerical implementation

The protected active engine uses the multiplicative split

`F = F_e F_v F_c`, with `F_c = exp(-kappa/3) I`.

Its stored energy is an equilibrium and nonequilibrium compressible hyperelastic energy plus isotropic hardening, `Psi = Psi_0(sF) + Psi_0(sF F_v^-1) + H_c kappa^2/2`, where `s = exp(kappa/3)`. The Maxwell variable has an isochoric, deviatoric driving flow; the scalar irreversible compaction rate is driven by the energy-derived force and is bounded by `kmax`. The one-dimensional confined update solves the implicit material response. `membrane/layered.py` couples material points through effective stress and a scalar porosity/permeability closure to series Darcy resistance.

The layered solver resolves through-thickness variation. It does not resolve three-dimensional pores, directional permeability, selective-layer defects, support-interface connectivity, module concentration polarization, fouling or scaling. A scalar foam diagnostic and rejected foam implementations are not the active constitutive engine. **No M14 or M13 changes modify `core/`.**

## 3. Experimental datasets and source provenance

| Dataset/source | Architecture and observations | Evidence boundary |
|---|---|---|
| Davenport et al. (2020), [DOI](https://doi.org/10.1016/j.memsci.2020.118268) | A1 is commercial SW30-XLE PA/PSf TFC. Figure 1B support thickness is post-unloading; permeance is measured under hydraulic pressure. PALS reports no irreversible PA free-volume-radius change for the studied protocol. A2 is a separate laboratory PA/PSf TFC on Sepro PS20. | A1 has no isolated support permeability or loaded support morphology. A2 reported geometry can reconstruct a calculated effective thickness, not provide an independent target or a parameter transfer to A1. Davenport SI remains missing. |
| Xu et al. (2024), [DOI](https://doi.org/10.1021/acs.est.4c01639) | Competing reversible viscoelastic/Kelvin–Voigt interpretation and material/source conditions recorded in the data audit. | The equations return to the initial state on full unloading; they do not provide an irreversible-set law. |
| Ding et al. (2024), [DOI](https://doi.org/10.1021/acs.est.4c05865) | Dry DMA/EIS/SEM layer-sensitive compaction of multilayer NF/RO membranes up to 300 psi. | Supports backing and interlayer deformation mechanisms, but does not measure water permeance and cannot validate 150-bar transport. |
| Ranieri et al. (2024), [DOI](https://doi.org/10.1016/j.desal.2024.118037) | OCT tracks membrane-surface and permeate-spacer deformation under 0–55 bar RO operation. | Surface intrusion is not through-thickness support strain or support permeability. Full-text measurement details remain access-limited in this review. |
| Wu et al. (2025), [DOI](https://doi.org/10.1021/acs.estlett.5c00529) | Commercial BWRO/SWRO/HPRO wet transport and separate dry loaded microscopy/XCT protocols to 120 bar. | The transport and morphology series are not same-state paired data; voxel size and scalar pore-size distributions do not establish nanometre hydraulic connectivity. This source is distinct from the other Wu DOI in the register. |
| Danalou et al. (2026), [DOI](https://doi.org/10.1021/acs.est.6c02708) | Veolia AD seawater TFC; measured composite permeance, strain-corrected support permeance and surface porosity at 0/55/80/100 bar. | The disconnected-nodule fraction Q is fitted to the composite permeance at each pressure. The proposed interfacial disconnection is not a direct observation. The paper's 150-bar TFC value lacks a matching Table S3 support value. |

The machine-readable source register and source access records are under `research_data/`. External papers are not tracked in the public tree; provenance links and checksums for supplied source material are recorded. A1, A2, Veolia AD, and the other published membranes remain separate systems and sample states.

## 4. What has been demonstrated

### Mathematical verification

Analytical and independent numerical checks cover reference-state stress, objectivity, isotropy, derivatives of energy/stress, the confined limit, Maxwell dissipation, compaction bounds and evolution, and the layered solver contracts. M9 reports 26/26 constitutive audit probes passing with no not-run rows. M10 checks the scalar solver optimization against an independent retained matrix/Newton reference without changing equations.

### Numerical verification

The supported tests verify core and layered behavior, solver failure handling, data contracts, constitutive audit, optimization equivalence, Fisher-rank handling and M11 forward-observation operators. The M8 time/cell refinement records convergence for its selected synthetic benchmark, while peak local compaction remains more grid-sensitive than the integrated permeance. M10/M11 reproduction logs preserve runtime and command-level results.

### Internal computational comparisons

- For A2, the one-calibration-point Ramon–Hoek square-array geometry predicts the four within-series held-out permeance points better than a constant-permeance null (LOO RMSE 0.02387 vs 0.28529 LMH/bar). This is not an external validation: it uses one study, approximate geometry, and missing input covariance.
- M11 runs M0/M1/M2 through the actual layered solver and evaluates candidate observations and Fisher sensitivity under declared synthetic scenarios/noise assumptions. These results guide experiments; they are not measured membrane behavior or parameter estimates.
- M13 compares Danalou T0/T1 on three held-out pressures. T1 improves the score but retains systematic error, as reported below.

### Independent experimental validation

The literature provides independent mechanism-level measurements: dry layer-resolved compaction, wet module surface intrusion, high-pressure transport, and measured support resistance/morphology. It does **not** provide paired, state-matched measurements sufficient to validate the project's coupled finite-strain M2 mechanics/transport parameters on A1. No A1 constitutive parameter is claimed experimentally calibrated.

## 5. Model discrimination and identifiability

The eight-parameter confined `FullParams` model is not identifiable from A1's small number of residual thickness/permeance observations. A1 support thickness is residual after unloading; composite permeance is measured under pressure. Elastic moduli, Maxwell times, compaction parameters, hydraulic stress mapping, loaded support strain and transport partition cannot be uniquely recovered from those separate states. A2 cannot fill that gap because it is a different membrane.

M10's actual-solver Fisher calculation covers four grouped support parameters, not the full eight-parameter material record. Full-state synthetic observations improve local rank/conditioning relative to loaded permeance-only or residual-only observations, but remain scenario-dependent. The M11 minimum design's 3-sigma separation is a synthetic model-discrimination result under assumed measurement noise; it does not establish that real instruments achieve that noise or that actual membranes follow the tested parameter scenarios.

## 6. M12–M13 transport-resistance analysis

The simplest resistance nulls use the Danalou Veolia AD Table S3 values. All permeance values have units LMH/bar; the 0-bar point calibrates each model and 55/80/100 bar are held out.

| Pressure | Observed TFC | T0 constant-composite | T1 constant PA + measured support |
|---:|---:|---:|---:|
| 0 bar (calibration) | 2.440 | 2.440 | 2.440 |
| 55 bar | 1.710 | 2.440 | 2.358 |
| 80 bar | 1.440 | 2.440 | 2.161 |
| 100 bar | 1.240 | 2.440 | 1.965 |

T0 held-out RMSE is 0.9955 LMH/bar (MAPE 69.6%); T1 RMSE is 0.6987 LMH/bar (MAPE 48.8%). T1 overpredicts all three observed values by 37.9%, 50.1% and 58.4%. This rejects the **constant-selective-layer plus measured-support** baseline for this series; it does not prove an interface mechanism. The table has no reported replicate count or uncertainty, so these are deterministic point metrics, not statistical model-selection evidence.

The full paper attributes a fraction of loss using its own multi-mechanism resistance model. The M9 audit, M12 one-point series-resistance check and M13 T0/T1 errors use different quantities/assumptions and must not be conflated with that attribution. Surface porosity or pore diameter alone does not establish connected PA/support pathways. A pressure-specific Q fitted to reproduce the same transport data cannot be used as independent morphology input. Therefore T2 (morphology-informed interface resistance) has no independently calibrated regressor and is not fit; T3 additional physics is not justified. The exact equations, machine-readable outputs and source locations are in [`M13_TRANSPORT_DISCRIMINATION_AND_EXPERIMENTAL_DESIGN.md`](M13_TRANSPORT_DISCRIMINATION_AND_EXPERIMENTAL_DESIGN.md) and `results/m13/`.

## 7. Experiment needed to move beyond category B

The decisive dataset is a same-lot paired pressure/time series that measures intact-TFC permeance and loaded surface geometry, matched support-only permeability, support thickness/porosity, and three-dimensional PA/support accessibility at the same state. Include pressure holds and post-unloading recovery, independent coupon replicates, blinded segmentation/registration error, pressure and feed chemistry, and covariance. Use OCT for micron-scale loaded surface position and spacer intrusion; it cannot see the interface. Use cross-sectional SEM for local layers, not 3D connectivity; use FIB-SEM/electron tomography or equivalent validated nanoscale 3D imaging for contact/connectivity; micro-XCT only for larger-scale support structure. PA removal to measure support flow requires adjacent matched coupons because removal destroys the interface.

The M13 protocol proposes a six-block variance-estimation pilot, then power the confirmatory paired sample size from measured variance and a preregistered effect. It sets instrument repeatability targets explicitly as prospective constraints rather than published capabilities. Fit T0/T1 first, reserve a pressure and coupon block as external holdouts, and permit T2 only if an independently measured interface descriptor predicts held-out permeance beyond T1. Category A would require that independent paired validation and parameter uncertainty bounds; the present evidence is not enough.

## 8. Limitations and next work

1. No quantitative A1 loaded mechanics/transport validation; no isolated SW30-XLE support permeability or pressure-matched interface accessibility.
2. Davenport supplementary information remains missing, including original effective-thickness and recovery details.
3. Danalou Table S3 lacks reported `n`, standard errors and covariance; its interface Q is fitted. The 150-bar support branch is absent.
4. A2 within-series prediction is not an external membrane validation; morphology geometry and covariance remain assumptions.
5. M11 model separation and Fisher results use synthetic parameters and assumed noise, not measured instrument performance.
6. Scalar isotropic transport cannot describe pore connectivity, anisotropy, module-scale pressure/concentration fields or defects.
7. Repository code has no declared software license or citation metadata at this audit. See [`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md); the project should not claim a reuse license until the owner selects one and confirms authorship/citation details.

## 9. Reproduction and release state

Use [`REPRODUCING_RESEARCH_RESULTS.md`](REPRODUCING_RESEARCH_RESULTS.md) for environment setup, complete M9–M14 reproduction, output comparison and test commands. The automated release runner isolates regenerated outputs, logs comparisons with stored results, and restores historical result files. The release audit checklist records source attribution, licensing and any remaining release blockers.

**Final scientific assessment: B — computationally complete, experimental validation still required.** The project is a research-software release candidate, not a validated A1 membrane predictor. The one experiment that materially changes this classification is pressure/time-matched independent measurement of support resistance, loaded deformation and 3D PA/support connectivity with held-out coupon/pressure prediction.
