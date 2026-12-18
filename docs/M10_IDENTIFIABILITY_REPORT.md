# M10 identifiability report

## Scope

This report distinguishes structural identifiability (uniqueness with ideal exact
observations under a specified model) from practical identifiability (finite precision,
noise, sampling and model discrepancy). No Bayesian parameter posterior is reported:
priors for the membrane-specific constitutive values are not justified by the current
record. Numerical optimization of a curve would not create missing observation
operators.

## Observation inventory and parameter bounds

| Dataset / response | Independent observations for this question | Parameters / hidden inputs | What follows |
|---|---:|---:|---|
| A1 residual support thickness | Five post-unloading residual means including the zero-pressure reference; four higher-pressure residual measurements. Their differences from reference supply at most four independent pressure-response contrasts. | Current M2 has 8 `FullParams` constants, plus unreported local skeleton stress mapping, recovery time and layer state. | The mechanical sensitivity matrix has rank at most 4 for the four residual contrasts (or 5 if the reference is treated as independent); it cannot identify all 8 constants. No exact pressure/time observation operator was available for the earlier report. |
| A1 loaded composite water permeance | Four pressure means. | Selective-layer, support and interface resistances; loaded support strain/morphology are missing. | Only total composite permeance at each pressure is observed. Series contributions and a coupled deformation mechanism are not separately identifiable. |
| A1 joint mechanics + permeance | Two response types, but thickness is residual and permeance is loaded. | A cross-state evolution operator plus response-specific resistances. | Pairing them as same-state observations would be invalid. Joint parameter rank cannot be claimed from these data. |
| A2 surface morphology | Four compacted levels of surface-porosity and modal-radius summaries, with SDs. | Geometry and covariance; no measured stress/deformation pairing. | Constrains morphology summaries, not bulk strain, a tensorial fabric, or the M2 mechanical constants. |
| A2 direct TFC permeance | Four directly observed means. | T0 has one constant permeance; T2 has one shared `Aint` if its geometry is accepted as known. | Each is estimable as a one-parameter response under its own assumptions; 4 means are too few to independently validate the assumed T2 geometry or separate mixed resistances. |
| A2 calculated effective thickness / intrinsic permeance | Four rows, but calculated from source morphology/transport quantities. | Derived observation operator. | These are not additional independent response equations and are excluded from rank/count claims. |

Parameter counts are lower bounds on the actual inference problem: layer-specific
properties, initial states, stress partition and measurement discrepancy would add
unknowns. A numerical optimum for 8 constants from a 4-point curve can exist because
the optimizer selects one point on a non-unique valley; it is not identification.

## Sensitivity and rank calculations

For the actual mechanistic M2/A1 problem, a numerical sensitivity matrix is not
reported: local effective stress, loading duration, recovery time, and loaded thickness
are not given, so any Jacobian would encode invented inputs. The rigorous data-only
upper bound is the row-count bound above. This prevents presenting a synthetic
parameterization as an A1 identifiability result.

The A2 T0/T2 comparison is separately quantified in
`benchmarks/m10_a2_discrimination.py`. It fits only the shared T2 intrinsic permeance
from the other three pressures in each fold and evaluates the held-out pressure. The
four-fold within-series RMSE is 0.2853 LMH/bar for T0 and 0.02387 LMH/bar for T2. In
50,000 SD-scale Monte Carlo draws, varying within-pressure porosity-radius correlation
from −0.9 to +0.9 gives median T2 LOO RMSE 0.126 to 0.0867 LMH/bar; T0 remains about
0.288. These are sensitivity distributions, not posterior probability or external
validation. Cross-pressure covariance is unavailable and is set to zero only for that
scenario.

## Synthetic structural-identifiability experiment

`benchmarks/m10_synthetic_identifiability.py` defines two reduced responses:

\[
M1: r(P,t)=A(P)e^{-t/\tau},\qquad
M2: r(P,t)=A(P)e^{-t/\tau}+C_\infty(1-e^{-P/P_c}).
\]

These are observation signatures for reversible relaxation and a plateau-plus-relaxation
response. They are **synthetic only** and do not replace `core.visco_compaction` or use
Davenport measurements. A finite-difference Jacobian in log parameters is evaluated
at known synthetic values; rank uses singular values above `1e-8` of the largest.

