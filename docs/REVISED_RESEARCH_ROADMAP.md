# Revised NF membrane research roadmap

## Central question

Can measured pressure history change TFC membrane mechanical state in a way that predicts reversible and irreversible water-permeance change? Current evidence cannot yet answer this. The roadmap prioritizes identifying mechanisms and predicting held-out observations, not adding model complexity.

## Research hierarchy

### Primary track — P0

1. Finite-strain constitutive mechanics with the current M2 as a falsifiable baseline.
2. Recoverable viscoelastic relaxation versus irreversible compaction, separated by hold and recovery observations.
3. Existing layered transport coupling, evaluated against simple constant-resistance and measured-support-resistance baselines.
4. Pressure-history dependence, including loading, holds, unloading and delayed recovery.
5. Prediction of permeance hysteresis and residual loss at held-out pressures and coupons.
6. Independent experimental validation on traceable TFC coupons.

The current equations remain a candidate model, not a privileged truth. If simpler baselines predict equally well within uncertainty, prefer the simpler interpretation. Do not fit a separate resistance or constitutive parameter when the measurement design does not identify it.

### Supporting track — P1

Parameter identifiability; sensitivity and uncertainty; experiment design; bounded comparisons to published A1/A2/Danalou/Xu/Wu observations; data provenance and reproducible scripts. Keep unlike membranes, direct measurements, derived values and digitizations separate. Published comparisons can discriminate or constrain but do not substitute for held-out NF270 validation.

### Exploratory track — P3

Tensorial pore-network models, GNN/equivariant learning, image-inferred morphology prediction and other ML. M15/M16 remain preserved as research prototypes with synthetic labels. Do not expand or integrate them into primary validation until representative real-image morphology and independently measured directional hydraulic targets exist. Synthetic performance cannot validate a commercial membrane or M2.

## Milestone order

| Order | Milestone | Gate/output | Priority |
|---|---|---|---|
| 1 | M19-A: access and preregistration | Traceable NF270 sample, qualifying assembled system, safety/calibration, locked protocol and QC | P1 gate to P0 science |
| 2 | M19-B: five-coupon pilot | Coupon-level time/pressure transport and mechanical observations, raw data, uncertainty and failures | P0 feasibility/mechanism pilot |
| 3 | M19-C: mechanism and prediction analysis | Compare elastic, reversible-viscoelastic, irreversible-compaction and transport-resistance baselines; pressure and coupon holdouts where supportable | P0 |
| 4 | M20: powered confirmatory study | Sample-size calculation using M19 variance and predeclared meaningful effect; preferably multiple lots; independent confirmation | P0 |
| 5 | M21: morphology/transport closure decision | Add state-matched support/interface measurements only if pilot residuals show the simpler closure is insufficient | P1 |
| Deferred | Tensorial graph/GNN validation | Opens only with real representative volumes and compatible directional permeability targets | P3 |

M19 is **planned, not started**. Its access/measurement gates may block before any coupon is run. Five coupons are an initial repeatability and workflow pilot, not an automatic powered hypothesis test.

## M19 definition

The protocol is in [M19_EXPERIMENTAL_VALIDATION_PLAN.md](M19_EXPERIMENTAL_VALIDATION_PLAN.md). It uses five independent coupons from one traceable lot, repeated state measurements per coupon, controlled pressure histories, measured feed/temperature, paired permeance and mechanical response, matched support and imaging specimens where feasible, predeclared uncertainty/QC, and model-independent baselines. Coupon is the experimental unit. Technical repeats and imaging fields are nested.

### Mandatory stop/go gates

