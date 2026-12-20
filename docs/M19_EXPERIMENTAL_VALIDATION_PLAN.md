# M19 experimental validation plan

**Status: PLANNED / NOT STARTED.** This plan uses M18 acquisition concepts but supersedes any interpretation that a five-coupon design alone validates the complete model. No membrane measurements are reported here.

## 1. Question and estimands

Test whether pressure/time history induces a measurable mechanical state that predicts intact-TFC water-permeance loading/unloading hysteresis and residual permeance loss. Separate, where measurements permit: (i) reversible viscoelastic relaxation, (ii) irreversible support compaction, (iii) change in support hydraulic resistance, and (iv) selective-layer/interface contribution. A finding that the available data cannot separate mechanisms is acceptable and must be reported as non-identifiability.

Primary coupon-level outcomes: permeance at each stable pressure/state, loading–unloading difference at matched net driving pressure, post-unload recovery trajectory, residual permeance after a preregistered recovery period, total support/composite deformation where directly measured, and support hydraulic resistance where independently measured. Flux, permeance and thickness-normalized apparent permeability remain distinct quantities. Total thickness is not PA strain.

## 2. Design and experimental unit

Start with five independent coupons from one verified NF270 manufacturer roll/lot. Coupon is `n`; readings and pressure steps are repeated measures; sections, fields and adjacent strips are nested within their parent coupon and are not additional independent replicates. Randomize coupon test order. Record machine/cross direction, roll position, active area, seal footprint, conditioning and storage. Keep an untouched reserve if material amount permits.

All five coupons should complete the same non-destructive transport and pressure-history sequence if commissioning shows that this is safe. Plan destructive support-only and imaging pieces before cutting. Map each piece to parent coupon and target state. If the selected method cannot preserve hydrated loaded state, mark that state unmeasured; an unloaded/dried image is not a loaded morphology measurement. If sacrificing areas/strips changes channel geometry or consumes material needed for repeats, revise allocation before acquisition and report the reduced `n` for that outcome.

Five coupons from one lot can check feasibility, estimate gross within-lot variability, reveal failures, and support exploratory paired trajectories. They do not establish lot-to-lot variability or high-precision population effects. They may be inadequate for reliable parameter estimation plus independent held-out coupon validation. Use the pilot variance and scientifically meaningful effect to power a later confirmatory study; do not claim power from `n=5` without that calculation.

## 3. Mandatory pre-experiment gates

**Identity and provenance:** NF270 flat sheet (not spiral-wound element), manufacturer part, seller provenance, lot/roll, package label, receipt/invoice/COA where supplied, storage/transport state, coupon map and chain of custody. Stop if exact product or lot cannot be supported.

**Procurement and access:** membrane physically received; written facility/equipment access and responsible trained operator; no reliance on a public web listing as stock or booking.

**Pressure system and safety:** current documentation for cell, membrane holder, gaskets, pump, tubing, fittings, valves, back-pressure regulator, transducers and relief device at the chosen temperature/chemistry and maximum pressure. The assembled operating limit is bounded by its weakest component. Written risk review, guarding/containment, leak and bypass checks, and emergency depressurization plan pass. A 40-bar upper step is conditional and is not presumed approved.

**Calibration and commissioning:** in-range calibration and uncertainty for feed/inlet, retentate/outlet and permeate pressure; flow; temperature; time; mass/volume; pH/conductivity; concentration assay; active area; thickness/displacement. Verify fixture compliance and bypass with blanks; establish balance/collection recovery and system dead volume. Log calibration IDs, range, resolution, date, standards and uncertainty.

**Protocol lock:** preregister feed recipe, pressure convention and TMP equation, crossflow, temperature range, stabilization/hold rule, sequence, recovery duration, exclusions, analysis version, primary outcomes and uncertainty/covariance plan before viewing membrane outcomes.

If a gate fails, **STOP**. Commissioning with blanks/standards may continue but cannot be called NF270 experimental validation.

## 4. Measurement matrix

