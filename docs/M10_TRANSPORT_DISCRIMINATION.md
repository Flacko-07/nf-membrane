# M10 transport model discrimination

## Observation and notation

For a water permeance `A`, define total hydraulic resistance `Rtot = 1/A` in the
corresponding unit convention. Series contributions add only when the test geometry and
steady-state linear-flux assumptions justify a series model. TFC permeance alone
observes their sum, not each component.

Keep A1 and A2 separate:

- **A1, commercial SW30-XLE:** four loaded composite permeance means and five residual
  support-thickness means (including the zero-pressure reference). Loaded bulk
  porosity, loaded surface porosity and isolated A1 support permeability are absent.
- **A2, lab PA/PSf on Sepro PS20:** four directly observed TFC permeances paired with
  support surface-porosity and pore-radius summaries. The reported effective thickness
  and intrinsic TFC permeance are calculated quantities. They are not independent
  transport observations. Reported covariance is unavailable.

## Candidate transport models

| Model | Equation / assumptions | Parameters that could be inferred | Data gate and status |
|---|---|---|---|
| **T0 constant total resistance** | `A(P)=A0`, equivalent to constant total support+selective resistance during this pressure protocol. This is the minimal no-pressure-effect null. | One mean permeance. | A2 four-point LOO baseline; cannot explain pressure trends if the test points are predictive. This does not locate the changing resistance. |
| **T1 bulk permeability reduction** | Current closure: `phi=1−(1−phi0)/J`; `k=k0 (phi/phi0)^3 [(1−phi0)/(1−phi)]^2`; support resistance `Rs=∫dz/k`. Assumes scalar isotropic permeability and a representative continuum porosity. | Need loaded `J`/bulk porosity and independent `k0` or support transport; then the pressure response could test the closure. | Not identifiable for A1. A2 surface porosity is not bulk porosity. The prior A1 bulk-KC mismatch is conditional on assumed stress, deformation and closure, not a universal falsification. |
| **T2 interfacial path length** | Ramon-Wong-Hoek approximation: `deff=dx+(1−eps_s) r [sqrt(pi/(2 eps_s))−1]`; `Aobs=Aint dx/deff`. Uses square-array geometry and identifies `r` with modal PSD radius. | One shared `Aint` if measured geometry is treated as input. Geometry mapping and covariance are not identified by these data. | A2-only; run four-fold leave-one-pressure-out. A calculated `deff` comparison is a reconstruction, not independent validation. Do not transfer to A1. |
| **T3 mixed series resistance** | `1/Aobs(P)=Rsel(P)+Rsupp(P)+Rinterface(P)`. A component may be constant or pressure-dependent only under an explicit submodel. | From `Aobs` alone, only `Rtot(P)` is observed. The decomposition is unidentifiable if two or more components vary freely. | Requires independently measured support-only permeance, selective-layer contribution and loaded interface/morphology on the same pressure state. |
| **T4 morphology-driven homogenization** | Solve pore-scale Stokes flow on a measured 3D support subvolume and homogenize to `q=−Keff grad(p)/mu`; derive `Keff` from independent flow directions. | One scalar in an isotropic medium; two principal values for known transverse isotropy; six independent values for general symmetric `Keff`. | Not implementable from a modal PSD or surface-porosity mean. Requires representative 3D connectivity/constriction data, boundary-condition checks and same-sample transport validation. |

## A2 leave-one-pressure-out results

`benchmarks/m10_a2_discrimination.py` uses only the four **directly measured** A2
composite permeances and paired reported mean morphology. It excludes Davenport's
calculated effective-thickness and intrinsic-permeance columns from the target. At
each fold, one shared `Aint` is weighted-fit on the other three pressures; the held-out
permeance is predicted from the Ramon-Hoek Eq. 7 geometry. T0 is fit as a constant
permeance from the other three rows.

| Held-out pressure (bar) | Observed (LMH/bar) | T0 predicted | T2 predicted |
|---:|---:|---:|---:|
| 30 | 1.260 | 0.810 | 1.276 |
| 70 | 0.990 | 0.758 | 1.027 |
| 110 | 0.870 | 0.815 | 0.858 |
| 150 | 0.720 | 0.977 | 0.697 |

