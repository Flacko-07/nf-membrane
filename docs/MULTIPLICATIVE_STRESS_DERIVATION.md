# Multiplicative Stress Derivation

Status: derived from the Milestone 3/4 source convention and VERIFIED on the live working
copy by `benchmarks/m9_constitutive_audit.py`. See `docs/M9_EQUATION_AUDIT.md`.
Derivation only. No solver or source file is modified by this document.

## 1. Scope and notation
Authoritative convention: `core/visco_compaction.py`, supported by `core/viscoelastic.py`.
- total deformation gradient `F`
- viscous internal deformation `F_v`, with `det(F_v) = 1`
- irreversible compaction deformation `F_c = exp(-kappa/3) I`
- equilibrium branch parameters `mu_eq`, `lam_eq`
- Maxwell branch parameters `mu_neq`, `lam_neq`
- scalar viscous state in the 1-D confined reduction: `ev`

To avoid confusing axial stretch with the Lame parameter, write the axial stretch as
`lambda_z` and the equilibrium Lame parameter as `Lambda_eq`.

Branch energy and first Piola stress (`core/hyperelastic.py`):
\[
\Psi_0(G;\mu,\Lambda)=\frac{\mu}{2}(I_1-3)-\mu\ln J
+\frac{\Lambda}{4}(J^2-1-2\ln J),
\]
\[
P_0(G)=\mu G+bG^{-T},\qquad b=-\mu+\frac{\Lambda}{2}(J^2-1),\qquad J=\det G.
\]
Sign convention: compression is NEGATIVE in `P33`.

## 2. Kinematics used by the existing engine
\[
F=F_eF_vF_c,\qquad F_c=e^{-\kappa/3}I.
\]
Define
\[
s=e^{\kappa/3},\qquad \bar F=FF_c^{-1}=sF,\qquad
F_e=FF_v^{-1}F_c^{-1}=sFF_v^{-1}.
\]
The last equality holds because `F_c` is an isotropic scalar multiple of the identity and
therefore commutes with `F_v`.

Implemented energy:
\[
\boxed{\Psi(F,F_v,\kappa)=\Psi_0(\bar F;\mu_{eq},\Lambda_{eq})
+\Psi_0(F_e;\mu_{neq},\Lambda_{neq})+\tfrac12H_c\kappa^2.}
\]
The equilibrium branch is referenced to `F F_c^{-1}`; the Maxwell branch to
`F F_v^{-1} F_c^{-1}`. This branch structure must be retained when deriving stresses.

## 3. First Piola stress
At fixed `F_v` and `kappa`: \(\delta\bar F=s\,\delta F\), \(\delta F_e=s\,\delta F F_v^{-1}\).
With \(P_{eq}=P_0(\bar F;\mu_{eq},\Lambda_{eq})\), \(P_{neq}=P_0(F_e;\mu_{neq},\Lambda_{neq})\):
\[
\delta\Psi_{eq}=sP_{eq}:\delta F,\qquad
\delta\Psi_{neq}=s(P_{neq}F_v^{-T}):\delta F.
\]
Hence
\[
\boxed{P=\frac{\partial\Psi}{\partial F}=s\left[P_{eq}+P_{neq}F_v^{-T}\right].}
\]
This is exactly `pk1_full`. The Maxwell contribution is pulled back with the TENSOR
`F_v^{-T}`, not an independently guessed scalar.
Other measures: \(S=F^{-1}P\), \(\tau=PF^T\), \(\sigma=J^{-1}PF^T\), \(J=\det F\).

## 4. Mandel stresses and their roles
\[
M_{eq}=\bar F^TP_{eq},\qquad M_{neq}=F_e^TP_{neq}.
\]
Distinct roles: `M_neq` drives the isochoric Maxwell evolution of `F_v`; the SUM OF THEIR
TRACES enters the force conjugate to the isotropic compaction variable `kappa`. The trace
identity follows from cyclic invariance and the branchwise pull-back. It is not necessary
to identify `M_eq + M_neq` with a single spatial Cauchy stress.

