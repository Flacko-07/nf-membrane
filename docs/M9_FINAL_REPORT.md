# M9 FINAL REPORT — Data, Identifiability, Falsification, Constitutive Audit

Status: M9 closed. Verified engine UNCHANGED. Foam prototype QUARANTINED.
No experimental validation is claimed for the coupled mechanics-transport model.

## 1. Datasets and provenance
A1 = commercial SW30-XLE (PA/PSf TFC), Davenport 2020, doi 10.1016/j.memsci.2020.118268
  Fig 1B blue  : support thickness, RESIDUAL (post-unloading cryo-fracture SEM)
                 0/30/70/110/150 bar -> 63.241/51.044/35.422/27.402/24.645 um
                 experimental SD 4.929/4.177/2.089/2.590/2.089 um; digitisation 0.2 um
  Fig 1B red   : composite permeance, LOADED (under applied pressure)
                 30/70/110/150 bar -> 2.4119/1.9728/1.5183/1.1203 LMH/bar
                 SD 0.1709/0.1862/0.1454/0.1097; digitisation 0.01 LMH/bar
                 prose anchors 2.0 @70 bar, 1.3 @150 bar retained SEPARATELY
                 (150 bar figure-minus-text = -0.1797 LMH/bar, preserved not reconciled)
  PALS         : selective-layer free-volume radius 0.246 nm unchanged by compaction
A2 = laboratory PA/PSf TFC on Sepro PS20 support
  Table 1      : surface porosity, pore radius, dx=50 nm, dx_eff, A_obs, A_int
  Fig 5 blue   : support permeability, measured AFTER compaction at 10 bar probe
                 222.535/65.975/17.028/15.725 LMH/bar; labelled A2_related, NOT A1
  Fig 6        : PSDs of the Sepro supports
A1 and A2 are DIFFERENT membranes. No parameter transfer without a transferability study.
Davenport never isolated the SW30 support; A1 has no independent support transport data.

## 2. Verified findings
2.1 Constitutive engine (see M9_EQUATION_AUDIT.md)
    Every derivation identity holds on live source to machine precision:
    energy decomposition rel 0.00e+00; P=dPsi/dF rel 6.95e-16; Mandel abs 0.00e+00;
    A_kappa=-dPsi/dkappa rel 1.13e-15; Maxwell rate rel 0.00e+00; dissipation
    identities exact; tangent vs independent FD rel 4.365e-11. Both existing
    suites exit 0. That M9 audit did not call for a source change at that milestone;
    M10 later optimized the confined source algebra and Newton residual reuse, with
    equation-level equivalence checked against the pre-optimization reference.
2.2 A1 coupling exists (by elimination)
    R_obs = 1/A_obs rises 0.4146 -> 0.8926 (LMH/bar)^-1, factor 2.15, from 30 to 150 bar.
    kappa_ax rises 0.2143 -> 0.9424 monotonically.
    PALS shows the PA selective layer does not irreversibly compact.
    => the composite resistance increase originates in the support. Coupling CONFIRMED
       QUALITATIVELY on A1 alone, without A2 transfer.
2.3 Foam scalar diagnostic captures the residual curvature
    Incremental compliance C_i (bar^-1): 6.43e-3 / 6.18e-3 / 3.17e-3 / 1.09e-3
    => plateau then densification. Linear hardening + hard cap cannot produce this.
    Model B (smooth lock-up) normalised thickness RMSE 0.0126 vs archived Model A 0.0970.
    Conditional parameters at kappa_d=1.02: sigma_pl=25.0 bar, n=0.91.
    Engine-level scalar reconstruction RMSE 2.187 um (within experimental SD).

## 3. Falsified hypotheses
3.1 Surface porosity is NOT bulk porosity
    Kozeny-Carman evaluated with eps_s substituted for bulk phi errs 2.26x/3.02x/3.53x
    at 55/80/100 bar (Danalou Table S3).
    Hagen-Poiseuille closure k=eps_s r^2/8 infers pore constriction
    15.95%/36.22%/45.71% at 55/80/100 bar, but the INDEPENDENTLY measured constriction
    at 150 bar is 41%. Inferred constriction at LOWER pressure exceeds measured at
    HIGHER pressure => physically inconsistent. Direction matches the known 20 nm^2
    SEM binarisation exclusion artefact. eps_s must not be used as a porosity state variable.