| Domain | Minimum observation | Timing / pairing | Why it is needed; limitation |
|---|---|---|---|
| Material | Product/part/lot, package state, coupon geometry/orientation and cut position | Once per coupon and each nested strip | Establishes identity and prevents false independent `n` |
| Feed/control | Temperature, pH, conductivity, feed composition/concentration, crossflow, active area | Continuous or time-stamped through every state | Controls viscosity, osmotic pressure, concentration polarization and comparison conditions |
| Pressure | Feed/inlet, retentate/outlet, permeate pressure; declared TMP, ramp, time and phase | Continuous history preferred; all coupon runs | Distinguishes applied feed pressure from membrane TMP and reconstructs pressure history |
| Water transport | Permeate mass/volume and collection duration; raw time trace; temperature/density basis | Each hold and recovery window | `Jw=Vp/(Am t)`. Flux is not permeance |
| Osmotic/solute transport | Feed and permeate concentration with assay method, standards and uncertainty | Matched samples at baseline and selected steady states | `A=Jw/(TMP-Δπ)` only with justified Δπ; `R=1-Cp/Cf`; rejection alone does not identify salt permeability |
| Mechanical state | Calibrated in-situ displacement/thickness or optical geometry, plus initial and recovered mapped total thickness | Baseline, pressure holds if instrument permits, unload/recovery | In-situ signal can separate relaxation from persistent deformation only after fixture-compliance correction; unloaded thickness gives residual composite set, not layer strain |
| Support transport | Matched support hydraulic resistance/permeability, orientation and pressure drop | Adjacent same-coupon piece at defined state; record PA-removal/processing | Needed to test support contribution; removal may alter support or interface and must be validated |
| Selective layer/interface | Layer thickness, defects/contact/accessibility and preparation record | Baseline and matched loaded/recovered states if state preservation validated | Separates PA/interface changes from support effects; conventional dried SEM cannot establish wet loaded morphology |
| Morphology | Registered support cross-section/3D volume, voxel scale, field, segmentation and uncertainty | Baseline, loaded, recovered matched states | Connectivity descriptors are image-inferred; limited volume and preparation can bias them. 2D images do not establish 3D connectivity |
| Data lineage | Operator, timestamp, instrument/calibration IDs, raw file hashes, evidence class and processing version | Every observation | Enables reconstruction and exclusion audit |

If support and interface-specific outcomes cannot be measured state-matched, the experiment may test net mechanics/permeance history, but cannot claim to distinguish contributions (iii) and (iv).

## 5. Pressure-history sequence

Choose the operating range only after pressure-system and membrane-holder gates pass. A candidate stepped sequence is 5, 10, 20, 30 and 40 bar followed by the reverse sequence, but exclude any step above the verified system operating limit. Specify whether values are gauge feed pressure, TMP, or both. Compute TMP from measured feed and retentate pressure plus permeate pressure under a predeclared convention; retain every channel, do not record only the set point.

1. Record as-received/precondition state and establish a common feed/temperature/crossflow baseline.
2. Install coupon with mapped orientation and gasket; perform bypass/leak check and controlled prewet/equilibration.
3. At the initial pressure, acquire synchronized pressure, flow, temperature, concentration/conductivity and permeate collection series. Log until predeclared stabilization or record failure to stabilize.
4. Apply ascending fixed pressure holds; record continuously or at a fixed interval, including ramp transients and each hold.
5. Descend through the same pressures using the same hold/logging rule.
6. Unload to zero TMP while maintaining declared feed conditions; measure recovery through the preregistered observation period.
7. Optional second cycle only if the question is predeclared; mark cycle separately and interpret it as within-coupon repeated history.

A stabilization rule such as three consecutive windows with flux and conductivity each changing by no more than a selected percentage may be considered, but both window duration and percentage are `TO BE JUSTIFIED` against pilot instrument noise, drift and scientific effect. Set a maximum hold before the run; retain unstable states instead of selectively dropping them. Recovery end time must be long enough to distinguish a plateau from merely slow recovery; that duration is `TO BE JUSTIFIED` through baseline stability and expected relaxation times, and a follow-up time point may be needed.

## 6. Mechanism discrimination

### Reversible viscoelastic relaxation

Evidence sought: within-hold deformation/transport transient and recovery after unloading, with no persistent residual deformation/permeance change after a defined recovery plateau. Requires synchronized loaded displacement and transport; flux alone does not measure strain. Failure to observe recovery within the selected window cannot prove irreversibility unless the window spans relevant relaxation time scales.

### Irreversible support compaction

Evidence sought: persistent support/composite deformation after unloading and recovery, under a validated thickness method, compared with baseline and time-matched controls. To identify this as support compaction rather than PA/interface change, layer-resolved or support-isolated mechanical evidence is required. A residual total-thickness change is only composite residual change.

### Support hydraulic-resistance change

Evidence sought: direct support-only flow/resistance with known geometry, pressure, temperature/viscosity and orientation, before/after or matched state. If PA removal is used, validate that removal does not change support geometry/permeability and quantify its effect. Compare independently measured support resistance to intact-TFC resistance at matched states. If only intact composite permeance is measured, partition is not identifiable.

