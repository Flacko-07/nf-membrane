# M9 Review Bundle — nf_membrane

## Start here
    python3 benchmarks/verify_m9_final.py      # authoritative constitutive verification
    python3 benchmarks/check_m9_manifest.py    # record completeness

`verify_m9_final.py` is the single authoritative check. It is read-only and exits
non-zero if any critical row is not PASS.

## What IS established
| Claim | Evidence |
|---|---|
| Verified engine implements the derivation package exactly | verify_m9_final.py: energy/stress/Mandel/A_kappa identities to machine precision; tangent vs independent FD; both M3/M4 suites exit 0 |
| A1 support compaction drives A1 composite permeance decline (qualitative, by elimination) | R_obs 0.4146 -> 0.8926 (2.15x) while kappa_ax 0.2143 -> 0.9424; PALS shows PA does not irreversibly compact |
| Homogeneous bulk-KC closure is inadmissible on A1 | m9_13_nested_discrimination.py: predicted R_bulk exceeds observed total R at 70/110/150 bar |
| sigma_pl cannot be transferred applied-pressure -> Mandel surface | p_M/P_app falls 0.74967 -> 0.37015 on the admissible path with FIXED parameters, and depends on unmeasured elastic constants |
| A2 geometric path-lengthening reconstructs Davenport's calculated dx_eff | Ramon-Hoek (2012) Eq.7, no fitted coefficient, max 0.402 reported SD over 5 rows |
| A2 geometry PREDICTS the permeance decline from ONE calibration point | a2_predictive_test.py: RMSE 3.4-6.0% of the 0.54 LMH/bar decline; a2_null_comparison.py: 89-96% RMSE reduction vs constant-permeance null |

## What is NOT established
- The coupled A1 mechanics-transport model is NOT experimentally validated. Davenport
  never isolated the SW30 support; A1 has no independent support permeability or
  surface porosity. Any such coupling would require prohibited A2->A1 transfer.
- The idealised square-array geometry is NOT independently validated. dx_eff is a
  CALCULATED quantity in Davenport Table 1, not a measurement.
- Pressure-independence of A_int is a WEAK test: chi^2/dof = 0.0365, propagated
  uncertainties ~5.5x the observed scatter. Low power, not strong confirmation.
- kappa_d is NOT identified (free fit hit its upper bound). It is a scenario prior.
- M_conf is NOT identified from residual thickness (elastic strain recovers).
- Path-dependence is UNVALIDATED; Wu's pressure transitions and Davenport's
  near-instantaneous compaction are evidence against it.

## Known limitations carried in the record
- Ramon-Hoek Eq.7 systematically UNDER-predicts Davenport's dx_eff at all four
  compacted rows (-0.50, -0.39, -3.83, -1.33%). <=0.31 SD, so not a falsification,
  but the direction is a pattern. Cause unresolved: Davenport SI not held.
- Test-power inversion: relative reported SD on dx_eff is 0.19% (pristine) vs 12.55%
  (110 bar). Discrimination is weakest where the mechanism matters most.
- The pristine->30 bar porosity rise (60.9 -> 66.0%) is 0.34 combined SD and is NOT a
  statistically established reversal. Earlier "anomaly" framing is withdrawn.

## Audit trail — read this before running the older scripts
Three historical scripts record the audit progression and contain TWO PROBE BUGS
and ONE DOCUMENTATION-ERROR row, all superseded:
- m9_constitutive_audit.py  row B9a tests dt=0 rejection. dt=0 is in fact the
  legitimate frozen-internal elastic predictor; dt<0 is what raises. See
  M9_CONTRACT_AMENDMENTS.md Amendment 1. Row A8 left NOT RUN.
- m9_audit_closeout.py    row B7 searched update_strain's return for a stress slot.
  update_strain returns (ev, kappa, iters, rn) with NO stress; P33 must be
  reconstructed via _state. See Amendment 2.
- m9_audit_final.py       contains the corrected B7 probe (PASS, rel 4.4e-11) and
  the path-restricted conjugacy sweep.
verify_m9_final.py consolidates the corrected probes. Prefer it.

## Quarantine
prototype/quarantine/ holds a REJECTED foam-engine prototype. DO NOT IMPORT.
Its README lists eight confirmed defects. core/visco_compaction.py,
core/viscoelastic.py and core/hyperelastic.py are UNCHANGED.

## Source PDFs
Excluded from this archive (copyright). Each digitisation CSV records
source_pdf_sha256; verify your own copies against it. Primary sources:
- Davenport et al. 2020, J. Membr. Sci. 610, 118268, doi 10.1016/j.memsci.2020.118268
- Ramon, Wong & Hoek 2012, J. Membr. Sci. 415-416, 298-305, doi 10.1016/j.memsci.2012.05.013

## Dataset separation (enforced in code, not only prose)
A1 = commercial SW30-XLE. Fig 1B blue thickness = RESIDUAL post-unloading SEM.
     Fig 1B red permeance = LOADED, under applied pressure.
A2 = laboratory PA/PSf TFC on Sepro PS20. Table 1 and Fig 5 support series.
No A2 parameter is transferred into A1. The M9.10 mixed-dataset inference is
withdrawn; see M9_10_DATASET_PAIRING_AUDIT.md.

## Reproduction order
    python3 benchmarks/verify_m9_final.py
    python3 benchmarks/check_m9_manifest.py
    python3 benchmarks/calibration/compare_foam_models.py
    python3 benchmarks/calibration/foam_kappa_d_profile.py
    python3 benchmarks/calibration/m9_13_nested_discrimination.py
    python3 benchmarks/calibration/a2_tier2_integration.py
    python3 benchmarks/calibration/a2_tier2_assessment.py
    python3 benchmarks/calibration/a2_predictive_test.py
    python3 benchmarks/calibration/a2_null_comparison.py
