# nf_membrane — Full Project Review Bundle

Finite-strain constitutive modelling of pressure-driven membrane compaction and its
coupling to composite water transport. Prepared for external review.

## First steps for a reviewer (verification entry points)
    python3 benchmarks/verify_m9_final.py      # constitutive identities + numerical contract
    python3 tests/verify_core.py               # hyperelastic core
    python3 tests/verify_viscoelastic.py       # Maxwell branch (Milestone 3)
    python3 tests/verify_compaction.py         # compaction branch (Milestone 4)
    python3 tests/verify_layered.py            # layered assembly
    python3 tests/verify_membrane_base.py      # membrane base
    python3 benchmarks/reproduce_all.py        # benchmark reproduction driver
All checks are read-only against the engine and exit non-zero on failure.

## Repository map
| Path | Contents | Status |
|---|---|---|
| core/ | hyperelastic.py, viscoelastic.py, visco_compaction.py (verified engine); foam_plasticity_diagnostic.py (standalone scalar model) | engine verified; rejected competing foam implementation is quarantined |
| membrane/ | layered.py, transport.py, protocols.py, transport_models.py, compaction.py | module layer |
| tests/ | verification suites | the contract |
| benchmarks/ | physics benchmarks + M9 calibration/audit scripts | current + historical, labelled below |
| docs/ | derivations, audits, reports | see authoritative set |
| research_data/raw | source PDFs + SI (EXCLUDED by default) | sha256 recorded in metadata |
| research_data/processed | extracted + digitised datasets | A1/A2 separation enforced in code |
| research_data/metadata | digitisation logs, calibration JSONs, raw_sha256 | provenance |
| results/ | audit + calibration + reproduction records | evidence |
| prototype/quarantine | REJECTED foam prototype | DO NOT IMPORT |

## Authoritative current documents — read these first
1. docs/FINAL_RESEARCH_REPORT.md — consolidated current finding and evidence limits.
2. docs/SOURCE_TRACEABILITY.md — literature, equations and dataset map.
3. docs/M9_EQUATION_AUDIT.md — engine-vs-derivation verification table.
4. docs/M9_CONTRACT_AMENDMENTS.md — dt contract, withdrawn claims, stop conditions.
5. docs/MULTIPLICATIVE_STRESS_DERIVATION.md, PLASTIC_CONJUGACY_DERIVATION.md,
   MAXWELL_EVOLUTION_DERIVATION.md, FOAM_PLASTICITY_DERIVATION.md — derivation package.
6. docs/M9_10_DATASET_PAIRING_AUDIT.md — A1/A2 dataset separation.

`docs/M9_FINAL_REPORT.md` remains the detailed amendment and audit history. The
consolidated report above is authoritative where historical wording differs.

## Historical / superseded (retained as audit trail; conclusions WITHDRAWN)
- benchmarks/m9_10_coupled_validation.py — mixed A1/A2 datasets; transport inference WITHDRAWN.
- benchmarks/m9_9_calibrate_phase1*.py — used the loaded-vs-residual observation-operator error.
- benchmarks/calibration/m9_13_unblocked_validation.py — wrong resistance decomposition; superseded
  by m9_13_nested_discrimination.py.
- docs/M9_FINAL_SYNTHESIS.md, M9_13_*, POST_UNLOADING_CALIBRATION_AUDIT.md,
  M9_6_FINDINGS_AND_IDENTIFIABILITY.md, UPDATED_PARAMETER_IDENTIFIABILITY.md — earlier stages,
  superseded by the M9_FINAL_REPORT amendments where they conflict.
- research_data/processed/_superseded_m9_2/ — superseded extraction.

