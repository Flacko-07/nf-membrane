# M9 Contract Amendments and Withdrawn Claims

## Amendment 1 — dt validation (documentation error, NOT an engine defect)
MAXWELL_EVOLUTION_DERIVATION.md sec.7 says "validate positive dt".
Verified live: dt<0 raises RuntimeError; dt=0 admitted with ev,kappa frozen
(rn=3.33e-17), i.e. the frozen-internal elastic predictor.
AMEND to: validate NON-NEGATIVE dt; dt=0 denotes the frozen-internal elastic
predictor; dt<0 must raise. No source change was required for this documentation
amendment at that stage. The later M10 optimization changed core/visco_compaction.py;
the current source fingerprints are in docs/M9_EQUATION_AUDIT.md.

## Amendment 2 — update_strain return contract
Returns (ev, kappa, iters, rn). NO stress. Tangent verification must reconstruct
P33 via _state(lam,ev,kappa,p)[0]. Searching the return tuple for a stress slot
fails spuriously (this caused a false B7 FAIL).

## Amendment 3 — dissipation split wording
D_k = sigma_pl*kappa_dot is exact only on the IDEAL yield surface. A Perzyna
overstress regularisation adds a non-negative overstress term:
D_k = [sigma_pl + p_M - sigma_y(kappa)]*kappa_dot.
Any implementation must declare its split.

## Amendment 4 — uncertainty components (from M9_10_DATASET_PAIRING_AUDIT)
Fig 1B error bars are EXPERIMENTAL SD (n>=3): 4.929/4.177/2.089/2.590/2.089 um.
Pixel/calibration digitisation uncertainty is SEPARATE (0.2 um thickness,
0.01 LMH/bar permeance). Do not label SD as digitisation uncertainty, do not
combine without an explicit uncertainty model, and do not assume a uniform +/-2 um.

## Withdrawn claims — do not reintroduce
| Claim | Basis for withdrawal |
|-------|----------------------|
| F_v = e^{ev/3} I | live _Fv_of anisotropic; det=1 verified |
| scalar Piola factor e^{(kappa-ev)/3} | correct form is tensor Fv^-T |
| "existing P33 omits e^{-ev/3}" | A7/A8 exact, rel 0.00e+00 |
| kappa_d = -ln(1-phi_0) as measured structural input | own geometric argument, not Xu; scenario only |
| sigma_pl transferable applied-pressure -> Mandel surface | C6a/C6b/C6d |
| p_M/P_app range 0.37-0.97 from Poisson alone | incomplete: also state-dependent |
| broad-surface extrema (-200..0.81) as identifiability range | inadmissible states + P_app zero-crossing |
| M9.10 coupled A1/A2 transport conclusion | prohibited dataset pairing |
| M9.9/M9.11 loaded-vs-residual calibrations | wrong observation operator |
| m9_13_unblocked A_sel=4.842 interpretation | wrong resistance decomposition + single-population porosity |
| kappa_d=3.0 free-fit estimate | active upper search bound |
| core/foam_visco_compaction.py prototype | quarantined; 8 documented defects |

## Corrected stop condition (supersedes all earlier statements)
The applied-pressure-calibrated scalar sigma_pl CANNOT be transferred into a
Mandel-driven yield surface. Two independent indeterminacies compound:
1. STATE DEPENDENCE — measured on the admissible monotone loading path with fixed
   parameters, p_M/P_app falls 0.74967 -> 0.37015 (factor 2.03). Not a constant.
2. PARAMETER DEPENDENCE — the ratio depends on mu_eq, lam_eq (equivalently nu) and
   the Maxwell parameters, none identified by A1 residual SEM thickness because
   elastic deformation recovers on unloading.
Required to lift: independently identified equilibrium elastic parameters; Maxwell
parameters or evidence the branch is negligible for the protocol; loaded axial
stretch and viscous state at measurement time; a defensible through-thickness
effective-stress field; the loading/hold history.
A1 residual thickness supplies none of these. Retain the M9.12 scalar fit as a
separate phenomenological model. Do not transfer its parameters into the engine.

## M9.14 AMENDMENT — Tier 2 unblocked; porosity-anomaly claim withdrawn

