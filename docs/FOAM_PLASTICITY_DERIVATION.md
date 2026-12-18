# FOAM_PLASTICITY_DERIVATION.md — Model B (diagnostic; does NOT modify the verified engine)

## 1. Kinematics (consistent with existing decomposition)
F = Fe Fv Fc,  Fc = exp(-kappa/3) I,  Jc = exp(-kappa),  kappa in [0, kappa_d).
kappa_d = asymptotic densification limit. NO hard cutoff: the flow stress diverges as
kappa -> kappa_d, so finite pressure can never reach it.
For the 1D confined DIAGNOSTIC we use the axial irreversible compaction strain
kappa_ax = -ln(lambda_residual); the volumetric/engine kappa is recovered on integration.

## 2. Helmholtz free energy (stored hardening separated from dissipation)
Psi(Fe, xi_v, kappa) = Psi_e(Fe) + Psi_v(xi_v) + Psi_h(kappa)
Psi_h = STORED hardening (densification contact) energy, not heat.

## 3. Sign convention (compression)
p_m = tr(sigma)/3 < 0 in compression. Define compressive pressure p = -p_m >= 0.
Use Mandel mean pressure p_bar = -tr(M)/3 >= 0 as the plastic driving force.

## 4. Yield condition
f(p_bar, kappa) = p_bar - sigma_y(kappa) <= 0
sigma_y(kappa) = sigma_pl / (1 - kappa/kappa_d)^n
sigma_y(0)=sigma_pl (plateau onset); sigma_y -> infinity as kappa -> kappa_d (lock-up).

## 5. Stored/dissipative split of the flow stress (addresses the M9.12 Section 4 warning)
sigma_y(kappa) = sigma_D + sigma_S(kappa)
  sigma_D = sigma_pl                              (dissipative cell-collapse plateau)
  sigma_S(kappa) = sigma_pl[(1-kappa/kappa_d)^-n - 1]  (stored densification hardening)
Psi_h(kappa) = integral_0^kappa sigma_S(k') dk'
  = sigma_pl{ kappa_d/(n-1) [ (1-kappa/kappa_d)^(1-n) - 1 ] - kappa }   (n != 1)
  = sigma_pl{ -kappa_d ln(1-kappa/kappa_d) - kappa }                     (n == 1)
so that Psi_h'(kappa) = sigma_S(kappa).

## 6. Plastic flow rule (associative, volumetric)
Dp = -(kappa_dot/3) I  (trace Dp = -kappa_dot, volume loss).  kappa_dot >= 0 (no dilation).

## 7. Kuhn-Tucker + consistency
f <= 0 ;  kappa_dot >= 0 ;  kappa_dot * f = 0 ;  kappa_dot>0 => f=0 and f_dot=0.
Plastic multiplier lambda_dot = kappa_dot (since df/dp_bar = 1).

## 8. Clausius-Duhem / non-negative dissipation
D_plastic = [ p_bar - Psi_h'(kappa) ] kappa_dot
          = [ sigma_y(kappa) - sigma_S(kappa) ] kappa_dot      (on yield, p_bar=sigma_y)
          = sigma_D kappa_dot = sigma_pl kappa_dot >= 0.
Total D = D_v + D_plastic >= 0 (elastic reversible, D_e=0). The densification hardening
sigma_S is STORED (Psi_h), not dissipated; only sigma_D dissipates. Both the fully-stored
split above and the fully-dissipative limit (Psi_h=0, D=sigma_y kappa_dot>=0) satisfy
D>=0; the partition is a modeling choice that must be stated, not assumed.

## 9. Quasi-static closed form used by the diagnostic (rigid-plastic idealization)
On the yield surface p_bar = sigma_y(kappa) = applied pressure P:
kappa(P) = 0                                   if P <= sigma_pl
kappa(P) = kappa_d [ 1 - (sigma_pl/P)^(1/n) ]  if P >  sigma_pl
lambda_residual(P) = exp(-kappa(P));  thickness = L0 * lambda_residual.
This is bounded by kappa_d for all finite P -> numerically stable near densification.

## 10. Identifiability consequence
Residual thickness sets kappa(P) and therefore identifies (sigma_pl, kappa_d, n) but is
INSENSITIVE to M_conf (elastic strain recovers on unloading). M_conf requires a LOADED
observable (in-situ thickness or loaded transport), which SW30 SEM does not provide.
