# M9 Equation Audit — VERIFIED ON LIVE SOURCE

Method: live probes executed against the post-M10 source tree. The audit probes do not
modify source files. M10 did change core/visco_compaction.py: the confined diagonal
state now uses scalar closed-form algebra and safeguarded Newton reuses an accepted
residual. These are source-code changes; independent matrix/Newton reference tests
verify equation and solver-output equivalence within floating-point roundoff.
Scripts: benchmarks/m9_constitutive_audit.py, m9_audit_closeout.py, m9_audit_final.py
Records: results/audit/*.json; exact M11 live-source execution log under
results/reproduction/m11/live_source_audit/.

## Current provenance (full SHA-256)

These digests identify the exact files audited below; they do not imply source
identity with an earlier revision.

| File | SHA-256 |
|---|---|
| core/hyperelastic.py | 2f0837f9cbec0463dff012b84cbf5b7e846aba69f364f33af6da9af42096ea77 |
| core/viscoelastic.py | 66f6e19bc32a2333e12e2f2f703738863f36846b411446d535e18c4c7431ef3c |
| core/visco_compaction.py | b72a630857335954e7c50948c1981033d0acd3e464a92b941cc53e0b132698bf |
| tests/verify_viscoelastic.py | 161e3c20dbed4c25dbc8af72a6620271436c8f62ee2c8714fb646ba5825e163d |
| tests/verify_compaction.py | aab21c54e0f2ada421e002452c1f5383e3200e12728a857111120e9d52a2a658 |
| tests/verify_m10_optimizations.py | 6e44d02de42597b5581f8dcf39826d2dfbc4ff458798c191889f0ef37ef98756 |

## Return contracts (authority for all probes)
_state(lam,ev,k,p)        -> (P33, M33_neq, M11_neq, A_kappa)
rates(lam,ev,k,p)         -> (ev_dot, kappa_dot)
update_strain(lam,ev_n,k_n,dt,p) -> (ev, kappa, iters, rn)   [NO stress]
update_stress(sig,lam_n,ev_n,k_n,dt,p) -> (lam, ev, kappa, iters, rn)
strain_tangent(...)       -> scalar
psi_full/pk1_full/mandel_pair/A_kappa(F, Fv, k, p)   [Fv is a MATRIX]

## Verified rows
| Row | Identity | Measured |
|-----|----------|----------|
| 0.1 | F_v anisotropic diag(e^-ev/2,e^-ev/2,e^ev) | lat 0.980199, ax 1.040811 |
| 0.2 | det(F_v)=1 | max abs dev 1.110e-16 |
| A2  | P_0 = dPsi_0/dF | rel 5.724e-16 |
| A3/A4 | Psi = Psi0(sF;eq)+Psi0(sF Fv^-1;neq)+H_c k^2/2 | rel 0.000e+00 |
| A5  | P = s[P_eq + P_neq Fv^-T] = dPsi/dF | rel 6.949e-16 |
| A6  | M_eq=Fbar^T P_eq ; M_neq=Fe^T P_neq | abs 0.000e+00 |
| A7/A7b | P33 = s[(P_eq)33 + e^-ev (P_neq)33] | -4.187947e+05 both |
| A8/A8b | P11 lateral factor e^{+ev/2}; Fv^-T structure | rel 0.000e+00 |
| A9  | A_kappa = -dPsi/dkappa | rel 1.13e-15 (complex-step) |
| B2  | ev_dot = (M33-M11)/(3 eta_D) | rel 0.00e+00 |
| B3  | D_v = (M33-M11)^2/(3 eta_D) | 2.150328e+02 both |
| B4  | ev_dot vanishes when mu_neq=0 | 0.000e+00 |
| B5  | hydrostatic M_neq does not drive flow | abs dev 2.328e-10 |
| B7/B7b | strain_tangent vs independent FD; step-stable | rel 4.365e-11 |
| B8  | returns iters + scaled residual | iters 6, rn 1.388e-17 |
| B9a-neg | rejects dt<0 | RuntimeError |
| B9a-zero | dt=0 = frozen-internal elastic predictor | ev,k unchanged; rn 3.33e-17 |
| C2  | kappa monotone under increasing load | 0.0073..0.1553 |
| C3a | ACTIVE D_k = eta_k kdot^2/(1-k/kmax) | 2.8612e+01 both |
| C4  | zero-stress freezing | 0.155320 -> 0.155320 |
| C5  | kappa_n <= kappa <= kmax | max 0.155320 <= 0.5 |
| C6a | p_M != P_applied | ratio 0.075013 at probe state |
| C6b | small-strain limit (Lam+2mu/3)/(Lam+2mu) | 0.809516 vs 0.809524 |
| C6d | ratio varies on admissible path | 0.37015 .. 0.74967 |
| C6e | p_M > 0 throughout compressive path | all positive |
| S1/S2 | existing Milestone 3/4 suites | exit 0, exit 0 |

## Independent hand cross-check (C6d, 150 bar)
lam_z=0.478744, ev=-0.1033, k=0.183714:
s=1.063152; Jbar=Je=0.575291 (equal => det Fv=1);
tr M_eq=-10.996e6; tr M_neq=-5.660e6 => p_M=5.552e6 Pa;
P33 = s[(P_eq)33 + e^{-ev}(P_neq)33] = -15.0e6 Pa => ratio 0.3701.
Agrees with script to four figures.

## Audit-parameter caveat
Probes used mu_eq=2e6, lam_eq=1e7, mu_neq=1e6, lam_neq=5e6, eta_D=1e8,
H_c=1e6, eta_k=1e9, kmax=0.5 — the M9 synthetic baseline, NOT A1-calibrated.
C6d is therefore a SCENARIO result. Precision of measurement does not make it
an identified conversion.

## Conclusion
The live M9 equation and numerical probes pass on the post-M10 implementation.
Equation-level equivalence is established by the analytical reductions and the
independent pre-optimization matrix/Newton reference checks; byte-for-byte source
identity with the earlier M9 audit revision is neither claimed nor expected.
