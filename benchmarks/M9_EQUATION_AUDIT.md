# M9 Equation-by-Equation Audit — derivation versus live source

**Status:** audit checklist; no implementation and no solver modification.

**Authority:** the live `core/*.py` and `tests/*.py` files in `~/nf_membrane`.
The derivation documents in this package were prepared from archived shell-heredoc
blocks in conversation uploads, not from a live checkout. Consequently, all live
source checks below begin as **UNVERIFIED**. A historical test report or a code
excerpt is not evidence that the current checkout matches it.

Every row must be confirmed against the live files and, where specified, by running
the associated test. Do not sign off a row from reading alone.

## 0. Provenance confirmation

| ID | Check | Required evidence | Initial status |
|---|---|---|---|
| 0.1 | `core/viscoelastic.py::_Fv_of` returns `diag(exp(-ev/2), exp(-ev/2), exp(ev))` | Live source inspection and numerical matrix comparison | UNVERIFIED |
| 0.2 | `det(F_v) = 1` for `ev` in `[-0.5, 0.5]` | Live numerical check, max determinant error reported | UNVERIFIED |
| 0.3 | `core/visco_compaction.py::pk1_full` uses the tensor pull-back `F_v^{-T}` | Live source inspection and stress-energy complex-step identity | UNVERIFIED |
| 0.4 | `_state` agrees with the reduction of the 3-D stress and Mandel functions | Live numerical cross-check | UNVERIFIED |
| 0.5 | `rates` uses the source Maxwell and Perzyna evolution equations | Live numerical cross-check | UNVERIFIED |
| 0.6 | `_newton` rejects non-convergence explicitly | Live forced-failure test; must raise, never return a last iterate | UNVERIFIED |
| 0.7 | `update_stress` scales the stress residual | Live source inspection and reported scaled residual | UNVERIFIED |
| 0.8 | Archived heredoc blocks equal the live source | Actual file diff against a retained baseline checkout | NOT RUN — baseline files/hashes not supplied |

`benchmarks/run_existing_verification.py` performs runtime spot-checks for 0.1–0.7,
records file hashes for provenance, and executes the two existing test suites. File
hashes are inventory values only; without baseline hashes they do not establish
that archived and live sources are identical.

## A. Multiplicative stress

| ID | Statement to verify | Live source | Verification target |
|---|---|---|---|
| A1 | `Psi_0(G) = mu/2 (I1-3) - mu ln J + Lambda/4 (J^2-1-2 ln J)` | `core/hyperelastic.py::energy` | `verify_viscoelastic.py`: energy reference/objectivity and stress-energy consistency |
| A2 | `P_0(G) = mu G + b G^{-T}`, `b = -mu + Lambda/2 (J^2-1)` | `core/hyperelastic.py::pk1` | Complex-step `P = dPsi/dF` |
| A3 | `Fbar = s F`, `s = exp(kappa/3)` | `core/visco_compaction.py::psi_full` | `verify_compaction.py`: objectivity and energy-stress consistency |
| A4 | `F_e = s F F_v^{-1}` | `psi_full`, `pk1_full` | Same; `F_c` is isotropic and commutes with `F_v` |
| A5 | `P = s [P_eq + P_neq F_v^{-T}]` | `pk1_full` | Full tensor pull-back and complex-step derivative |
| A6 | `M_eq = Fbar^T P_eq`; `M_neq = F_e^T P_neq` | `mandel_pair` | Mandel symmetry/invariance and 3-D reduction |
| A7 | `P33 = s[(P_eq)33 + exp(-ev)(P_neq)33]` | `_state` | Compare with `pk1_full` under confined kinematics |
| A8 | Lateral Maxwell pull-back factors are `exp(+ev/2)`; axial factor is `exp(-ev)` | `_Fv_of`, `_state` | Compare all diagonal components, not one scalar factor |
| A9 | `A_kappa = -dPsi/dkappa = -tr(M_eq+M_neq)/3 - H_c kappa` | `A_kappa` | `verify_compaction.py`: complex-step derivative of energy |

## B. Maxwell evolution and numerical update

| ID | Statement to verify | Live source | Verification target |
|---|---|---|---|
| B1 | `L_v = dev(M_neq)/(2 eta_D)` and `tr(L_v)=0` | `core/viscoelastic.py` evolution convention | Isochoric internal flow |
| B2 | `ev_dot = (M33-M11)/(3 eta_D)` | `confined_rate`; `core/visco_compaction.py::rates` | Analytic relaxation with `tau_D=eta_D/mu_neq` |
| B3 | `D_v = (M33-M11)^2/(3 eta_D) >= 0` | `dissipation`; confined update | Discrete dissipation identity; no clipping |
| B4 | `R_v = ev-ev_n-dt*r_v(lambda,ev,kappa) = 0` | `confined_update`; `update_stress` | Stress-driven implicit update and recovery |
| B5 | Hydrostatic Mandel stress does not drive deviatoric Maxwell flow | `dev(M_neq)` | Hydrostatic/frozen-flow check |
| B6 | Coupled Jacobian differentiates every residual and every active branch | `_newton`, update residual | Complex-step Jacobian plus independent tangent check |
| B7 | Tangent is the implicit-function-theorem tangent | `strain_tangent` | Independent finite-difference comparison |
| B8 | Stress residual is scaled by a characteristic stress | `update_stress` | Confirm `S_sigma` and dimensionless force residual |
| B9 | Non-convergence raises an explicit exception | `_newton` | Forced non-convergence path |
| B10 | Implicit Euler is first-order convergent | update routines | `verify_viscoelastic.py` and `verify_compaction.py`: time-step refinement |