## What IS established (M9)
| Claim | Evidence |
|---|---|
| Verified engine implements the derivation package exactly | verify_m9_final.py: energy/stress/Mandel/A_kappa identities to machine precision; tangent vs independent FD; M3/M4 suites exit 0 |
| A1 support compaction drives A1 composite permeance decline (qualitative, by elimination) | R_obs 0.4146 -> 0.8926 (2.15x) with kappa_ax 0.2143 -> 0.9424; PALS shows PA does not irreversibly compact |
| Homogeneous bulk-KC closure inadmissible on A1 | m9_13_nested_discrimination.py: predicted R_bulk exceeds observed total R at 70/110/150 bar |
| sigma_pl not transferable applied-pressure -> Mandel surface | p_M/P_app falls 0.74967 -> 0.37015 on the admissible path with FIXED parameters; also parameter-dependent |
| A2 geometric path-lengthening reconstructs Davenport's calculated dx_eff | Ramon-Hoek (2012) Eq.7, no fitted coefficient, max 0.402 reported SD over 5 rows |
| A2 geometry PREDICTS the permeance decline from ONE calibration point | a2_predictive_test.py: RMSE 3.4-6.0% of the 0.54 LMH/bar decline; a2_null_comparison.py: 89-96% RMSE reduction vs constant-permeance null |

## What is NOT established
- The coupled A1 mechanics-transport model is NOT experimentally validated. Davenport never
  isolated the SW30 support; A1 has no independent support permeability or surface porosity.
- The idealised square-array geometry is NOT independently validated. dx_eff is CALCULATED in
  Davenport Table 1, not measured.
- Pressure-independence of A_int is a WEAK test: chi^2/dof = 0.0365, propagated uncertainties
  ~5.5x the observed scatter. Low power, not strong confirmation.
- kappa_d NOT identified (free fit hit its upper bound); it is a scenario prior.
- M_conf NOT identified from residual thickness (elastic strain recovers).
- Path-dependence UNVALIDATED; Wu pressure transitions and Davenport near-instantaneous
  compaction are evidence against it.

## Dataset separation (enforced in code, not only prose)
A1 = commercial SW30-XLE. Fig 1B blue thickness = RESIDUAL post-unloading SEM.
     Fig 1B red permeance = LOADED under applied pressure.
A2 = laboratory PA/PSf TFC on Sepro PS20. Table 1 and Fig 5 support series.
No A2 parameter is transferred into A1. The M9.10 mixed-dataset inference is withdrawn.

## Known limitations carried in the record
- Ramon-Hoek Eq.7 systematically UNDER-predicts Davenport dx_eff at all four compacted rows
  (-0.50, -0.39, -3.83, -1.33%); <=0.31 SD, direction a pattern, cause unresolved (SI not held).
- Test-power inversion: relative reported SD on dx_eff 0.19% (pristine) vs 12.55% (110 bar).
- Pristine->30 bar porosity rise (60.9 -> 66.0%) is 0.34 combined SD; NOT an established reversal.

## Quarantine
prototype/quarantine/ holds a REJECTED foam-engine prototype. DO NOT IMPORT. Its README lists
eight confirmed defects. core/hyperelastic.py, core/viscoelastic.py, core/visco_compaction.py
are UNCHANGED throughout M9.

## Source PDFs
Source PDFs are not included in the public repository or default review bundle. The
literature register contains stable source links, and digitizations plus
`research_data/metadata/raw_sha256.txt` preserve source PDF SHA-256 values for provenance.
If you have legally obtained copies locally, a private bundle may include them with:

    py -3.14 benchmarks/make_project_review_bundle.py --with-pdfs

## Integrity
    cd nf_membrane_PROJECT_review && sha256sum -c MANIFEST_SHA256.txt

## Reproduction order
    python3 tests/verify_core.py && python3 tests/verify_viscoelastic.py && \
    python3 tests/verify_compaction.py && python3 tests/verify_layered.py && \
    python3 tests/verify_membrane_base.py
    python3 benchmarks/verify_m9_final.py
    python3 benchmarks/check_m9_manifest.py
    python3 benchmarks/calibration/m9_13_nested_discrimination.py
    python3 benchmarks/calibration/a2_tier2_integration.py
    python3 benchmarks/calibration/a2_tier2_assessment.py
    python3 benchmarks/calibration/a2_predictive_test.py
    python3 benchmarks/calibration/a2_null_comparison.py