| Design | Observations | M2 free values | Local Jacobian rank |
|---|---:|---:|---:|
| 2 pressure levels × one recovery time | 2 | 5 | 2/5 |
| 4 pressure levels × one recovery time | 4 | 7 | 4/7 |
| 2 pressures × five recovery times | 10 | 5 | 5/5 |
| 4 pressures × five recovery times | 20 | 7 | 7/7 |

The rank-deficient one-time designs have nullspace directions mixing each pressure
amplitude with the common relaxation and plateau parameters. Their individual local
parameter uncertainties are unbounded; no finite parameter-wise CRLB is reported from
a pseudoinverse. The explicit singular vectors and nullspace loadings are saved in
results/m10/synthetic_identifiability.json.

At the full-rank 4-pressure/5-time design, the synthetic condition number is 17.55.
With noise SD 0.003 in normalized compaction, the full-rank log-parameter CRLB SDs are
approximately 0.037–0.110. Increasing noise to 0.03 raises them to 0.367–1.10 log
units, even though algebraic rank remains 7/7. Rank alone is not practical
identifiability. The 2-pressure/5-time case is separately full rank (5/5, condition
number 23.76); its noise-scaled CRLBs also increase ten-fold when noise rises ten-fold.

The synthetic data were generated from M2 with `tau=1800 s`, `Cinf=0.12`,
`Pscale=70 bar`, and independent noise SD 0.003. Fitting at 0, 300, 1800 and 3600 s
recovered `tau=2228 s`, `Cinf=0.104`, `Pscale=56.9 bar`; on held-out 7200, 28800 and
86400 s, RMSE was 0.00504 for M2 and 0.06743 for M1. This demonstrates the value of
long recovery windows in this particular synthetic model. It does not mean actual
NF-Membrane parameters are recoverable at those noise levels.

## Parameters by status

| Quantity | Status from available measurements | Reason |
|---|---|---|
| M2 elastic moduli `mu_eq`, `lambda_eq` | Not separately identified for A1 or A2 | No loaded stress-strain curve or known pressure-to-skeleton-stress field. |
| M2 Maxwell moduli / `eta_D` | Not identified | No time-resolved loading, dwell or recovery data. Several combinations can produce the same single-path response. |
| M2 compaction hardening `H_c`, viscosity `eta_k`, bound `kmax` | Not separately identified | Residual thickness alone gives a few path endpoints; no measured in-load kinematics or rate response. |
| Biot/effective-stress coefficient `alpha` | Not identified | No local pore pressure, drained/undrained pair, or skeleton stress measurement. |
| Scalar support `k0` / porosity closure | Not identified on A1 | No A1 isolated support transport and no loaded bulk porosity. |
| A2 `Aint` under fixed T2 geometry | Estimable conditionally | One-parameter equation with four direct permeance means; geometry and covariance assumptions remain. |
| T2 pore-shape correspondence and covariance | Not estimated | `R1=modal PSD radius` is a mapping assumption; covariance absent. |
| Directional compaction/fabric or tensor K | Not identified | No directional strains, rotated tests, or independent directional permeability. |

The first essential new measurement is simultaneous loaded deformation and permeance
through multiple dwell and recovery times. Until then, report the existing engine as
verified but uncalibrated for A1; do not quote posterior parameter precision or a
unique mechanism.

## M11 rank correction

M11 replaced the former pseudoinverse-based coordinate CRLB calculation with an
SVD-based identifiability report. Rank-deficient designs now list identifiable
right-singular combinations and nullspace directions, mark every parameter with
nullspace loading as unbounded, and omit finite coordinate CRLBs. Full-rank covariance
is calculated separately by solving the Fisher matrix. See
tests/verify_m10_fisher_identifiability.py and
results/m10/synthetic_identifiability.json for the rank-deficient and full-rank checks.

## Reproduction artifacts

- A2 LOO and covariance: `results/m10/a2_leave_one_pressure_out.csv`,
  `a2_covariance_sensitivity.csv`, and `a2_covariance_loo_summary.csv`.
- Synthetic ranks and fits: `results/m10/synthetic_identifiability.json` and
  `synthetic_design_rank.csv`.
- Exact run commands, versions and runtimes: `results/reproduction/m10/run_summary.json`
  and per-command logs after `benchmarks/m10_reproducibility.py` completes.