### A. Tier 2 status: BLOCKED -> RECONSTRUCTED (semi-quantitative)
Supersedes M9_FINAL_REPORT.md sections 4 and 7 statements that neither the Davenport SI
nor Ramon-Hoek (2012) is held. Ramon, Wong & Hoek (2012) Eq. 7 is now held and applied:
  dx_eff = dx + (1-eps_s)*r*[sqrt(pi/(2*eps_s)) - 1]
All five A2 rows reconstructed with NO fitted coefficient; max |diff| = 0.402 reported SD.
Reconstructed A_int: mean 1.3034, sample SD 0.0250, CV 1.92% (n=4 compacted rows).
Source: research_data/processed/a2_table1_source.csv (Davenport Table 1, A2 only).
Scripts: benchmarks/calibration/a2_tier2_integration.py, a2_tier2_assessment.py
Records: results/calibration/a2_tier2_ramon_hoek_integration.csv, a2_tier2_assessment.csv

WHAT THIS ESTABLISHES: the published geometric relation reproduces Davenport's CALCULATED
dx_eff and A_int within their reported uncertainties, with no fitted parameter.
WHAT IT DOES NOT ESTABLISH: independent experimental validation of the geometry. dx_eff is
itself a calculated quantity in Table 1; agreement is consistency with a published model,
not measurement of the path length.

### B. Withdrawn: the pristine-to-30-bar porosity "anomaly"
Earlier project text called 60.9% -> 66.0% an anomaly inconsistent with a monotone
compaction->porosity map. With the reported SDs now available (3.5 and 14.7 percentage
points), the combined spread is sqrt(3.5^2+14.7^2) = 15.1 pp against a 5.1 pp rise
= 0.34 SD. NOT a statistically established reversal. The strong "anomaly" framing is
WITHDRAWN. It remains an observation that a strictly monotone map does not reproduce.

### C. New caveats attached to the Tier-2 result
1. SYSTEMATIC SIGN. All four compacted dx_eff differences are NEGATIVE
   (-0.50%, -0.39%, -3.83%, -1.33%); all four A_int differences negative.
   Ramon-Hoek Eq.7 systematically under-predicts Davenport's calculated dx_eff.
   Magnitudes <=0.31 SD, so not a falsification, but the direction is a pattern.
   Candidate cause: R1 = modal-radius mapping assumption, or use of the un-eliminated
   Eqs.5-6. Davenport's SI is still not held, so this cannot be resolved.
2. TEST-POWER INVERSION. Relative reported SD on dx_eff: pristine 0.19%, 30 bar 2.5%,
   110 bar 12.5%, 150 bar 9.2%. The geometric effect grows 1.8x from pristine to 150 bar
   while the constraint loosens ~48x. Discrimination is weakest where the mechanism
   matters most. At 150 bar any model predicting 85-102 nm passes.
3. LOW-POWER chi^2. Propagating delta-method sigma(dx_eff) and reported sigma(A_obs):
   chi^2 = 0.110, dof = 3, chi^2/dof = 0.037, weighted mean 1.2919 LMH/bar.
   Consistent with constant A_int, but propagated uncertainties are 5-15x the observed
   scatter. This is a WEAK test, not strong confirmation. CV is descriptive only.
4. RAMON-HOEK REGIME CAVEAT (retained). Eq.7 is a simplified approximation; the authors
   report up to 4x over-prediction of scaled permeability at eps ~ 0.01-0.05 with
   H = dx/R1 > 10. The A2 compacted rows sit at eps = 0.046 / 0.022 with H = 8.93 / 8.62,
   i.e. adjacent to but not inside the worst-case regime. The caveat remains relevant.
5. MAPPING AND TRUNCATION (retained). R1 = modal PSD radius is a modelling correspondence,
   not a measured square-array morphology. Davenport could not measure radii below 5.3 nm;
   the 110/150 bar modal radii (5.6, 5.8 nm) are near that floor, so PSD truncation is possible.
6. Delta-method SDs assume Cov(eps,r)=0, which Davenport does not report. They are
   explicitly approximate and are NOT confidence intervals.
