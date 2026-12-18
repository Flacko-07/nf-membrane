# POST_UNLOADING_CALIBRATION_AUDIT.md — M9.11

## Root cause of the M9.10 failure
An OBSERVATION-OPERATOR error, not a constitutive defect. The calibration compared a
POST-UNLOADING (residual) experimental measurement to a LOADED-STATE model prediction.

## Evidence from Davenport 2020 (DOI 10.1016/j.memsci.2020.118268)
1. Section 3.1.2 (verbatim): "Because this relaxation has been shown to largely occur
   immediately after pressure release, SEM is likely only able to observe irreversible
   compaction." => SEM thickness = residual, irreversible thickness.
2. Section 2.3: SEM cross-sections are made by removing the membrane from the cell,
   immersing in liquid nitrogen ~60 s, and razor-blade fracture. Imaging occurs at
   ZERO applied pressure, after immediate viscoelastic recovery.
3. Section 2.2.2: support-layer permeability is measured "separately at 10 bar hydraulic
   pressure" AFTER compaction and removal of the SW30 -> post-unloading low-pressure probe.
4. Section 3.3.1: PSDs / surface porosity measured after compaction with the SW30 removed
   (liquid-liquid porosimetry) -> post-unloading residual surface porosity.
5. Section 3.1.1 / Fig 1B red + Table 1 A_obs: TFC water permeability IS measured at the
   compaction pressure -> LOADED-state observable.

## Observation-operator map (experimental observable -> simulation state)
| Observable                | When measured      | Simulation state to compare         |
|---------------------------|--------------------|-------------------------------------|
| Support thickness (Fig1B) | post-unloading     | RESIDUAL lambda after unload+recovery|
| Surface porosity eps_s    | post-unloading     | RESIDUAL structure (pore blocking is  |
|                           |                    | irreversible => eps_s_res ~ eps_s_load)|
| Support permeability      | post-unload @10bar | RESIDUAL structure probed at 10 bar  |
| TFC permeance A_obs       | UNDER LOAD         | LOADED-state transport               |

## The error in the M9.9/M9.10 pipeline
- m9_9_*_true_model.py: minimized |lambda_LOADED(P) - SEM_thickness(P)|.
- m9_10_coupled_validation.py: derived eps_s from that same (too small) kappa.
- Result at 150 bar: kappa ~ 0.065, eps_s ~ 0.485, A_obs_pred ~ 1.14 vs measured 0.72.
- Because the true residual thickness is set by kappa, the correct operator forces
  kappa >> 0.065, which then drives eps_s down and A_obs down. The flat prediction was
  an artifact of the wrong operator, not of the transport law itself.

## Dataset separation (MANDATORY, M9.11 Section 4)
A1 = commercial SW30-XLE (PA/PSf). Used for: thickness curve (Fig1B blue), A_obs (red).
A2 = lab-fabricated PA on Sepro PS20 support. Used for: Table 1 eps_s, r, dx_eff, A_obs, A_int.
These are DIFFERENT supports. Do NOT calibrate Sepro surface porosity against SW30 thickness.
Cross-dataset transfer assumptions must be explicit; at present none is authorized.

## Recovery constraint used correctly (M9.11 Section 7)
Davenport: permeability after release "remains within 0.2 LMH/bar of the highest-compaction
value." This is a TRANSPORT-recovery bound, applied to A_obs, NOT converted to a strain or
elastic-fraction bound. It constrains the elastic/viscoelastic recovery sensitivity of the
transport model only.
