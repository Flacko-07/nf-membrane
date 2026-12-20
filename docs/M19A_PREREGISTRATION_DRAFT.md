# M19-A preregistration draft

**Status: DRAFT — NOT PREREGISTERED, NOT APPROVED, NOT LOCKED.** Values marked `TO BE JUSTIFIED` must be set before acquiring NF270 outcome data. This draft cannot be represented as an experiment already performed.

## Research question and hypotheses

**Primary question:** Does a controlled pressure history produce a measured total mechanical-state trajectory that predicts reversible and residual change in intact-TFC water permeance under matched chemistry and temperature?

**Primary hypothesis (directional, conditional):** Within a coupon, loading/hold/unloading/recovery history produces a reproducible permeance trajectory associated with the calibrated measured mechanical trajectory; the mechanical/history observation improves held-out pressure prediction of permeance relative to a constant-permeance baseline by more than measurement uncertainty. The minimum relevant effect and acceptance margin are `TO BE JUSTIFIED` from instrument repeatability and researcher-approved scientific relevance.

**Secondary hypotheses:** (1) a reversible viscoelastic baseline predicts hold and recovery trajectories without residual state once recovery is complete; (2) if residual total deformation and permeance loss persist after a justified recovery horizon, an irreversible-state model may improve held-out prediction; (3) independently measured support resistance explains some composite change beyond a constant selective-resistance baseline; (4) an interface/selective-layer contribution remains unresolved unless independently measured same-state observables add predictive information. The last two are not testable from composite permeance alone.

## Outcomes and experimental unit

**Experimental unit:** one independently cut NF270 parent coupon from a traceable single lot. Target `n=5`; all pressure steps, time points, assay repeats and image fields are nested repeated/subsample observations.

**Primary outcomes:** (a) within-coupon water-permeance trajectory during a preapproved pressure loading/hold/unloading/recovery history, calculated only for states with defensible net driving pressure; (b) synchronized calibrated total displacement/thickness trajectory; (c) paired relation between mechanical trajectory/history and permeance trajectory, assessed on held-out pressure state/segment. Primary summary choice and smallest relevant effect: `TO BE JUSTIFIED` before registration.

**Secondary outcomes:** water flux; rejection where valid concentrations are measured; loading/unloading hysteresis metric; recovery trajectory and residual permeance after the fixed recovery horizon; initial/recovered total thickness; support-only resistance or image-derived descriptors only if separately validated and explicitly secondary. Salt permeability and directional permeability tensor are not primary outcomes and will not be inferred from rejection or scalar flux alone.

## Eligibility and specimen handling

Include only confirmed DuPont FilmTec NF270 NF Flatsheet with recorded manufacturer part and traceable lot/roll. Do not substitute an element or another NF product. Record package/receipt state, storage/transport, roll position, orientation, dimensions, coupon cutting, conditioning and all transfers. Five coupons are randomized for run order after cutting/map. Each specimen receives immutable IDs; nested strips retain parent ID and are never counted as independent coupons.

## Protocol draft

1. Complete identity, safety, assembled-system rating, calibration, leak/bypass, blank and fixture-compliance gates before membrane installation.
2. Use a written feed recipe, controlled temperature and crossflow. Chemistry, target temperature, crossflow, prewet/conditioning and equilibration values are `TO BE JUSTIFIED` and must be locked before outcomes.
3. Record actual feed/inlet, retentate/outlet and permeate pressures; define TMP before testing. Candidate convention: mean feed pressure `(p_in+p_out)/2` minus `p_perm`, subject to fixture validation. Preserve raw synchronized channels.
4. Measure baseline transport and mechanical signal. Verify stable collection/assay and sensor reference behavior.
5. Apply an ascending stepped pressure history, holds and descending sequence only within the documented assembled-system operating envelope. Pressure levels, ramp rate, hold duration, number of points and maximum pressure are **TO BE JUSTIFIED** from rated equipment, safety review, material integrity and measurement discrimination. The 5–40 bar range remains a candidate only; 40 bar is not authorized.
6. During each ramp/hold/unload, log pressure, flow, temperature and displacement continuously if possible; collect permeate at a fixed declared interval and measure feed/permeate chemistry at preselected states. Sampling frequency is `TO BE JUSTIFIED` from sensor dynamics and expected response time.
7. Unload by a declared controlled path to zero TMP, then observe recovery at a fixed temperature/feed/flow or specified unloaded condition. Recovery duration and sampling schedule are `TO BE JUSTIFIED` from expected time scales and a plateau rule. If the end of observation is reached before plateau, classify recovery as right-censored/not resolved, not irreversible.
8. Preserve unstable/non-stabilizing observations and all raw files. Do not selectively discard time points based on apparent agreement with a model.