3.2 Homogeneous bulk-KC closure (T1 null model) is inadmissible on A1
    Driving bulk porosity from the measured irreversible compaction via Xu-style
    mass conservation, the predicted bulk resistance ratio exceeds the observed
    TOTAL resistance ratio at 70/110/150 bar. No positive R_PA,intr can restore
    admissibility. Shape is also too steep (normalised dR 1.32-2.16 vs observed 1.0).
    This falsifies the SPECIFIC bulk closure and its assumptions, not KC universally.
3.3 Danalou "32%" not reproducible from Table S3
    Bulk-support share of TFC loss computed as 11.3% / 28.0% / 39.7% at 55/80/100 bar
    (mean 26.6%). Strongly pressure-dependent; no single 32% value. Registered.

## 4. Blocked inferences (identifiability, not numerics)
4.1 sigma_pl transfer BLOCKED. p_M/P_app measured 0.74967 -> 0.37015 along the
    admissible loading path (factor 2.03) with FIXED parameters, and additionally
    depends on unmeasured elastic/Maxwell parameters. See M9_CONTRACT_AMENDMENTS.md.
4.2 kappa_d NOT identified. Free fit hit the upper search bound (3.000). Profile
    likelihood: RMSE decreases monotonically with kappa_d over 0.95..1.40
    (0.0780 -> 0.0433), i.e. the data prefer no lock-up in range. Consistent with
    Davenport's statement that the support does not reach densification at 150 bar.
    kappa_d must be a declared scenario prior. At kappa_d=1.02 the 2-parameter
    SVD condition number is 2.73 and corr(sigma_pl,n) = -0.666.
4.3 M_conf NOT identified from residual thickness (elastic strain recovers).
4.4 A1 quantitative transport BLOCKED. Requires A1 isolated support permeability,
    A1 surface porosity, and A_selective for SW30. None exist in Davenport 2020.
4.5 Path-dependence UNVALIDATED. Wu pressure transitions show no notable change;
    Davenport compaction is near-instantaneous with little creep over 12 h.
    This is evidence AGAINST the path-dependence hypothesis, not support for it.

## 5. Novelty boundary (honest)
NOT novel: mechanics<->transport coupling; resistance-in-series; viscoelastic
compaction; interface-layer / interfacial resistance; support-dominant irreversible
compaction with essentially elastic PA.
Prior art specifics:
  Xu 2024 is RECOVERABLE Kelvin-Voigt. SI eqs 16-17 drop the Hookean and dashpot
  terms; on unloading sigma->0, eq 22 gives eps->0, eq 12 gives phi_f->phi_f(0),
  eq 28 gives phi_cp->phi_cp(0). NO permanent set. Proven from the equations.
  Danalou 2026 Q is fitted independently at EACH pressure (1 eq, 1 unknown per point)
  => zero predictive content. Q is never directly measured.
Candidate contribution (HYPOTHESIS, not yet delivered): a thermodynamically derived
IRREVERSIBLE internal variable coupled to transport accessibility, with finite-strain
objectivity and a consistent algorithmic tangent. Requires deriving an accessibility
evolution law from mechanics rather than importing a fitted Q or an arbitrary
kappa->eps_s bridge. Neither has been achieved in M9.

## 6. Reproduction manifest
Scripts (read-only unless stated):
  benchmarks/m9_constitutive_audit.py
  benchmarks/m9_audit_closeout.py
  benchmarks/m9_audit_final.py
  benchmarks/calibration/compare_foam_models.py
  benchmarks/calibration/foam_kappa_d_profile.py
  benchmarks/calibration/m9_13_nested_discrimination.py
  benchmarks/calibration/a1_coupled_transport.py
  core/foam_plasticity_diagnostic.py        (standalone; no engine import)
  tests/verify_foam_plasticity.py
  tests/verify_viscoelastic.py             (existing, unmodified)
  tests/verify_compaction.py               (existing, unmodified)
Records:
  results/audit/m9_constitutive_audit.json
  results/audit/m9_audit_closeout.json
  results/audit/m9_audit_final.json
  results/audit/m9_conjugacy_admissible_path.csv
  results/calibration/foam_model_comparison.csv
  results/calibration/foam_kappa_d_profile.csv
  results/calibration/m9_13_nested_discrimination.csv
Quarantine:
  prototype/quarantine/foam_visco_compaction.py
  prototype/quarantine/verify_foam_visco_compaction.py
  prototype/quarantine/README.md   (8 documented defects)