LOO RMSE is 0.2853 LMH/bar for T0 and 0.02387 LMH/bar for T2 (about 12 times lower
for this four-fold within-series prediction). This says the measured A2 morphology
contains useful predictive signal relative to a constant-permeance null under the
selected approximation. It does **not** validate square-array pores, prove causality,
or constitute an external test: there are four pressure means from one reported system,
the geometry inputs have large SDs, and the held-out fold still shares the same study
and fabrication system.

### Covariance sensitivity

Because porosity-radius covariance is missing, the benchmark propagates the reported
SDs with within-pressure correlation `rho(eps_s,r)=-0.9, 0, +0.9`. It also samples the
observed permeance SD and assumes zero covariance **between pressures for this
sensitivity scenario only**. The SDs describe reported sample spread and `n` is only
reported as `n>=3`; Monte Carlo quantiles are not confidence intervals or posteriors.

Across 50,000 draws per scenario, median LOO RMSE for T2 is 0.126, 0.109 and 0.0867
LMH/bar for those three correlations. T0's median is about 0.288 LMH/bar for all three.
The paired fraction of draws with lower T2 RMSE is 0.937–0.979. In the most uncertain
individual folds, T2 prediction SD is roughly 0.1–0.17 LMH/bar, which is substantial
relative to the measured means. These results warrant reporting covariance as a
sensitivity, not setting it to zero as fact. The raw records are
`results/m10/a2_leave_one_pressure_out.csv`,
`results/m10/a2_covariance_sensitivity.csv`, and
`results/m10/a2_covariance_loo_summary.csv`.

## Tensorial Darcy law and frame checks

For spatial flux relative to the solid,

\[
\mathbf q=-\frac{1}{\mu}\mathbf K_{eff}\nabla_x p,
\]

`Keff` has units m² and must be symmetric positive definite for dissipative Stokes
homogenization under the stated saturated, low-Reynolds-number assumptions. Under a
superposed spatial rotation `Q`, `Keff' = Q Keff Q^T` and flux/gradient rotate with
`Q`; this is the frame-consistency test. The isotropic limit is `Keff=k I`.

If `Q0=J F^{-1} q` is the referential volume flux and
`Grad_X p=F^T grad_x p`, the referential law is

\[
\mathbf Q_0=-\frac{1}{\mu}\underbrace{(J F^{-1}\mathbf K_{eff}F^{-T})}_{\mathbf K_0}\nabla_X p.
\]

`K0` remains positive definite for `J>0` and spatial `Keff` SPD. For spatial isotropic
permeability `kI`, `K0=J k C^{-1}`. A transversely isotropic candidate with known unit
axis `a` is `K=k_perp(I−a⊗a)+k_parallel a⊗a`, requiring two positive coefficients;
general symmetric SPD permeability requires six independent components. The current
through-thickness-only stack measures only the normal response and cannot identify
in-plane coefficients or off-diagonal terms. Retain scalar K until directional
permeation or pore-network evidence justifies more parameters.

## Conclusion

T2 is the best of the two evaluated A2 within-series predictors, but the A1 transport
mechanism remains quantitatively unidentified. T1, T3 and T4 cannot be fairly selected
against A1 with current inputs. The decisive transport dataset pairs loaded support
permeability, loaded surface morphology/connectivity, selective-layer resistance and
composite permeance at the same pressure and time state.

## Sources

- Davenport et al. (2020), [DOI 10.1016/j.memsci.2020.118268](https://doi.org/10.1016/j.memsci.2020.118268); source pairing and calculation limits in [`SOURCE_TRACEABILITY.md`](SOURCE_TRACEABILITY.md).
- Ramon, Wong & Hoek (2012), [DOI 10.1016/j.memsci.2012.05.013](https://doi.org/10.1016/j.memsci.2012.05.013), Eq. (7) approximation.
- Permeability as a symmetric positive-definite homogenized tensor: [Gaudillière et al. (2024), PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11205120/).
- Deformation-dependent anisotropic hydraulic permeability and material/spatial frame transformation: [peer-reviewed finite-deformation formulation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3124784/).