### Selective-layer/interface contribution

Evidence sought: direct layer-specific deformation/defect or interfacial accessibility measurements in a state matched to permeance, alongside support resistance. A fitted PA resistance or connectivity inferred from the same permeance curve is not independent evidence. Without state-preserving preparation and a validated interface observable, report this component as unresolved.

The four mechanisms can coexist. Model comparison must not force one explanation if observables are insufficient. Report structural identifiability and practical identifiability separately.

## 7. Analysis, uncertainty and comparison

Preserve raw values/units and calculate SI quantities with versioned scripts. Compute flux from permeate amount, area and duration. Compute permeance only with net driving pressure `TMP-Δπ` and explicit concentration/osmotic calculation; quantify uncertainty in all operands. Use measured feed/permeate concentrations for rejection. Do not report salt permeability or a directional permeability tensor without an identifiable measurement model and suitable directional observations.

Maintain uncertainty components for sensor calibration, resolution, repeatability, concentration assay, area, time, density, temperature/viscosity, pressure correlation, osmotic calculation, specimen variation, nested image field, image registration and segmentation. Include covariance induced by shared standards, same pressure references and paired geometry/transport; do not default to independence where shared sources exist. Report raw covariance if estimable and sensitivity ranges if not. Missing measurements remain null. Preserve unsuccessful runs and predeclared exclusion reasons.

Fit only parameters the selected data identify. Compare on common outcomes/splits at minimum: constant permeance/resistance; support resistance measured with fixed selective resistance where applicable; elastic-only; reversible viscoelastic-only; and current irreversible M2 plus layered closure. Use identical calibration data and uncertainty assumptions. Prefer parsimonious models unless added complexity improves preregistered held-out prediction by more than uncertainty. Do not set acceptance thresholds after seeing held-out outcomes.

Pressure holdout: preselect a pressure level or complete segment withheld from parameter fitting and model selection, then predict its loading/unloading/recovery observations. Coupon holdout: no data from held-out coupon may influence fit, preprocessing choices or model selection. With five coupons, reserve-one-coupon evaluation has only four training coupons and one test coupon; leave-one-coupon-out repeats model selection and is exploratory, not an independent confirmatory test. A separately powered confirmatory study is expected.

## 8. Acceptance, stop/go and completion states

### Numerical acceptance

Before data fit, confirm constitutive objectivity, stress/energy derivative agreement, nonnegative dissipation, internal-variable bounds, elastic/recovery limits, solver convergence and layered mass balance using current tests plus independent reference checks. Demonstrate numerical refinement error smaller than a justified fraction of measurement uncertainty. The numerical tolerance/error budget is `TO BE JUSTIFIED` from solver precision and instrument uncertainty; no arbitrary threshold is added here.

### Scientific acceptance

- The preregistered model predicts held-out pressure states and, when sample size allows, held-out coupons with residuals and prediction intervals compatible with measurement uncertainty.
- It improves held-out prediction over simple baselines by an amount exceeding uncertainty and relevant to a predeclared scientific effect (`TO BE JUSTIFIED` from pilot repeatability and use case).
- Parameter/profile/posterior intervals and correlations are reported; unsupported parameters are fixed by justified external evidence or left unestimated, not silently tuned.
- Uncertainty intervals are evaluated for coverage on sufficient independent replicates; `n=5` is not assumed sufficient. Required coverage and precision are `TO BE JUSTIFIED` before confirmatory acquisition.
- Complete independent validation requires traceable specimens, state-matched direct data, frozen model/analysis, held-out prediction, provenance and uncertainty. Test success, literature agreement, synthetic results and calibration fit do not satisfy this gate.

Completion states: **commissioned** (apparatus/blank only); **acquired** (real traceable coupon data and QC); **analysed** (predeclared processing and model comparison); **independently validated** (held-out/powered evidence passes scientific criteria). M19 must report the highest state actually reached and all blocked gates.

## 9. Risks and dependencies

The M18 review does not establish NF270 India delivery, a project laboratory, pressure-rated equipment or facility bookings. High-pressure operation can damage coupons and injure users; full system rating and safety signoff precede any run. Dry FIB/SEM preparation changes hydration and cannot validate loaded morphology. Support removal can alter the target. Local microscopy fields may not represent a support volume. Small `n`, one lot, missing covariance and correlation between pressure states limit inference. M19 may establish feasibility and still be scientifically inconclusive; this is preferable to claiming a mechanism that the data cannot identify.
