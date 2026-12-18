# Plastic Conjugacy and Applied-Pressure Mapping

Status: constitutive derivation and identifiability assessment, VERIFIED on the live
working copy. Does not assign new foam parameters or modify the solver.

## 1. Compaction kinematics
\[
F_c=e^{-\kappa/3}I,\qquad
L_c=\dot F_cF_c^{-1}=-\frac{\dot\kappa}{3}I,\qquad
D_c=-\frac{\dot\kappa}{3}I.
\]
`F_c` isotropic ⇒ its symmetric part equals `L_c`. Positive `kappa_dot` denotes volumetric
compaction. The viscous `F_v` is isochoric and a SEPARATE internal mechanism; it must not
be conflated with `F_c`.

## 2. Stress power and the conjugate force
With \(M_{eq}=\bar F^TP_{eq}\), \(M_{neq}=F_e^TP_{neq}\):
\[
\mathcal P_c=(M_{eq}+M_{neq}):D_c
=-\frac{\dot\kappa}{3}\left[\operatorname{tr}(M_{eq})+\operatorname{tr}(M_{neq})\right].
\]
For \(\Psi_h=\tfrac12H_c\kappa^2\), \(\dot\Psi_h=H_c\kappa\dot\kappa\), so
\[
\boxed{A_\kappa=-\frac{\operatorname{tr}(M_{eq})+\operatorname{tr}(M_{neq})}{3}-H_c\kappa.}
\]
Existing rate law:
\(\dot\kappa=(1-\kappa/\kappa_{max})\langle A_\kappa\rangle_+/\eta_\kappa\).
On the ACTIVE branch,
\[
\mathcal D_\kappa=A_\kappa\dot\kappa
=\frac{\eta_\kappa\dot\kappa^2}{1-\kappa/\kappa_{max}}\ge0.
\]
Inactive branch: zero rate, zero dissipation. Verified C3a: 2.8612e+01 = 2.8612e+01.

