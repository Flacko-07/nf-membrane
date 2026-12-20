# M19-A measurement and metrology matrix

All instrument models, ranges, resolutions and calibrations below are **UNKNOWN** because no project equipment inventory is recorded. A supplier/facility page does not establish that the project has an instrument. Fill the unknown fields from instrument nameplates/manuals and current calibration records before protocol lock.

## Measurement matrix

| Measurement | Instrument / range / resolution | Calibration required | Uncertainty and covariance to retain | Scientific purpose |
|---|---|---|---|---|
| Feed/inlet pressure history | Pressure transducer; model UNKNOWN; range UNKNOWN; resolution UNKNOWN | Traceable pressure reference over actual operating range, zero/span, time response and installed-line check | Calibration, resolution, drift, hysteresis, dynamic lag; covariance with outlet sensors if shared reference | Actual feed-side pressure/ramp/hold; not TMP alone |
| Retentate/outlet pressure history | Pressure transducer; model/range/resolution UNKNOWN | As above, installed at cell outlet | Shared reference, lag, drift, tubing head and pulsation | Pressure drop and TMP reconstruction |
| Permeate pressure history | Transducer or verified atmospheric reference; model/range/resolution UNKNOWN | Reference/zero and installed condition | Offset/drift and common-mode pressure-reference covariance | Required for TMP, particularly if permeate side is pressurized |
| Crossflow/feed flow | Flowmeter; technology/model/range/resolution UNKNOWN | Traceable volumetric/mass flow over working range, fluid/temperature effects | Calibration, pulsation, viscosity/temperature dependence, within-run CV | Control hydrodynamics and concentration polarization |
| Permeate volume or mass/time | Balance plus collection vessel or calibrated volume device; range/resolution UNKNOWN; clock UNKNOWN | Traceable mass/volume and time; evaporation/retention/recovery checks | Resolution, tare, collection timing, evaporation, hold-up and density covariance | Flux `Jw=Vp/(Am t)`; independent collection windows |
| Temperature | Feed and permeate probes; model/range/resolution UNKNOWN | Traceable temperature reference, immersion/placement and response | Calibration, gradients, drift; covariance with viscosity/osmotic calculations | Control viscosity, membrane state and concentration conversion |
| Feed/permeate pH and conductivity | Meters/probes; model/range/resolution UNKNOWN | Traceable buffers and conductivity standards at relevant temperature | Standard uncertainty, electrode drift, temperature compensation, shared standards | Chemistry control and screening; conductivity is not universally a unique salt concentration |
| Feed/permeate concentration | Method/instrument UNKNOWN (e.g. validated ion assay); range/resolution UNKNOWN | Matrix-matched standards, blank, spike/recovery, replicate assay | Calibration curve, dilution, sample handling, LOD/LOQ, shared standards/covariance | `R=1-Cp/Cf`; osmotic pressure only with suitable composition data |
| Osmotic pressure difference | Derived from measured composition and declared thermodynamic method; instrument UNKNOWN if directly measured | Validate model/standard or direct method at stated T/concentration | Concentration, temperature, model approximation and covariance | Net driving pressure; without credible Δπ, report flux, not permeance |
| Active membrane area | Cell aperture drawing/measurement; instrument UNKNOWN | Verify cell geometry and installed exposed area | Dimensional calibration, gasket intrusion and edge uncertainty | Flux denominator; correlate area error across all readings in a cell |
| Initial/recovered total thickness | Low-force gauge/profilometer; model/range/resolution/contact footprint UNKNOWN | Traceable length standard; force/contact footprint and repeated-location repeatability | Calibration, contact force compression, location heterogeneity, hydration and operator | Composite residual thickness only; not direct PA or support-only strain |
| In-situ thickness/displacement | Optical or displacement sensor in rated fixture; model/range/resolution UNKNOWN | Calibrate against known displacement in assembled cell; blank/window/fixture compliance and pressure dependence | Sensor scale, window/fixture deformation, temperature, alignment, drift and shared reference | Loaded total stack deformation/relaxation synchronized to permeance |
| Fixture compliance | Blank/reference geometry with displacement sensor | Characterize cell/window/seal response over the accepted safe envelope | Pressure-dependent compliance and covariance with in-situ displacement | Separate apparent membrane displacement from instrument/fixture motion |
| Layer-specific thickness/morphology | Cross-section imaging method UNKNOWN; pixel scale and uncertainty UNKNOWN | Scale reference, section preparation and segmentation validation | Field/coupon nesting, section angle, shrinkage/drying, contrast, segmentation, registration | PA/support layer evidence; prepared state limits interpretation |
| Support-only resistance | Validated separate pressure-flow fixture; instrument/range UNKNOWN | Pressure/flow/area/temperature standards; blank/edge bypass; validate PA removal handling | Removal damage, edge seal, thickness/area, viscosity and covariance with intact test | Independent support hydraulic resistance; not automatic same-state intact-layer decomposition |
| Time base and synchronization | DAQ/logger/clock UNKNOWN | Verify clock offset, sampling interval, channel synchronization | Timestamp jitter, drift, lag between pressure/flow/displacement and collection | Pressure-history observation and transient alignment |
| Feed chemistry/preconditioning | Preparation vessels and balances UNKNOWN | Mass/volume standards, solution recipe, reagent and water quality checks | Stock concentration, dilution, pH adjustment, temperature and batch covariance | Reproducible feed and osmotic condition |

