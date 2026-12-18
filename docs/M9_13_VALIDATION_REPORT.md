# M9.13 VALIDATION REPORT — A1-only coupled mechanics-transport

## Central question
Can irreversible compaction of the SW30-XLE support explain the pressure-dependent
decline in its OWN composite water permeance, without an arbitrary kappa->surface-
porosity fit?

## Verdict
PARTIAL. A1 proves the coupling EXISTS (by elimination) but CANNOT identify the
support mechanism. Full quantitative validation on A1 is impossible from
Davenport 2020, because the SW30 support was never isolated and independently
characterized.

## What A1 proves (dataset-compliant, no A2 transfer)
1. Composite resistance rises monotonically with compaction pressure:
   R_obs = 1/A_obs: 0.415 (30 bar) -> 0.893 (150 bar), factor 2.15.
2. Irreversible compaction (foam diagnostic, M9.12) rises monotonically:
   kappa = -ln(L/L0): 0.214 (30) -> 0.942 (150 bar).
3. PALS (Davenport Sec 3.1.3): PA selective layer does NOT irreversibly compact;
   free-volume radius 0.246 nm unchanged; intrinsic permeability pressure-independent.
4. By elimination, the entire composite resistance increase originates in the
   support layer. Support-compaction -> transport-decline coupling is CONFIRMED
   qualitatively on A1.

## What A1 cannot prove
- The support MECHANISM: (a) bulk hydraulic resistance increase vs
  (b) interfacial selective-layer path-lengthening from surface-pore blocking.
- A1 has no independent support permeability (Fig 5 is A2 Sepro) and no A1
  surface porosity (Table 1 / Fig 6 are A2 Sepro). The series decomposition
  1/A_obs = 1/A_sel + 1/A_sup cannot be closed on A1.
- kappa_d unidentifiable (M9.12): experiment never reaches densification.
- M_conf unidentifiable from residual thickness (elastic strain recovers).

## State-consistency caveat (loaded vs residual)
Fig 1B blue thickness = RESIDUAL (post-unloading SEM). Fig 1B red permeance =
LOADED (measured under pressure). A predictive transport model must use the LOADED
support state, not the residual. The loaded state requires M_conf (unidentifiable
from A1 residual data), adding an elastic-recovery uncertainty band.

## Cross-check with A2 (reported, NOT merged into A1)
A2 (Sepro PS20) independently validates the interfacial transport relationship:
A_int = A_obs * (dx/dx_eff) = 1.325 +/- 0.042 LMH/bar (constant, CV 3.2%).
This is A2 evidence supporting mechanism (b), but it is NOT transferable to A1
without a separate transferability study.

## Final decision (M9.13 Section 11)
Primary   : B — existing A1 measurements are insufficient for a QUANTITATIVE
            mechanics-to-transport relationship (mechanism identification blocked).
Secondary : C — a physically-grounded interfacial connectivity variable is required,
            and it must come from a mechanistic model (Xu 2024 porosity evolution or
            Danalou Ramon-Hoek path-length), NOT a fitted kappa->porosity bridge.
Not A     : mechanics alone does not quantitatively predict A1 transport here.
Not D     : no evidence the constitutive form is wrong; the gap is observational.

## What would unblock full validation
- A1-specific isolated-support measurements DO NOT EXIST in Davenport 2020.
  => Full A1 mechanistic validation is impossible from this paper alone.
- The viable path: use A2 as the mechanistic testbed (it has surface porosity +
  effective thickness + permeance + support permeability) and treat A1 as the
  commercial anchor confirming the composite decline is support-driven.