## 7. What would unblock
- Independent loaded-state mechanical measurement (in-situ thickness under load),
  OR independent elastic/viscoelastic characterisation of the A1 support.
- A1-specific isolated support permeability and surface porosity (absent from
  Davenport 2020; would require new experiment).
- Ramon-Hoek (2012) K(eps_s,H) function, doi 10.1016/j.memsci.2012.05.013
  (currently only four Danalou read-offs at H=5 are held).
- Davenport SI: dx_eff geometric method, Figs S2/S3/S11.

## 8. Recommended next milestone
A2 self-contained mechanism study. A2 holds surface porosity, pore radius, dx,
dx_eff, A_obs and A_int at the same pressures, so the effective-thickness /
path-length relationship can be tested WITHOUT any A1 transfer and WITHOUT a
fitted bridge. Success criterion: A_int = A_obs*(dx/dx_eff) constant across
pressure. Previously computed as 1.3250 +/- 0.0420 LMH/bar (CV 3.2%, n=4) — to be
re-derived and reported as an A2-only result, not as A1 validation.

## M9.14 AMENDMENT — supersedes section 4 (Tier-2 block) and section 7 (literature gap)

Ramon, Wong & Hoek (2012) Eq. 7 is now held and applied. Tier 2 is NO LONGER BLOCKED.
  dx_eff = dx + (1-eps_s)*r*[sqrt(pi/(2*eps_s)) - 1]
All five A2 rows reconstructed with no fitted coefficient; max |diff| = 0.402 reported SD.
Reconstructed A_int (4 compacted rows): mean 1.3034, sample SD 0.0250, CV 1.92%.
Sources: research_data/processed/a2_table1_source.csv (Davenport Table 1, A2 only).
Scripts: benchmarks/calibration/a2_tier2_integration.py, a2_tier2_assessment.py,
         a2_predictive_test.py
Records: results/calibration/a2_tier2_ramon_hoek_integration.csv, a2_tier2_assessment.csv,
         a2_predictive_test.csv

ASSESSED LIMITS (a2_tier2_assessment.py):
- SYSTEMATIC SIGN: all four compacted dx_eff diffs NEGATIVE (-0.50, -0.39, -3.83, -1.33%).
  Eq.7 under-predicts Davenport's calculated dx_eff. <=0.31 SD, so not a falsification,
  but the direction is a pattern. Cause unresolved: Davenport SI still not held.
- TEST-POWER INVERSION: relative reported SD on dx_eff is 0.19% (pristine) vs 12.55%
  (110 bar). The constraint loosens 64.6x while dx_eff/dx grows only 1.80x. Discrimination
  is weakest where the path-lengthening effect is largest.
- LOW-POWER chi^2: chi^2=0.1095, dof=3, chi^2/dof=0.0365, weighted mean 1.2919 LMH/bar.
  Propagated sigma exceeds observed scatter by ~5.5x. Consistent with constant A_int,
  but a WEAK test. CV is descriptive only, not a significance test.
- NON-MONOTONE GEOMETRY: the minimum dx_eff/dx is the 30-bar row (1.0229), BELOW pristine
  (1.0308), because eps_s rises 60.9 -> 66.0%. That rise is 0.34 combined SD and is NOT a
  statistically established reversal (see M9_CONTRACT_AMENDMENTS.md M9.14 B).

UNCHANGED BY THIS AMENDMENT:
- The sigma_pl transfer stop (M9.12 / PLASTIC_CONJUGACY section 6). Tier 2 is transport-side
  geometry on A2; it supplies no loaded-state A1 mechanics and no elastic parameters.
- The A1 quantitative-transport block: A1 still has no isolated support permeability or
  surface porosity. No A1 data were read in any Tier-2 calculation.
- The verified engine: unchanged. Prototype remains quarantined.

## M9.15 CLOSURE — A2 predictive test and mechanism-present discrimination

Script: benchmarks/calibration/a2_predictive_test.py, a2_null_comparison.py
Records: results/calibration/a2_predictive_test.csv, a2_null_comparison.csv

DESIGN. Calibrate A_int from ONE A2 pressure via Ramon-Hoek Eq.7 geometry; PREDICT A_obs
at the remaining three from measured eps_s(P), r(P), dx only. Zero free parameters at
prediction time; zero fitted geometric coefficients. This is a prediction, not the
earlier consistency check in which A_int was derived from every A_obs.