## 3. Alternative foam hardening law: thermodynamic split
Candidate: \(\sigma_y(\kappa)=\sigma_{pl}/(1-\kappa/\kappa_d)^n\), \(0\le\kappa<\kappa_d\).
One admissible split: \(\Psi_h'(\kappa)=\sigma_y(\kappa)-\sigma_{pl}\), i.e.
\[
\Psi_h(\kappa)=\sigma_{pl}\left[\frac{\kappa_d}{n-1}
\left((1-\kappa/\kappa_d)^{1-n}-1\right)-\kappa\right]\ (n\ne1),\qquad
\Psi_h=\sigma_{pl}\left[-\kappa_d\ln(1-\kappa/\kappa_d)-\kappa\right]\ (n=1).
\]
Generalised dissipative force \(A_d=p_M-\Psi_h'(\kappa)\),
\(p_M=-\tfrac13\operatorname{tr}(M_{eq}+M_{neq})\).
On the IDEAL yield surface \(p_M=\sigma_y\): \(\mathcal D_\kappa=\sigma_{pl}\dot\kappa\ge0\).
For a Perzyna regularisation \(\dot\kappa=\langle p_M-\sigma_y\rangle_+/\eta_{foam}\):
\[
\mathcal D_\kappa=\left[\sigma_{pl}+p_M-\sigma_y(\kappa)\right]\dot\kappa\ge0
\]
on the active branch. The often-quoted `D_k = sigma_pl*kappa_dot` is exact ONLY on the
ideal yield surface; an overstress regularisation adds a non-negative overstress term.
The split is a modelling choice and must be declared.

## 4. Why applied hydraulic pressure is not the conjugate force
Prescribed confined kinematics:
\[
F=\operatorname{diag}(1,1,\lambda_z),\quad
F_v=\operatorname{diag}(e^{-e_v/2},e^{-e_v/2},e^{e_v}),\quad F_c=e^{-\kappa/3}I,
\]
\[
P_{33}=e^{\kappa/3}\left[(P_{eq})_{33}+e^{-e_v}(P_{neq})_{33}\right].
\]
A stress-controlled update prescribes `sig = P33` in this nominal measure (negative in
compression). The conjugate mean Mandel pressure is
\[
\boxed{p_M=-\tfrac13\left[\operatorname{tr}(M_{eq})+\operatorname{tr}(M_{neq})\right].}
\]
It contains the LATERAL REACTION stresses as well as the axial contribution, and depends
on the elastic branch parameters and the internal states `lambda_z`, `ev`, `kappa`.
There is no general identity `p_M = P_applied`.

Small-strain illustration (single compressible neo-Hookean branch, lateral stretches 1,
\(\lambda_z=1+\epsilon_z\)):
\[
P_{33}\simeq(\Lambda+2\mu)\epsilon_z,\qquad
p_M\simeq-\left(\Lambda+\tfrac{2\mu}{3}\right)\epsilon_z,\qquad
\frac{p_M}{P_{app}}\simeq\frac{\Lambda+2\mu/3}{\Lambda+2\mu}\ne1.
\]
This difference exists BEFORE finite-strain effects or a Maxwell branch. Verified C6b:
live 0.809516 vs closed form 0.809524.

### VERIFIED AMENDMENT — measured state dependence
Along the ADMISSIBLE monotone loading path (fixed parameters mu_eq=2e6, lam_eq=1e7,
mu_neq=1e6, lam_neq=5e6, eta_D=1e8, H_c=1e6, eta_k=1e9, kmax=0.5), the live engine gives:

| P (bar) | kappa | p_M/P_app |
|---|---|---|
| 10 | 0.0073 | 0.74967 |
| 30 | 0.0261 | 0.66994 |
| 50 | 0.0524 | 0.59706 |
| 70 | 0.0829 | 0.53398 |
| 100 | 0.1174 | 0.46246 |
| 110 | 0.1498 | 0.43404 |
| 150 | 0.1837 | 0.37015 |

Monotone, all positive (C6e), spanning a factor 2.03 WITH FIXED PARAMETERS. The ratio is
therefore not a constant even when the parameters are known. Record:
`results/audit/m9_conjugacy_admissible_path.csv`.
Earlier broad-surface sweeps that produced negative ratios or extreme magnitudes included
experimentally inadmissible states (kappa>0 held at lambda_z≈1 ⇒ tension against the
shrunken reference) and a `P_app` zero-crossing. Those extrema are WITHDRAWN as an
identifiability range.

## 5. Consequence for the M9.12 scalar fit
The scalar diagnostic inverted a relation using APPLIED PRESSURE as the driving variable.
Its fitted `sigma_pl` is an applied-pressure-scale diagnostic parameter, not the
`sigma_pl` required by a yield surface driven by `p_M`. A conversion requires, at minimum:
- independently identified `mu_eq`, `lam_eq`;
- Maxwell `mu_neq`, `lam_neq`, `eta_D`, or evidence the branch is negligible for the protocol;
- the loaded axial stretch and viscous internal state at measurement time;
- the effective stress acting through the support, including through-thickness
  hydraulic-pressure-profile assumptions;
- the loading/hold history determining the internal states.

A1 residual SEM thickness is measured AFTER pressure removal. It provides neither the
in-situ loaded stretch nor the elastic/viscoelastic parameters. The residual-thickness-only
foam fit also does not identify the confined elastic modulus. The A1 data therefore do not
uniquely identify the applied-pressure → mean-Mandel-pressure conversion.

## 6. Decision: stop parameter transfer
\[
\boxed{\text{Do not transfer the M9.12 applied-pressure }\sigma_{pl}
\text{ into the Mandel-driven engine.}}
\]
This is an IDENTIFIABILITY limitation, not a numerical-tolerance issue. Lifting it requires
independent loaded-state mechanical measurements or independently measured
elastic/viscoelastic parameters, plus a defensible effective-stress field. Scenario
calculations over assumed parameters must be labelled sensitivity scenarios, never
identified conversions. If no independent data become available, retain the scalar fit as
a separate phenomenological model and stop the engine parameter transfer.

## Verified audit cross-reference
| Section | Audit row | Measured |
|---|---|---|
| 2 conjugate force | A9 | rel 1.13e-15 |
| 2 active dissipation identity | C3a | 2.8612e+01 both |
| 2 inactive branch | C3, C4 | D=0; kappa frozen |
| 4 p_M != P_app | C6a | ratio 0.075013 at probe state |
| 4 small-strain closed form | C6b | 0.809516 / 0.809524 |
| 4 state dependence on path | C6d, C6e | 0.37015..0.74967, all positive |
