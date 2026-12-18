# COMPETING_MODEL_XU2024.md — prior art (open access, PMC11097391, CC BY)
Xu C, Wang Z, Hu Y, Chen Y. EST 58(19):8587-8596 (2024). DOI 10.1021/acs.est.4c01639.

## Formulation (extracted from open full text)
- Support-only; active layer thickness h and permeability P_a FIXED.
- Support = flat sheet thickness L; finger-like pores = cylindrical pores (fraction phi_cp)
  traversing L; sponge-like pores = open-cell foam (porosity phi_f).
- Eq 1: mass conservation links foam density rho_fp(t), solid density rho_sp, phi_cp(t), strain eps(t).
- Eq 2: KELVIN-VOIGT viscoelasticity: eps(t) via creep compliance D_m(t) (density-dependent)
  and solid-polymer compliance D_sp; sigma = normal stress.
- Eqs 3-5: Monte Carlo minimum-resistance transport pathway (MRTP) + resistance-in-series.
  R_wi probe resistance; lengths h_Ai,h_Fi,h_CPi; permeabilities P_Ai,P_Fi,P_CPi
  [L m^-1 h^-1 bar^-1]; periodic cell 28x28 um; 10000 probes/cell.
- "Interface layer": top foam region (<2h ~400 nm) where MRTPs concentrate; its resistance
  grows from ~1% to ~30% of total at 50 bar during compaction.
- Structural evolution: phi_f(t), phi_cp(t), eps(t); lateral expansion into cylindrical pores
  at Poisson ratio nu.

## Fitted / input parameters (xu2024_model_parameters.csv)
- NF-90: D_kv=6.4e-8 Pa^-1, tau0=1500 s (Fig 3A). SW-30: D_kv=3.3e-8 Pa^-1, tau0=200 s (Fig 3B).
  Validated vs literature compaction flux-vs-time up to 70 bar (normalized permeance).
  Also EPS2, SWC4 (Fig S5), NF-270 (Fig S6c).
- Baseline (Table S1/Fig 4): rp0=10 um, phi_cp0=0.1, phi_f0=0.6, L0=200 um, pore density ~320/mm^2.
  Predictive D_kv=5.0e-8 Pa^-1, tau_kv=15 min. Optimal phi_f0 ~0.73 (trade-off).
- D_kv is creep COMPLIANCE [Pa^-1]: larger => more compliant => more compaction.
  tau0 sets time-to-steady but NOT final permeance; nu near 0 has minimal steady-state effect.

## Assumptions / limitations
Small strain; neglect in-plane forces; uniform thickness; identical foam cells; no PSD (eq 6);
active layer fixed; Kelvin-Voigt is a RECOVERABLE (retarded-elastic) solid — no explicit
irreversible internal variable stated. Whether irreversibility enters via density-dependent
compliance or frozen structure must be verified in SI (eqs 1-5 derivations).

## Mathematical comparison to our formulation (candidate differences, to verify)
- Kinematics: Xu small-strain eps(t); ours finite-strain F=Fe Fv Fc (objective).
- Irreversibility: Xu KV recoverable (loading transient); ours explicit kappa with unloading
  memory + dissipation proof. CANDIDATE gap — confirm Xu does not model permanent set.
- Thermodynamics: Xu no potential/dissipation inequality stated; ours Clausius-Duhem, D>=0.
- Transport: Xu pore-scale MC MRTP + interface layer; ours homogenized Darcy+KC (Model 1).
- Numerics: Xu no consistent tangent/verification reported; ours complex-step tangent + 41 tests
  + convergence.
- SHARED (NOT novel): mechanics<->transport coupling, resistance-in-series, interface-layer idea.
