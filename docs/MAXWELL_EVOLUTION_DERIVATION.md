# Maxwell Evolution and Consistent Linearisation

Status: derived from the Milestone 3/4 implementation convention and VERIFIED on the live
working copy. Defines the update and numerical contract a future coupled implementation
must preserve. Does not implement or modify a solver.

## 1. Maxwell branch and internal deformation
\[
\Psi(F,F_v)=\Psi_0(F;\mu_{eq},\Lambda_{eq})+\Psi_0(FF_v^{-1};\mu_{neq},\Lambda_{neq}).
\]
The Maxwell internal deformation is ISOCHORIC. In the 1-D confined reduction:
\[
\boxed{F_v(e_v)=\operatorname{diag}(e^{-e_v/2},e^{-e_v/2},e^{e_v}),\qquad\det F_v=1.}
\]
`ev` is an axisymmetric isochoric viscous coordinate. It is NOT a volumetric logarithmic
strain, and `F_v` is NOT `exp(ev/3) I`. Verified 0.1/0.2: lat 0.980199, ax 1.040811,
max|det-1| = 1.110e-16.

For the compaction-coupled model: \(F_e=e^{\kappa/3}FF_v^{-1}\),
\(M_{neq}=F_e^TP_0(F_e;\mu_{neq},\Lambda_{neq})\).

## 2. General 3-D evolution and dissipation
\[
L_v=\dot F_vF_v^{-1}=\frac{1}{2\eta_D}\operatorname{dev}M_{neq}.
\]
Deviatoric flow ⇒ \(\operatorname{tr}L_v=0\) ⇒ \(\frac{d}{dt}\ln\det F_v=0\): an initially
unit-determinant `F_v` remains isochoric. Dissipation:
\[
\boxed{\mathcal D_v=M_{neq}:L_v=\frac{|\operatorname{dev}M_{neq}|^2}{2\eta_D}\ge0.}
\]
The HYDROSTATIC part of `M_neq` does NOT drive this isochoric evolution. Verified B5:
|dev M_neq| = 2.328e-10 for a hydrostatic state.

## 3. Axisymmetric confined reduction
For diagonal \(M_{neq}=\operatorname{diag}(M_{11},M_{11},M_{33})\):
\[
L_v=\operatorname{diag}(-\dot e_v/2,-\dot e_v/2,\dot e_v),\qquad
\operatorname{dev}M_{neq}=\operatorname{diag}\!\left(\tfrac{M_{11}-M_{33}}{3},
\tfrac{M_{11}-M_{33}}{3},\tfrac{2(M_{33}-M_{11})}{3}\right).
\]
Direct energy route: \(F_e=e^{\kappa/3}FF_v^{-1}\),
\(\partial F_e/\partial e_v=F_e\operatorname{diag}(1/2,1/2,-1)\), so
\[
\frac{\partial\Psi}{\partial e_v}=\frac{M_{11}+M_{22}}{2}-M_{33}=M_{11}-M_{33}
\]
for the axisymmetric state `M11 = M22`. The force driving positive `ev` is `M33 - M11`.
Equating axial components of \(L_v=\operatorname{dev}M_{neq}/(2\eta_D)\):
\[
\boxed{\dot e_v=\frac{M_{33}-M_{11}}{3\eta_D}.}
\]
Exact discrete dissipation identity:
\[
\mathcal D_v=(M_{33}-M_{11})\dot e_v=\frac{(M_{33}-M_{11})^2}{3\eta_D}\ge0.
\]
This is `confined_rate` in `core/viscoelastic.py` and `rates` in `core/visco_compaction.py`.
Verified B2 rel 0.00e+00; B3 2.150328e+02 both; B4 ev_dot=0 when mu_neq=0.

## 4. Implicit Euler residual
End-step rate \(r_v(\lambda_z,e_v,\kappa)=(M_{33}-M_{11})/(3\eta_D)\). Implicit update:
\[
\boxed{R_v=e_v-e_{v,n}-\Delta t\,r_v(\lambda_z,e_v,\kappa)=0.}
\]
Strain control: `lambda_z` prescribed; solve simultaneously for `ev`, `kappa`.
Stress control: solve for \(x=(\lambda_z,e_v,\kappa)^T\) with
\[
R_1=\frac{P_{33}(x)-\sigma_{target}}{S_\sigma},\quad
R_2=e_v-e_{v,n}-\Delta t\,r_v(x),\quad
R_3=\kappa-\kappa_n-\Delta t\,r_\kappa(x),
\]
\(r_\kappa=(1-\kappa/\kappa_{max})\langle A_\kappa\rangle_+/\eta_\kappa\) for the existing
Perzyna law. A later foam model changes this LAST rate law only, after its conjugate force
and hardening potential are derived consistently. It must NOT turn `R2` into an independent
decay-to-zero equation.