Stabilization rule (candidate, not locked): predeclare fixed successive windows and require flux plus conductivity/chemistry to remain within a chosen tolerance for consecutive windows, with maximum hold and a `not stabilized` flag. Window duration, tolerance, consecutive count and maximum hold are `TO BE JUSTIFIED` using pilot instrument repeatability, drift, membrane transients and intended effect. The threshold may not be selected after seeing the desired model result.

## Quality control and exclusion rules

**Required QC:** verified identity/lot; calibration in range; synchronized time; leak and bypass pass; feed/temperature/crossflow limits; pressure within approved envelope; stable area/seal; fixture compliance characterized; blank/reference before/after; collection recovery; analytical standards and replicate checks; raw files checksumed; code/config versions recorded; no missing-to-zero substitution.

Exclude a full run/state from primary quantitative analysis only for a preregistered objective failure: failed/expired/out-of-range calibration; documented leak/bypass; sample identity/lot failure; pressure beyond approved limit; instrument saturation or time synchronization failure; lost/unrecoverable raw file; or contamination/chemistry deviation beyond the predeclared allowable range. Allowable ranges are `TO BE JUSTIFIED` from calibration, safety and control capability. Keep excluded records and reason codes. A scientifically unusual but technically valid response is not an exclusion. Report both all valid runs and any prespecified sensitivity analysis.

## Statistical analysis

Show every coupon trajectory. Calculate flux and permeance with propagated uncertainty and explicitly record covariance/shared calibration sources. Use within-coupon paired contrasts at matched pressure/TMP, temperature, feed composition, crossflow and cycle. Summarize coupon-level effects with between-coupon variability; assay/technical repeats and pressure states remain nested. Report source-level uncertainty and missing covariance; perform sensitivity analysis when covariance cannot be estimated.

Five coupons constitute an exploratory one-lot pilot. Report observed within-coupon repeatability and between-coupon spread with wide small-sample intervals; do not assert population power. Pressure-state observations are correlated. A reserved pressure or segment can provide exploratory held-out pressure prediction if model fitting/selection is frozen without that state. Coupon-level leave-one-out can be reported as exploratory but is unstable at `n=5` and does not count as independent confirmatory validation. Do not use the same held-out coupon to tune data processing or choose model family.

M20 sample-size inputs: primary paired endpoint and smallest meaningful effect `delta`; between-coupon SD and within-coupon covariance from pilot; instrument/assay uncertainty and covariance; desired type-I error/power or interval precision; multiplicity and repeated-measure structure; lot variance/number of lots; expected attrition/failure; and held-out prediction goal. Values must be justified and a suitable paired/mixed-model power or precision calculation performed before confirmatory sampling.

## Model comparison and holdout

Freeze data transformation, fit code, initial/boundary assumptions and selection rule before model comparison. Candidate baselines: constant permeance/constant resistance; reversible mechanical response without permanent state; and current irreversible M2 with its existing layered transport closure. Add a measured-support-resistance baseline only if support data are independently obtained with validated processing. Do not include interface resistance as an estimated mechanism absent an independent state-matched interface descriptor. Do not introduce new constitutive equations/parameters in M19-A.

Use the same training observations and uncertainty assumptions for all candidates. Calibration targets are not independent evidence for that calibrated mechanism. Compare pressure-held-out predictions (loading and unloading if both are observed) against data and predictive uncertainty; report parameter identifiability, correlations and profile/interval uncertainty. If the dataset cannot identify a parameter, do not report a point estimate as a physical material property. Held-out coupon prediction is exploratory only for five coupons; definitive validation is deferred to a powered M20 dataset.

## Acceptance criteria

Numerical prerequisites: existing M2 and transport solver verification remains passing under the recorded supported environment; confirm no code/parameter changes; propagate numerical error below a justified part of measurement uncertainty (`TO BE JUSTIFIED`). Scientific pass requires the preregistered mechanical-history model to predict held-out pressure data with uncertainty compatible with measurements and to improve over the simplest relevant baseline beyond uncertainty and a predeclared effect (`TO BE JUSTIFIED`). All gates in M19-A feasibility must pass. No numerical thresholds are invented in this draft.

Failure, inconclusive comparison, inability to reach a recovery plateau, or inability to measure mechanics are valid outcomes. This pilot cannot by itself establish lot-general validity or fully separate PA/interface resistance.

## Limitations and lock record

Limitations: one lot; five exploratory coupons; uncertain acquisition/access; composite displacement may not resolve support deformation; no direct local effective stress; possible coupling among swelling, concentration polarization, fouling, temperature and transport; destructive support/morphology processing can change state; pressure-state 3D morphology and directional permeability are not assumed available; Level A alone cannot identify the full M2 parameter set.

Before calling preregistered, the researcher and operator must resolve every `TO BE JUSTIFIED` field, attach the final protocol/config/analysis hash, specify date and version, approve exclusions and primary outcome, and lock the record in an appropriate registry or immutable timestamped repository record before acquisition. Until then this file is a draft only.