- **Identity:** exact NF270 flat-sheet product, lot/roll, seller provenance, package state and coupon map documented.
- **Procurement:** receipt and traceable documents; no untraceable substitution.
- **Hardware:** cell, seals, tubing, fittings, pump, back-pressure control, relief and sensors are rated as an assembled system above the planned maximum.
- **Calibration:** pressure (all feed/retentate/permeate taps), flow, temperature, mass/volume, conductivity/pH, concentration assay and thickness/displacement methods calibrated in range with uncertainty.
- **Safety and commissioning:** written risk review; leak, bypass, blank and fixture compliance checks pass.
- **Control:** defined feed chemistry, crossflow, pressure convention/TMP, temperature, loading/hold/unload and recovery protocol; actual values logged.
- **Replication and custody:** five independently cut and identified coupons, randomized run order, source/lot and state history preserved.
- **State match:** intact-TFC permeance paired by coupon/state with deformation measurement. Support-only and microscopy results carry explicit matched-coupon/state links and preparation effects.
- **Quality:** raw files retained; missing values remain missing; calibration, covariance, failures, exclusions and processing version traceable.

Any failed gate means **STOP**. An acquisition-only pilot may test the fixture with water/blank standards before NF270 receipt; that is commissioning, not membrane data or M19 scientific completion.

## Scientific acceptance criteria (numerical thresholds not invented)

### Numerical criteria

- **Constitutive verification:** equations and derivatives agree with independent analytical/numerical references; objectivity and required symmetry hold; dissipation is nonnegative; internal variables obey declared bounds; limiting cases recover their known solutions. Tolerances must be justified from numerical precision and solver conditioning (`TO BE JUSTIFIED` per invariant where not already recorded).
- **Transport solver:** mass balance and boundary conditions close; independent solver/limit comparisons agree; time/space refinement changes predicted observables less than a predeclared numerical error budget below measurement uncertainty (`TO BE JUSTIFIED` from apparatus uncertainty).
- **Reproducibility:** pinned inputs/configuration/environment, source hashes, deterministic or characterized stochastic behavior, clean rerun and recorded per-command outcomes. Numerical tolerance for regenerated floating outputs is `TO BE JUSTIFIED`; do not silently normalize differences.

### Scientific criteria

- **Pressure-history prediction:** preregister loading paths and observables; compare predictions to full curves and held-out states with predictive uncertainty. Residual and uncertainty thresholds are `TO BE JUSTIFIED` from assay repeatability and the smallest scientifically meaningful effect.
- **Held-out pressure:** hold a pressure level/path segment out from fitting and predict it without refitting; define acceptance from a preregistered score relative to measurement uncertainty and baseline performance (`TO BE JUSTIFIED`).
- **Held-out coupon:** predictions for a coupon must be generated without using that coupon to estimate parameters or select the model. Five coupons likely cannot support stable fitting plus a strong independent coupon test; use M19 only as a pilot, then power M20. M19 can still assess a held-out pressure within each coupon and show exploratory leave-one-coupon-out behavior with wide uncertainty.
- **Uncertainty:** propagate instrument/calibration, concentration, geometry, within-coupon repeatability and between-coupon components; include covariance when shared standards/calibrations induce it. State coverage level and calibration. Coverage acceptance and minimum precision are `TO BE JUSTIFIED` using independent repeats and intended prediction use.
- **Simple baselines:** compare at minimum constant permeance/constant resistance, measured-support-resistance with fixed selective resistance where appropriate, elastic-only, and reversible-viscoelastic-only against irreversible M2. Use identical observations, split and uncertainty treatment. Added complexity passes only if held-out predictive improvement exceeds uncertainty and is reproducible (`TO BE JUSTIFIED`).
- **Independent experimental validation:** traceable samples, state-matched direct observations, prespecified analysis, independent operator/lab or independently acquired confirmatory dataset where feasible, held-out prediction and complete provenance. Literature comparison, software tests and synthetic data do not pass this gate.

## Explicitly deferred

- M15/M16 architecture changes, image-to-graph training or tensorial GNN performance claims.
- 2D/3D continuum mechanics, fabric/internal tensor states and additional Maxwell branches before data discriminate them.
- Multi-lot generalization until multiple traceable lots can be obtained.
- Mechanism-specific interface regression without an independent same-state interface descriptor.
- 40-bar operation, loaded-state microscopy or tensor permeability unless the relevant rated fixture and measurement method are established.
- Re-running historical study scripts solely for milestone optics; protect their recorded outputs.