## C. Plastic conjugacy

| ID | Statement to verify | Live source | Verification target |
|---|---|---|---|
| C1 | `D_c = -(kappa_dot/3) I` for `F_c=exp(-kappa/3)I` | `F_c` kinematics | Kinematic derivative |
| C2 | `kappa_dot=(1-kappa/kmax)<A_kappa>_+/eta_kappa` | `rates` | Monotone bounded compaction |
| C3 | `D_kappa=A_kappa*kappa_dot >= 0` on the active Perzyna branch | `rates`, `dissipation_step` | Independent non-negativity check and exact constitutive identity |
| C4 | Inactive branch has zero rate and zero compaction dissipation | Macaulay bracket in `rates` | Zero-stress freezing |
| C5 | `kappa_n <= kappa <= kmax` at a converged root | `_newton`, update routines | Bound test at converged root |
| C6 | `p_M` is not generally equal to applied axial pressure | Stress state and lateral reactions | Analytical derivation and identifiability assessment; not merely a code test |

## D. Applied-pressure to mean-Mandel-pressure conversion: limits

For a single isotropic linear-elastic branch under infinitesimal plane-strain-like
confined compression (lateral stretches fixed),

`p_M/P_app ~= (Lambda + 2 mu/3)/(Lambda + 2 mu)`.

This is a **small-strain scenario relation**, not a general conversion law for the
finite-strain, viscoelastic, compacting engine. The tabulated dependence on Poisson's
ratio is a sensitivity illustration only. It does not identify A1's Poisson's ratio,
loaded stretch, Maxwell state, or through-thickness effective stress.

A finite-strain check illustrates why the linearised estimate must not be called exact.
For the quarantined prototype's equilibrium-only scenario (`mu_eq=5 MPa`,
`Lambda_eq=10 MPa`, `mu_neq=0`, `kappa=ev=0`), solving the archived compressible
neo-Hookean confined relation `P33=-30 bar` gives approximately:

- axial stretch `lambda_z = 0.86119`;
- mean Mandel pressure `p_M = 17.22 bar`;
- `p_M/P_app = 0.574`, rather than the small-strain value `0.667`.

The same finite-strain scenario reaches `p_M=25 bar` at approximately `47.43 bar`
applied axial pressure, rather than the linearised estimate `37.5 bar`. These are
calculations for the assumed equilibrium-only parameter scenario, not measurements
or an identified A1 conversion. A non-negligible Maxwell branch and evolving internal
states make the mapping additionally state- and history-dependent.

**Conclusion:** the applied-pressure scalar `sigma_pl` from M9.12 cannot be transferred
to a mean-Mandel-pressure yield surface from A1 residual SEM thickness alone. The
small-strain table explains the direction and gives a first sensitivity estimate; it
does **not** close the T2 parameter mapping exactly. The finite-strain scenario above
supports the plausibility of the T2 failure mechanism but does not uniquely validate
that explanation for A1.

## E. Withdrawn claims and stop conditions

| Claim | Status |
|---|---|
| `F_v = exp(ev/3) I` | WITHDRAWN — not isochoric and not the archived engine |
| Scalar Piola factor `exp((kappa-ev)/3)` | WITHDRAWN — use the tensor `F_v^{-T}` |
| Existing `pk1_full` omits an `exp(-ev/3)` factor | WITHDRAWN — the archived tensor pull-back is correct |
| `kappa_d=-ln(1-phi_0)` is a measured structural input | WITHDRAWN — provisional scenario only |
| Transfer applied-pressure `sigma_pl` directly to a Mandel-driven surface | BLOCKED — stress-state conversion is not identified by A1 residual thickness |
| Mark tests passed based only on historical logs | PROHIBITED — live re-run required |

The conversion would require independently identified equilibrium elastic parameters
(or a defensible Poisson's ratio), Maxwell parameters or evidence the Maxwell branch is
negligible over the relevant protocol, loaded stretch and viscous state at the time of
permeance measurement, and a defensible effective-stress field. If these are unavailable,
retain the scalar fit as a separate phenomenological diagnostic and stop parameter transfer.

## F. Verification integrity rules

- A required source file or test suite that is absent must be reported `NOT RUN` and must
  make the overall audit incomplete; it must never count as a pass.
- A test with `mu_neq=0` does not exercise the Maxwell branch. Report `NOT EXERCISED`.
- Dissipation tests must not clip the quantity they claim to test.
- Report iteration counts and final scaled residuals. A returned state is not proof of
  Newton convergence.
- The runner does not edit this document or automatically sign off audit rows.
