# M10 experimental design

## Ranked programme

Priorities use a transparent design criterion: first remove structural rank deficiencies
between competing responses, then reduce practical uncertainty at times/pressures where
their sensitivities differ. The synthetic sensitivity study shows that one residual
measurement per pressure gives rank 4/7 for a reduced plateau-plus-relaxation model at
four pressures; five recovery times raise it to 7/7. This is not a design calculation
for actual `FullParams`, because current priors and a same-state observation map are
unavailable. Use the table below as a pilot protocol and compute D-optimal/expected
information gain after the pilot estimates a plausible time scale.

| Priority | Measurement / protocol | Main assumptions tested and parameters informed | Models separated / uncertainty reduced |
|---:|---|---|---|
| 1 | Simultaneously measure loaded support thickness (or local axial strain) and composite permeance on the same membrane at 0, 30, 70, 110 and 150 bar. Keep loading duration and temperature fixed; then unload and measure residual thickness/permeance. | Loaded vs residual observation operators; applied-pressure to local-state mapping; whether support deformation and transport covary in one state. Informs a pressure-state response without mixing A1-like loaded and residual values. | M0/M1/M2 response; T0 vs pressure-dependent T1/T2/T3. Removes the current cross-state pairing ambiguity. |
| 2 | Record time series during each loading hold and at logarithmically spaced recovery times after unloading. Use pilot windows from about 1 s to 24 h, then extend until the residual slope is statistically indistinguishable from zero or a slower process is observed. | Maxwell relaxation time(s), permanent set plateau, dwell-time and recovery-time dependence; possibly `eta_D` only with stress/strain calibration. | M1 vs M2; one vs multiple Maxwell branches. Synthetic tests show widely spaced late recovery points carry the signature of a plateau. |
| 3 | Measure support-only hydraulic permeance under the same applied pressure/state, using matched coupons and a validated selective-layer removal protocol; also measure a pristine control. | Isolated support resistance and load dependence; T1 versus a selective-layer/interface contribution in T3. | Makes support and total resistance separable. A removed coating may alter pore mouths, so compare with a non-destructive paired method/control. |
| 4 | Quantify loaded surface porosity and pore-size distribution at the same pressure levels as permeance; repeat after unloading. Report pore access, connectivity and constrictions where the method supports them. | Modal-radius-to-pore-geometry mapping, loaded vs residual morphology, surface accessibility. | Tests T2 against bulk-only T1 and identifies whether morphology predicts the transport state. Do not call a PSD mean a spatial pore map. |
| 5 | Add axial plus two orthogonal in-plane strain directions. Repeat with the membrane rotated 90 degrees relative to the load/flow fixture if the support has an observable preferred direction. | Isotropic compaction, transverse isotropy, directional pore closure, sample orientation. | M2 isotropic vs M3 fabric; scalar vs transversely isotropic `K`. Avoid this extension if directional effects are below measurement resolution. |
| 6 | Measure selective-layer transport independently under matched temperature/pressure and characterize the support-selective-layer interface in the loaded state. | Constant PA resistance assumption and the T3 series decomposition. | Separates selective-layer change from support/interface mechanisms; needed before assigning pressure response to interface alone. |
| 7 | Acquire 3D pore morphology only if Steps 3–5 leave T1/T2 ambiguity. Use representative subvolumes with resolution no worse than about one-third of the modal pore radius (roughly 2 nm for the reported ~6 nm mode), and verify representative-volume convergence. | Connectivity, constrictions, anisotropy; cell-problem boundary assumptions for T4. | Provides inputs for Stokes cell homogenization of scalar/TI/full SPD permeability. This is conditional because A2’s current averages do not establish a need for 3D imaging. |
| 8 | For aqueous NF/ML extensions, record feed composition, individual solutes, pH, ionic strength, temperature, pressure, recovery, flux, rejection, fabrication and sample identity. | Chemistry/fabrication-to-performance and operational-condition dependence. | Builds a future grouped-validation dataset; does not identify mechanics without the matched measurements above. |

## Resolution and controls

- **Pressure:** calibrated transducer uncertainty at most 1 bar; use the published
  pressure levels for comparability and add 5–10 bar spacing only around a detected
  transition. Record the local transmembrane pressure, not only pump setpoint.
- **Loaded thickness/strain:** target ≤0.2 µm absolute thickness resolution when
  possible, matching the current digitization uncertainty scale; use a resolution
  criterion of at most 10% of the smallest pressure-induced thickness change. Measure
  cross-sectional/local strain without unloading for the loaded response.
- **Permeance:** target ≤5% repeatability and report replicate SD separately from
  instrument uncertainty. Include feed/retentate temperature and concentration so that
  viscosity/osmotic corrections are explicit.
- **Time:** sample at least 5 points per decade over the pilot relaxation window; each
  pressure hold must be long enough to observe a transient or explicitly report it as
  unresolved. Use a fixed recovery boundary condition and record when post-unloading
  imaging begins.
- **Direction:** target strain uncertainty below 10% of the smallest directional
  difference considered scientifically meaningful. Measure two in-plane axes and the
  membrane orientation; do not fit a general tensor from through-plane flux alone.
- **Pore imaging:** for a 5–6 nm modal pore, ≤2 nm voxel/point-spread scale is a minimum
  for modal-scale connectivity claims, not a guarantee of a representative volume.
  Report segmentation threshold and resolution sensitivity. If infeasible, limit claims
  to accessible porosimetry/PSD statistics.
- **Replicates and controls:** at least three independent coupons per pressure/protocol
  for a variance estimate; include pristine, uncoated support, coated TFC, and a
  reversible pressure-cycle control. Track coupon ID through all destructive and
  non-destructive observations.

## Data format

One long-form row per coupon, time, pressure and measurement, with at minimum:

`sample_id, dataset_id, membrane/fabrication batch, layer, pressure_hydraulic,
TMP, pore_pressure_if_measured, alpha_assumption_if_modeled, temperature, time_since_step,
loading_or_recovery_state, measurement_name, value, unit, replicate_id, uncertainty_type,
instrument_resolution, source_method, raw_file, checksum`.

Store actual loaded and post-unloading states separately. Store below-detection and
missing values with explicit censoring/status fields; do not replace them with zero.
Attach a pre-registered observation map to each output (e.g., local loaded strain,
residual thickness, support-only flux, composite permeance).

## Design analysis after pilot

1. Estimate a pilot range for relaxation time and loading threshold from time-series
   data, with uncertainty; do not transfer those values between membrane systems.
2. Build a scaled sensitivity matrix for each physically admissible candidate model
   using the planned observation operator and estimated measurement covariance.
3. Exclude designs with deficient rank for the parameters required by the scientific
   question. Among the remaining feasible designs, compare condition number and
   `log det(Fisher information)` (equivalently a local Gaussian expected-information
   proxy) against cost and sample damage.
4. Hold out at least one complete pressure/time protocol for prediction. Do not use
   individual time points from one trajectory as if they were independent membranes.
5. Choose 3D imaging only if the scalar/TI alternatives make materially different
   predictions that the lower-cost measurements cannot discriminate.

Actual parameter covariance and EIG are deferred until pilot data justify parameter
ranges. The synthetic rank study is illustrative and remains in a separate synthetic
artifact, never in the Davenport observation tables.
