# M17.1 NF270 Experimental Protocol

## Pilot objective and design

Measure pressure-history-dependent water/salt transport and composite/support deformation on matched NF270 specimens while preserving specimen identity and uncertainty. Use at least **five independent coupons** from one traceable roll/lot for the first repeatability pilot. Each coupon is an experimental unit. Repeat instrument readings on the same coupon are repeated measures, not new `n`. Image fields are subsamples nested within a coupon. A second manufacturing lot is required before generalizing beyond the first lot.

Reserve matched coupons for destructive cross-section and imaging after defined states. Do not assume a single specimen can be imaged destructively at baseline, loaded and recovered. Do not use the synthetic M15 graph as a substitute specimen.

## Equipment and calibration

Minimum practical equipment: temperature-controlled crossflow coupon cell with documented active area and pressure rating; feed tank and compatible pump; calibrated inlet, outlet and permeate pressure sensors; crossflow flowmeter; balance or calibrated permeate-volume measurement; pH and conductivity meters; thermometer; analytical balance; salt analysis by conductivity/ion chromatography where required; coupon cutting tools and clean storage containers. A commercial coupon cell and basic pressure/flux measurements are sufficient for the transport pilot.

For mechanical coupling, add a low-force thickness gauge/profilometer for unloaded total thickness and a purpose-built in-cell displacement or optical measurement if pressure-state thickness is required. A caliper is not adequate for thin layer strain. PA and PSf layer thickness may require prepared cross-sections and microscopy; selective-layer thickness may need AFM/TEM or other nanoscale methods. FIB-SEM access is a separate facility task, not assumed lab equipment.

Before a campaign, calibrate pressure transducers against a traceable pressure reference over the working range, flowmeter, balance, temperature probe, pH standards, conductivity/ion-analysis standards and thickness/displacement gauge. Record instrument ID, calibration date, range, resolution and calibration uncertainty. Use cell blanks/leak checks and a bypass pressure/flow check. Report expanded or standard uncertainties and the combination method.

## Specimens and chain of custody

1. Record manufacturer, exact product `NF270 NF Flatsheet`, part/roll/lot number, vendor, invoice/COA, package label images, manufacture date if supplied, storage and transport history.
2. Assign `specimen_id` to received roll/material and `coupon_id` to every cut piece. Use immutable IDs such as `NF270-LOTxxx-C01`; record orientation (roll machine/cross direction), cutting position and dimensions.
3. Keep the manufacturer's storage state as received until a defined rinse/rehydration step. Record if the sheet arrives dry or wet. Never infer state from a product family or a filename.
4. Measure length, width, orientation and dry/as-received mass where appropriate. Store coupons separately in a labelled sealed container and document time out of package, water exposure, temperature and any preservative.
5. Randomize measurement order across the five coupons. Preserve at least one additional coupon as an untouched reserve if material allows.

## Transport sequence

Use a defined baseline feed, for example 1.0 mM NaCl in DI water at pH 7.0 and 25.0°C for water/salt performance, with pH adjusted using a specified reagent and full chemistry recorded. A separate DI-water sweep may quantify water-only pressure response. Keep feed conditions identical across the coupon set. Measure actual active area and report whether pressure is gauge or transmembrane pressure; record inlet, outlet and permeate pressure to compute TMP.

1. Leak-check the cell, install coupon with orientation and gasket recorded, and prewet according to the chosen written procedure. Use the same procedure for all coupons.
2. Stabilize at a low starting pressure (e.g. 5 bar) until flux and conductivity change are within a predeclared criterion. Log readings at fixed intervals and record the criterion and stabilization duration.
3. Run an ascending sequence 5, 10, 20, 30 and 40 bar, with a fixed, declared hold at each step. Use 40 bar only if the cell and coupon fixture are rated for it. Record TMP, feed/permeate pressure, crossflow velocity, feed/permeate temperature, pH, conductivity, permeate mass or volume and time.
4. At every stable step, calculate water flux from collected permeate volume/mass, active area and collection time. Report flux in m/s and LMH. Calculate permeance `A = Jw/(TMP - Δπ)` only with the stated osmotic-pressure method and units. Keep flux and permeance as separate measurements.
5. Measure salt rejection from matched feed/permeate concentration measurements and report method, calibration and uncertainty. Calculate salt permeability only if salt flux and membrane-side concentration difference are independently identifiable; otherwise record rejection only and do not infer `B` from rejection alone.
6. Descend through the same pressure steps. Unload to zero TMP and continue recording recovery for a predeclared duration (for example 24 h) at controlled temperature. Repeat one pressure cycle after recovery only if the pilot question requires it; mark cycle number explicitly.

Use both an initial loading history and a post-cycle history for each coupon, but do not treat them as independent specimens. If comparing with S01, explicitly state that the M17.1 sequence is a new protocol and note any differences in crossflow, salt concentration and stabilization. Do not call it a replication unless all conditions are matched.

## Mechanical and morphology measurements

- **Total thickness:** measure unloaded thickness at multiple mapped locations using a calibrated low-force method; state force/contact footprint. In-cell deformation during loading requires an optical/displacement method and fixture calibration. If only before/after thickness is possible, label it residual thickness, not in-situ strain.
- **Support/selective layers:** use cross-section microscopy after a defined baseline or terminal state. At least two independently prepared sections per coupon and multiple fields are imaging subsamples. Report section preparation, dehydration/fixation, coating, pixel scale, uncertainty and segmentation method. Do not claim hydrated thickness if preparation dried the specimen.
- **Pressure-state morphology:** choose unloaded baseline, loaded-at-pressure and post-recovery states. Use matched coupons when sectioning is destructive. A pressure-retaining or cryo-preserving preparation is needed to claim loaded state; ordinary vacuum imaging after unloading cannot establish it.
- **3D network:** serial FIB-SEM may resolve a small volume of the support. Quantify voxel size and truncation. The field must span enough thickness and lateral area to support the stated descriptors; local tomography alone cannot establish whole-support connectivity. Segment multiple volumes and report threshold/model uncertainty.
- **Descriptors:** pore-body/throat distributions, porosity, connected-component fraction, coordination/connectedness, directional tortuosity and PA/PSf interface accessibility. Distinguish measured image features from segmentation-inferred graph edges. Use an explicit watershed or segmentation method and parameter set. Report unresolved and censored features.
- **Directional hydraulic response:** through-plane coupon transport is most accessible. In-plane support permeability needs a purpose-built oriented fixture, edge sealing and control of bypass flow. It is an optional method development task until blank/edge-leak validation is demonstrated. Do not estimate a tensor from a scalar crossflow result.

## Replication and analysis

Report `n_coupon` and repeat count separately. Five coupons cut from one roll estimate within-roll coupon variability; they are not five independent lots. Report imaging fields as `n_fields` nested under a coupon. Analyze repeated pressure states with coupon as a repeated-measures unit. Record failed runs and exclude only with a predeclared reason. Keep raw time series and the derived calculation script; do not save only averaged endpoints.

## Risks and limitations

NF270 flat-sheet procurement and lot traceability in India remain unverified. Forty-bar loading can irreversibly compact a coupon; reserve uncycled references. Salt, pH and recovery can affect swelling and selectivity, so chemistry and time must be controlled. Dry/vacuum specimen preparation can alter the pore/support state. FIB-SEM samples only a limited volume and can create ion-beam artifacts. In-plane permeability is not a routine cell output. If in-situ thickness or loaded morphology equipment is unavailable, report those as missing and run separate destructive matched-state coupons rather than inventing them.