## TMP and transport calculation

Retain simultaneous feed/inlet `p_in`, retentate/outlet `p_out` and permeate `p_perm`. A conventional mean-feed approximation is `TMP = (p_in+p_out)/2 - p_perm`, but the final pressure convention must match fixture geometry and be fixed before testing. Record raw channel values and any alternative convention. Do not substitute a pump set point for measured TMP. Pressure sensor offsets may be correlated; propagate their covariance rather than adding independent errors by default.

`Jw=Vp/(Am t)`. Water permeance is `A=Jw/(TMP-Δπ)` only when Δπ is obtained from suitable feed/permeate composition and a justified method. If Δπ is not defensible, flux and its uncertainty remain reportable, while permeance is not. `R=1-Cp/Cf` uses measured feed/permeate concentrations and assay uncertainty. A water-permeance change does not directly measure strain or intrinsic PA permeability.

## Uncertainty, repeatability, drift and covariance

Use calibrated standard uncertainties with source and units, not only display resolution. Repeatability is estimated from repeated standards/measurements under the fixed protocol; between-coupon variation is estimated from five parent coupons and remains separate. Pressure-state correlation within coupon is modeled as repeated measures, not independent observations. Time drift is checked with before/after standards, blanks and reference readings according to a predeclared cadence.

Shared calibration standards create covariance among pressure points, concentration estimates, area measurements and repeated runs. Feed/permeate concentration may share a calibration curve; permeance uses pressure and flux from the same state; area is common to a coupon's repeated fluxes; thickness baseline appears in every calculated strain for that coupon. Preserve source-level covariance if available. If not estimable, identify it as missing and show a justified sensitivity analysis; do not assume zero covariance silently.

For a measured-displacement method, validate fixture/window/seal compliance with no membrane or rigid reference under the same safe pressure history. The instrument reports combined motion until this blank response is resolved. Subtracting a modeled pressure response without a validated blank is not direct membrane displacement. A total composite thickness/displacement signal cannot partition PA strain from PSf support strain or interface motion.

## Model-observation mapping

| Experimental observable | M2/transport quantity mapping | Evidence type | Identifiability boundary |
|---|---|---|---|
| Feed/outlet/permeate pressure versus time | Applied hydraulic boundary/TMP history | Directly measured channels; TMP derived | Does not equal local solid effective stress without validated pressure partition/poroelastic mapping |
| In-situ total stack displacement/thickness | Total deformation/strain proxy | Direct displacement; strain derived using reference geometry | Includes fixture correction and all layers; not layer-specific strain or full deformation gradient |
| Loading-to-hold displacement trajectory | Reversible + irreversible mechanical response | Direct time series after compliance correction | Decomposing viscoelastic and compaction terms requires unloading/recovery and sufficient time window |
| Unload/recovery displacement | Recoverable and residual total deformation | Direct time series; residual change derived | M2 `kappa` is model-inferred, not directly observed; slow relaxation may mimic residual set |
| Permeate mass/volume and active area/time | Water flux | Direct inputs; flux derived | Flux is not permeance and not permeability |
| TMP, composition and flux | Composite water permeance | Derived from measurements | Requires Δπ; response integrates all layer resistances and boundary effects |
| Loading/unloading permeance at matched state | Permeance hysteresis | Derived paired endpoint/trajectory | Hysteresis can arise from mechanical, chemical, fouling, concentration-polarization or drift effects; controls needed |
| Post-unload permeance trajectory | Transport recovery/residual loss | Derived from direct flux/pressure/chemistry | Cannot assign cause to support, PA or interface without independent component evidence |
| Low-force total thickness before/after | Residual composite deformation | Direct thickness; strain derived | Not in-situ strain, layer strain, or support-specific compaction |
| Matched support-only flow and geometry | Support hydraulic resistance/permeability | Direct flow/pressure; resistance/permeability derived | Requires removal/processing and boundary validation; may not equal intact same-state support contribution |
| Segmented 3D support morphology | Pore/throat/connectivity descriptors | Image-inferred, not direct hydraulic permeability | Limited volume, resolution and preparation; graph quantities are not experimental K without independent validation |
| M2 parameter `kappa` / internal state | Compaction history variable | Model-inferred from selected equations and fit | Not directly measured; cannot be used as independent evidence for compaction |
| M2 selective-layer/support resistance split | Model prediction/decomposition | Model-inferred | Not separately identifiable from composite permeance alone |
| Directional permeability tensor | Tensor target | Not measured by scalar crossflow | Requires compatible directional fixture and registered axes; outside Level A |

## Parameters not estimated from Level A alone

Level A does not by itself identify all hyperelastic constants, Maxwell modulus/relaxation time, compaction hardening/saturation/viscosity parameters, hydraulic-pressure-to-effective-stress mapping, support porosity–permeability law, layer-specific constitutive properties, PA intrinsic permeability, interface resistance or anisotropic tensor components. Some reduced parameters may become practically estimable only after the exact observation operator, independent mechanical channel, sufficient time/pressure excitation and uncertainty are established. No new parameter is introduced in M19-A.
