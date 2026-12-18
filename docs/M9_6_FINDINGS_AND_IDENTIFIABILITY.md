# M9.6 Findings and M9.7 Identifiability (computed, not asserted)

## Verified results (benchmarks/m9_6_transport_comparison.py)
Danalou Table S3, Veolia AD, 0/55/80/100 bar. Model 4 (SI eqs S8-S20) reproduces
measured A_TFC to <0.03% at 55/80/100 bar using the SOURCE's fitted Q. No fitting by us.

| bar | A_TFC meas | M1 bulk-only | M1+K (Q=0) | M4 (+Q) | bulk share of loss |
|---|---|---|---|---|---|
| 55 | 1.710 | 2.354 | 2.334 | 1.710 | 11.8% |
| 80 | 1.440 | 2.157 | 2.127 | 1.440 | 28.3% |
| 100 | 1.240 | 1.962 | 1.931 | 1.240 | 39.8% |

Davenport Table 1: A_int = 1.3250 +/- 0.0420 LMH/bar (CV 3.2%, n=4).
A_int = A_obs*(dx_eff/dx) verified at all 4 pressures from Table 1 alone.

## Findings
1. Bulk support densification alone CANNOT explain the loss, and the shortfall is
   strongly PRESSURE-DEPENDENT (11.8 -> 39.8%). Their single "32%" is not reproducible
   from Table S3 (registered as discrepancy).
2. Ramon-Hoek path-length correction alone contributes little (~1-2% of loss): the
   smooth dense pathway carries only ~10% of flux (SI S4.1 90/10 split).
3. Nodule DISCONNECTION is the dominant interfacial mechanism.
4. Davenport's dx_eff/dx and Danalou's 1/K are NOT transferable (H~8 vs H=5; LLDP vs SEM).

## Identifiability (M9.7), grounded in the above
- P_PA: identifiable from the 0-bar point (1 eq, 1 unknown). Verified consistent with
  geometry to ~3e-4 after enforcing eq S18 identity.
- K(eps_s): NOT fitted — read from Ramon-Hoek (2012) Fig 4 at H=5. An INPUT. Its effect
  is small, so permeance data barely constrain it. We do not hold K(eps,H) itself.
- Q: fitted independently at EACH pressure (1 eq, 1 unknown per point) => ZERO predictive
  content. 4 values only (0, 30.5, 38.5, 44.6%). Cannot identify a multi-parameter
  evolution law from this, and Q is never directly measured.
- Our kappa: identifiable from residual thickness (Davenport 63 -> 26 um).
- eta_kappa: BOUNDED ONLY (compaction near-instantaneous; no creep over 12 h).
- mu_eq, lam_eq: only the combination M_conf = mu_eq + lam_eq/2 from confined compression;
  separation requires independent E, nu or lateral data.
- Viscoelastic (mu_neq, lam_neq, eta_D): NOT identifiable from endpoint/steady-state data.

## Defensible contribution (hypothesis, bounded by prior art)
NOT novel: mechanics<->transport coupling; resistance-in-series; viscoelastic compaction
(Xu KV, Hussain, Kurokawa); interface-layer / interfacial resistance (Xu, Danalou,
Ramon-Hoek); support-dominant irreversible compaction with elastic PA.

Candidate gap, now evidenced:
- Xu 2024 is RECOVERABLE Kelvin-Voigt: SI eqs 16-17 drop the Hookean and dashpot terms;
  on unloading sigma->0, eq 22 gives eps->0, eq 12 gives phi_f->phi_f(0), eq 28 gives
  phi_cp->phi_cp(0). NO permanent set. Verified from the equations, not inferred.
- Danalou's Q is fitted per pressure, not evolved from mechanics.
=> Neither supplies a thermodynamically-derived IRREVERSIBLE internal variable coupled
   to transport accessibility. Our kappa + dissipation inequality + finite-strain
   objectivity + consistent tangent is the candidate original contribution.
REQUIRED NEXT: derive an accessibility variable (Q-like) as a function of kappa/eps_s
with its own non-negative dissipation, rather than importing Q as a free parameter.
Pressure-history path dependence remains UNVALIDATED (Wu transitions show no notable
change; Davenport compaction near-instantaneous) — a falsification risk, not a result.

## Still missing
Davenport Fig 1B intermediate / Fig 5 blue / Fig 6 PSD (WPD, user host).
Davenport SI (dx_eff geometric method, Figs S2/S3/S11).
Ramon-Hoek (2012) K(eps_s,H) function.
Model 3 (surface-pore-accessibility) requires Fig 5.
