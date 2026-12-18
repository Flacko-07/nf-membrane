# M9_10_DATASET_PAIRING_AUDIT.md — M9.12 Section 1

## Verdict: M9.10 violated the A1/A2 separation. Its transport conclusion is VOID.

## Prohibited pairing found in benchmarks/m9_10_coupled_validation.py
- Mechanics kappa(P): calibrated on A1 (SW30-XLE Fig 1B thickness).
- eps_s0=0.609, dx=50 nm, A_int=1.325, target A_obs=[1.26,0.99,0.87,0.72]:
  ALL from A2 (Sepro PS20, Table 1).
- beta=3.5 bridged A1 kappa to A2 eps_s with no transferability justification.
=> A1 mechanics was used to predict A2 transport. This is the prohibited cross-pairing.

## Corrected dataset structure
A1 = commercial SW30-XLE (PA/PSf):
  - Fig 1B blue  : support thickness vs pressure  (residual, post-unloading SEM)
  - Fig 1B red   : SW30 water permeance vs pressure (LOADED)  [only 70/150 in prose]
  - Fig 1A       : permeance vs time (transient)
A2 = lab PA/PSf TFC on Sepro PS20 support:
  - Table 1 surface porosity eps_s (post-unloading LLDP)
  - Table 1 pore radius r (most-abundant)
  - Table 1 effective selective thickness dx_eff (CALCULATED)
  - Table 1 observed A_obs (LOADED), intrinsic A_int (CALCULATED)

## Rules going forward
- Calibrate A1 mechanics ONLY on A1 thickness. Validate A1 transport ONLY on A1 red permeance.
- Use A2 ONLY for the self-contained eps_s -> dx_eff -> A_obs/A_int relationship (no SW30 mechanics).
- No A1<->A2 parameter transfer without explicit justification.
- Fig 5 blue (support permeability) is A1 support measured POST-unloading at 10 bar probe.

## 150-bar digitization check
Digitized 24.645 um; prose "~26 um"; error-bar caps 22.47/26.65 (SD~2.09 um).
26 um lies within the upper cap (~0.65 SD). No correction. Report 24.6 +/- 2.1 um;
do NOT treat 24.645 as exact. All thickness targets carry ~+/-2 um digitization SD.

## Observation operator
Fig 1B thickness is RESIDUAL (post-unloading), not loaded. SEM prep delay unreported ->
treat post-release time t_prep as uncertain; report residual as a band over t_prep.
Never compare loaded-state lambda to the SEM residual thickness.