## 5. 1-D confined reduction
\[
F=\operatorname{diag}(1,1,\lambda_z),\qquad
\boxed{F_v=\operatorname{diag}(e^{-e_v/2},e^{-e_v/2},e^{e_v}),\quad\det F_v=1.}
\]
It does NOT use `F_v = exp(ev/3) I`. Therefore
\[
\bar F=\operatorname{diag}(s,s,\lambda_zs),\quad
F_e=\operatorname{diag}(se^{e_v/2},se^{e_v/2},\lambda_zse^{-e_v}),\quad
F_v^{-T}=\operatorname{diag}(e^{e_v/2},e^{e_v/2},e^{-e_v}).
\]
Axial nominal stress:
\[
\boxed{P_{33}=s\left[(P_{eq})_{33}+e^{-e_v}(P_{neq})_{33}\right].}
\]
This is `_state`. Lateral components carry `exp(ev/2)`; do not replace the anisotropic
tensor pull-back by one scalar multiplier. Branch Mandel components:
\((M_{eq})_{ii}=\bar F_{ii}(P_{eq})_{ii}\), \((M_{neq})_{ii}=(F_e)_{ii}(P_{neq})_{ii}\).
These supply the state-dependent lateral reactions entering the compaction force.

## 6. Compaction force from the energy
At fixed `F`, `F_v`: \(\partial\bar F/\partial\kappa=\tfrac13\bar F\),
\(\partial F_e/\partial\kappa=\tfrac13F_e\). Hence
\[
\frac{\partial\Psi}{\partial\kappa}=\tfrac13\operatorname{tr}(M_{eq})
+\tfrac13\operatorname{tr}(M_{neq})+H_c\kappa,
\]
\[
\boxed{A_\kappa=-\frac{\partial\Psi}{\partial\kappa}
=-\frac{\operatorname{tr}(M_{eq})+\operatorname{tr}(M_{neq})}{3}-H_c\kappa.}
\]
Reproduces `A_kappa`. Positive value drives compaction under the compression-negative
convention.

## 7. Correction to the quarantined prototype's kinematics
The prototype's `F_v = exp(ev/3) I` and resulting scalar `exp((kappa-ev)/3)` are NOT
compatible with the source engine. The source `F_v` is isochoric with two lateral
stretches `exp(-ev/2)` and one axial stretch `exp(ev)`. The correct Maxwell pull-back is
`F_v^{-T}` as a tensor: `exp(-ev)` axially, `exp(ev/2)` laterally.

WITHDRAWN: the earlier claim that the existing engine's Piola stress needed an added
`exp(-ev/3)` factor. The existing `s * (P_eq + P_neq @ F_v^{-T})` is the correct energy
derivative. Verified: A5 rel 6.949e-16, A7/A8 rel 0.000e+00.

## 8. Required verification contract
Any later implementation must preserve: complex-step `P = dPsi/dF` at frozen `F_v`,
`kappa`; objectivity of energy and stress; `A_kappa = -dPsi/dkappa`; the exact 1-D
reduction above; the reversible Maxwell limit and its relaxation/recovery behaviour;
the algorithmic tangent checks.

## Verified audit cross-reference
| Section | Audit row | Measured |
|---|---|---|
| 1 branch energy/Piola | A2 | rel 5.724e-16 |
| 2 implemented energy | A3/A4 | rel 0.000e+00 |
| 3 first Piola | A5 | rel 6.949e-16 |
| 4 Mandel definitions | A6 | abs 0.000e+00 |
| 5 confined F_v, axial, lateral | 0.1, 0.2, A7, A7b, A8, A8b | det dev 1.110e-16; rel 0.000e+00 |
| 6 compaction force | A9 | rel 1.13e-15 (complex-step) |