RESULT. RMSE = 0.0182 / 0.0245 / 0.0267 / 0.0326 LMH/bar for calibration at
30 / 70 / 110 / 150 bar, i.e. 3.4-6.0% of the observed 0.54 LMH/bar decline.

MECHANISM-PRESENT DISCRIMINATION (distinct from the low-power chi^2):
against the constant-permeance null, RMSE falls 0.4150->0.0182, 0.2311->0.0245,
0.2510->0.0267, 0.3592->0.0326; improvement 22.8x / 9.4x / 9.4x / 11.0x, i.e.
89-96% RMSE reduction. The geometric mechanism is strongly supported AS PRESENT.
The chi^2/dof of 0.021-0.048 says only that small DEVIATIONS from it are unresolvable.
Both statements must be reported together; neither substitutes for the other.

CROSS-CHECK. Ramon-Hoek geometry predicts the decline better than Davenport's own
reported dx_eff table in every calibration choice. The published law is at least as
good a reconstruction. This does not validate the idealised square-array geometry.

RESIDUAL SYSTEMATIC. Calibrating low over-predicts the decline; calibrating high
under-predicts it. Reconstructed A_int drifts +3.1% from 30 to 150 bar, inside the
propagated +/-0.09-0.20 uncertainties. NOT significant; recorded as a direction.

SCOPE. A2 only. No A1 data read. The sigma_pl transfer stop and the A1 quantitative-
transport block are UNAFFECTED: Tier 2 supplies transport-side geometry on A2, not
loaded-state A1 mechanics or elastic parameters.

M9 STATUS: CLOSED. Verified engine unchanged (all audit rows green, both suites exit 0).
Foam prototype quarantined with eight documented defects. A1/A2 separation enforced.
Bulk-KC null falsified on A1. sigma_pl transfer blocked by measured state-dependent
conjugacy. A2 geometric mechanism reconstructed and predictively tested, with its
limits stated. No claim of experimental validation of the coupled A1 model.

## M9.15 CLOSURE — A2 predictive test and mechanism-present discrimination

Script: benchmarks/calibration/a2_predictive_test.py, a2_null_comparison.py
Records: results/calibration/a2_predictive_test.csv, a2_null_comparison.csv

DESIGN. Calibrate A_int from ONE A2 pressure via Ramon-Hoek Eq.7 geometry; PREDICT A_obs
at the remaining three from measured eps_s(P), r(P), dx only. Zero free parameters at
prediction time; zero fitted geometric coefficients. This is a prediction, not the
earlier consistency check in which A_int was derived from every A_obs.

RESULT. RMSE = 0.0182 / 0.0245 / 0.0267 / 0.0326 LMH/bar for calibration at
30 / 70 / 110 / 150 bar, i.e. 3.4-6.0% of the observed 0.54 LMH/bar decline.

MECHANISM-PRESENT DISCRIMINATION (distinct from the low-power chi^2):
against the constant-permeance null, RMSE falls 0.4150->0.0182, 0.2311->0.0245,
0.2510->0.0267, 0.3592->0.0326; improvement 22.8x / 9.4x / 9.4x / 11.0x, i.e.
89-96% RMSE reduction. The geometric mechanism is strongly supported AS PRESENT.
The chi^2/dof of 0.021-0.048 says only that small DEVIATIONS from it are unresolvable.
Both statements must be reported together; neither substitutes for the other.

CROSS-CHECK. Ramon-Hoek geometry predicts the decline better than Davenport's own
reported dx_eff table in every calibration choice. The published law is at least as
good a reconstruction. This does not validate the idealised square-array geometry.

RESIDUAL SYSTEMATIC. Calibrating low over-predicts the decline; calibrating high
under-predicts it. Reconstructed A_int drifts +3.1% from 30 to 150 bar, inside the
propagated +/-0.09-0.20 uncertainties. NOT significant; recorded as a direction.

SCOPE. A2 only. No A1 data read. The sigma_pl transfer stop and the A1 quantitative-
transport block are UNAFFECTED: Tier 2 supplies transport-side geometry on A2, not
loaded-state A1 mechanics or elastic parameters.

M9 STATUS: CLOSED. Verified engine unchanged (all audit rows green, both suites exit 0).
Foam prototype quarantined with eight documented defects. A1/A2 separation enforced.
Bulk-KC null falsified on A1. sigma_pl transfer blocked by measured state-dependent
conjugacy. A2 geometric mechanism reconstructed and predictively tested, with its
limits stated. No claim of experimental validation of the coupled A1 model.
