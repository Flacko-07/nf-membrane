# M18 first-principles analysis plan

## Transport definitions

Water flux: `Jw = Vp/(Am t)` (m s⁻¹); for gravimetric collection, convert permeate mass with temperature-appropriate measured/declared density. Water permeance: `A = Jw/(TMP-Δπ)` (m Pa⁻¹ s⁻¹), valid only for positive net driving pressure and stated osmotic-pressure method. Thickness-normalized apparent permeability is `Papp=A·l` (m²) only when the chosen thickness is physically meaningful and transport assumptions permit that interpretation. NF270 is a composite; total thickness is not automatically selective-layer thickness, so label this result apparent and do not use it as intrinsic PA permeability without layer-specific transport justification. Salt rejection `R=1-Cp/Cf` is dimensionless and uses measured concentrations. Salt permeability is not determined by rejection alone; it needs an identifiable solution-diffusion/film model, concentration polarization and boundary conditions. Hydraulic permeability has units m² and direction/tensor conventions; it is not identical to water permeance.

## Mechanics

Measured total thickness engineering strain is `(l-l0)/l0` for a matched location/method and reports composite thickness change. Residual strain uses recovered thickness after declared unload/recovery time. Recovery fraction can be defined against measured initial, loaded and recovered thickness but is invalid with zero loaded deformation. In-situ deformation requires pressure-state displacement/thickness measurement and fixture compliance calibration. PA/PSf strain requires layer-resolved geometry in corresponding material state. A deformation gradient requires measured spatial coordinates/deformation, not a pressure value.

## Model-independent comparisons and statistics

For every coupon compare initial/final transport at matched chemistry, temperature, TMP and crossflow; show loading and unloading branches, their pressure-aligned hysteresis area, post-unload recovery and any persistent loss. Report raw and stabilized values. Summarize pressure-dependent permeance only where net driving pressure is valid. Between-coupon SD/intervals use coupon-level summaries; technical repeats remain nested. Instrument standard uncertainty propagates through calculated quantities. If inferential intervals are desired with n=5, use a predeclared small-sample method (e.g., t interval on coupon-level values) and present wide uncertainty honestly; no treating repeated time points as independent n. Hold out an entire coupon for predictive checks only when model parameters were identified without it; a single five-coupon lot is a pilot and cannot support broad generalization. Lot-to-lot variance needs multiple lots.

Functions in `research/m18_experimental/analysis/` calculate flux, permeance, rejection, first-order independent-input uncertainties, measured thickness strain/recovery, grouping and a baseline hysteresis metric. They do not fit M2/M16 and will not generate a dataset.
