# QUARANTINED — NOT VERIFIED. DO NOT IMPORT.

## Additional rejected implementation (2026-12-18)
`foam_plasticity_rejected.py` and `verify_foam_plasticity_rejected.py` were moved here
from the active `core/` and `tests/` trees. They are not a valid alternative to the
M3/M4 engine or an accepted research model. Confirmed issues include isotropic viscous
kinematics inconsistent with the verified engine, clipped Newton iterates, a best-effort
return after nonconvergence, and a residual that omits prior-state evolution. Its test
suite includes tautological dissipation arithmetic, a missing-data PASS, and a withdrawn
claim that kappa_d is a measured structural input. Keep these files only as an audit
trail; do not run them as verification or import them into active code.

`foam_visco_compaction.py` and `verify_foam_visco_compaction.py` are a REJECTED prototype.
Reported result was 6 passes / 1 real failure (T2). The passes are not evidence of correctness.

## Confirmed defects (external review + live audit)
1. MAXWELL BRANCH NOT IMPLEMENTED. `_visco_rate()` defined and never called. `ev` decays
   toward zero independently of branch stress. The complex-step Jacobian omits the
   non-equilibrium branch entirely. Default `mu_neq = 0` disables the branch in every test.
2. WRONG STATE COMPARISON. T3 compares LOADED thickness against RESIDUAL post-unloading SEM
   data. The pressure ramp restarts from ~0 for each target, creating spurious unload/reload
   cycles. Each pressure must be an independent load -> hold -> unload experiment.
3. SILENT NON-CONVERGENCE. Returns the last iterate after `max_iter` with no failure signal;
   callers ignore `iters` / `residual_norm`. Residual mixes ~1e6 Pa with ~1e-1 dimensionless
   terms under an absolute 1e-12 tolerance, making the tolerance meaningless.
4. kappa_d PROVENANCE OVER-CLAIMED. `kappa_d = -ln(1-phi_0)` is a geometric argument under
   stated assumptions, NOT a result from Xu's mass-conservation equations. Provisional
   scenario only; not a measured structural constant for A1.
5. CIRCULAR DISSIPATION TEST. T5 computes `sigma_pl * max(dkappa, 0)`, clipping the negative
   increments it claims to detect. It cannot fail by construction.
6. FALSE PASS ON MISSING DATA. T3 returns True when its dataset is absent; the main loop
   prints PASS with no validation performed.
7. WRONG KINEMATICS. The prototype assumed isotropic `F_v = exp(ev/3) I`. The live engine uses
   the isochoric ANISOTROPIC `F_v = diag(e^{-ev/2}, e^{-ev/2}, e^{ev})`, det = 1 (verified:
   max|det-1| = 1.110e-16). The correct Maxwell pull-back is the TENSOR `F_v^{-T}`
   (`e^{-ev}` axial, `e^{+ev/2}` lateral), not a scalar factor.
   NOTE: the earlier claim that the EXISTING engine omitted an `exp(-ev/3)` factor is
   WITHDRAWN. The existing `pk1_full` was verified correct (A5 rel 6.949e-16, A7/A8 rel 0).
8. FUNDAMENTAL CONJUGACY MISMATCH. The scalar `sigma_pl` was calibrated against APPLIED
   pressure; the engine's volumetric-flow-conjugate force is the MEAN MANDEL pressure
   `p_M = -tr(M_eq + M_neq)/3`. These are not equal under confinement. Measured on the
   admissible loading path, `p_M/P_app` falls 0.74967 -> 0.37015 (factor 2.03) with FIXED
   parameters, and additionally depends on elastic/Maxwell parameters that A1 residual
   thickness does not identify. Scalar parameters are NOT transferable.

## Status of the verified engine
`core/hyperelastic.py`, `core/viscoelastic.py`, `core/visco_compaction.py` and
`core/foam_plasticity_diagnostic.py` are UNCHANGED. Both existing suites re-executed: exit 0.
See `docs/M9_EQUATION_AUDIT.md`, `docs/M9_CONTRACT_AMENDMENTS.md`.

## Condition for revisiting
Re-derive from the live convention (docs/MULTIPLICATIVE_STRESS_DERIVATION.md,
PLASTIC_CONJUGACY_DERIVATION.md, MAXWELL_EVOLUTION_DERIVATION.md). Do not patch by adding a
scalar factor. Resolve the conjugacy/identifiability stop before any parameter transfer.