## 5. Consistent Jacobian for the coupled solve
\[
\boxed{J=\begin{bmatrix}
P_{33,\lambda}/S_\sigma & P_{33,e_v}/S_\sigma & P_{33,\kappa}/S_\sigma\\
-\Delta t\,r_{v,\lambda} & 1-\Delta t\,r_{v,e_v} & -\Delta t\,r_{v,\kappa}\\
-\Delta t\,r_{\kappa,\lambda} & -\Delta t\,r_{\kappa,e_v} & 1-\Delta t\,r_{\kappa,\kappa}
\end{bmatrix}.}
\]
ALL branch contributions must appear in `P33` and in the Mandel components used by the
rates. The Maxwell contribution cannot be omitted from a complex-step Jacobian while
remaining in the residual.

Active Perzyna branch, \(a=1-\kappa/\kappa_{max}\), \(r_\kappa=aA_\kappa/\eta_\kappa\):
\[
\partial_jr_\kappa=\frac{a}{\eta_\kappa}\partial_jA_\kappa\ (j=\lambda_z,e_v),\qquad
\partial_\kappa r_\kappa=-\frac{A_\kappa}{\eta_\kappa\kappa_{max}}
+\frac{a}{\eta_\kappa}\partial_\kappa A_\kappa.
\]
Inactive branch: Macaulay rate zero, active-set derivative zero. At the yield switch the
residual is nonsmooth; the implementation must state its active-set convention and not
pretend a unique classical derivative exists exactly at the switch.

## 6. Strain-controlled algorithmic tangent
With \(y=(e_v,\kappa)^T\), \(R(y,\lambda_z)=0\), the implicit function theorem gives
\(dy/d\lambda_z=-R_y^{-1}R_{\lambda_z}\), hence
\[
\boxed{\frac{dP_{33}}{d\lambda_z}=P_{33,\lambda_z}-P_{33,y}R_y^{-1}R_{\lambda_z}.}
\]
This is the two-internal-variable extension of `strain_tangent`. The tangent must include
Maxwell and compaction dependence through the converged internal state.
Verified B7 rel 4.365e-11 against independent central FD; B7b step-refinement stable.
NOTE: `update_strain` returns `(ev, kappa, iters, rn)` — NO stress. Reconstruct `P33` via
`_state(lam, ev, kappa, p)[0]` when verifying the tangent.

## 7. Residual scaling and convergence contract
\[
S_\sigma=\max\left(1,|\sigma_{target}|,\mu_{eq}+\tfrac12\Lambda_{eq}\right).
\]
This avoids comparing a raw residual in pascals with dimensionless internal-variable
residuals. Internal equations remain dimensionless. A future implementation must preserve
this or document a mathematically equivalent scaling.

Required contract:
- validate NON-NEGATIVE `dt` (see amendment below), positive viscosities, admissible parameters;
- evaluate a SCALED residual norm with a stated tolerance;
- use a consistent Jacobian of EVERY residual equation;
- safeguard the line search and enforce `lambda_z > 0`;
- verify `kappa_n <= kappa <= kappa_max` at the converged root;
- return iteration count and final scaled residual on success;
- raise an explicit convergence exception on failure — never return the last unconverged
  iterate as a valid state.

### VERIFIED AMENDMENT — dt semantics
The original package text said "validate positive dt". Live behaviour, measured:
- `dt < 0` raises `RuntimeError` (B9a-neg PASS);
- `dt = 0` is ADMITTED with `ev`, `kappa` frozen and rn = 3.33e-17 (B9a-zero PASS).
At `dt = 0` the residual collapses to `ev = ev_n`, `kappa = kappa_n`, `P33 = sigma_target`,
i.e. the FROZEN-INTERNAL ELASTIC PREDICTOR — a legitimate operation. The contract is
therefore amended to NON-NEGATIVE `dt`, with `dt = 0` denoting the frozen-internal elastic
predictor. This amendment corrected the dt contract and did not call for an engine
change at that audit stage. The later M10 optimization did change source code; see the
updated live-source fingerprints in docs/M9_EQUATION_AUDIT.md.

The source engine already uses an Armijo line search, positive-stretch guard, scaled stress
residual, and an explicit `RuntimeError` after non-convergence. Verified B8: iters 6,
rn 1.388e-17. A replacement must not regress those guarantees.

## 8. Existing tests that must remain meaningful
`tests/verify_viscoelastic.py` (Milestone 3): elastic and frozen-Maxwell limits; reference
state; objectivity and Mandel invariance/symmetry; `P = dPsi/dF` by complex step;
non-negative discrete Maxwell dissipation and its exact identity; analytic small-strain
relaxation with `tau_D = eta_D/mu_neq`; full recovery after unloading; algorithmic tangent
against independent FD; first-order implicit-Euler convergence.

`tests/verify_compaction.py` (Milestone 4) additionally: objectivity with compaction;
`A_kappa = -dPsi/dkappa`; monotone bounded `kappa`; zero-stress freezing; non-negative
viscous AND compaction dissipation; stress-free compacted state; time-step order;
algorithmic tangent; confined relaxed response.

Both suites re-executed on the live copy: exit 0, exit 0.
A passing historical report is NOT a substitute for rerunning after any source change.
A test must not be reported as passed when its required data are missing or its branch
has been disabled.
