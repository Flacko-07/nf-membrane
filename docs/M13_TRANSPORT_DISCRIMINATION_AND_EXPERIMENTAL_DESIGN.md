# M13 — Transport model discrimination and paired experimental design

## Scope and evidence audit

M13 tests whether pressure-dependent support resistance is enough to predict composite transport and whether the available evidence can identify a morphology-based interfacial term. It uses Danalou et al. 2026 Table S3 for one Veolia AD TFC series: pressure-matched composite permeance, strain-corrected support permeance and support surface porosity at 0, 55, 80 and 100 bar. The reported 150-bar TFC permeance (0.96 LMH/bar) has no corresponding Table S3 support-permeance row and is excluded from model fitting and scoring.

The source distinguishes observations from fitted quantities. The composite permeances are measured; support permeance is measured after selective-layer removal and corrected for total strain; surface porosity is image-derived; the Ramon–Hoek factor is read from a prior model; the disconnected-nodule fraction Q is adjusted at each pressure to reproduce composite permeance. Q therefore contains no independent evidence that nodules actually disconnected. The paper reports a 41% reduction in mean support-surface pore diameter, which is not a measurement of polyamide/support contact or connected transport pathways. The source SI does not report sample counts, replicate dispersion or covariance for Table S3. Those missing values are left unavailable.

The M12 fixed-resistance comparison and the M9 Danalou arithmetic audit use different decomposition definitions from the authors' fitted multimechanism model. The author's 32% attribution, the M9 recalculation of support shares from Table S3, and the M12 one-point constant-PA baseline are not interchangeable statistics. The T1 score below is explicitly for its own simple series-resistance equation; it neither reproduces the authors' full model nor changes the retained M9 audit.

## Competing models

All permeances A are positive with units LMH/bar. Resistances R=1/A have units bar/(LMH). Each model is calibrated once using the 0-bar composite datum. Pressure-specific composite observations at 55, 80 and 100 bar are held out.

| Model | Governing equation | Free parameter and bound | Evidence status |
|---|---|---|---|
| **T0: constant composite null** | `A_TFC(p)=A_TFC(0)` | One positive fitted baseline permeance. | Minimal empirical reference. Ignores support resistance changes. |
| **T1: constant PA + measured support** | `1/A_TFC(p)=1/A_PA+1/A_support(p)` | One positive constant `A_PA`, solved from the 0-bar TFC and support values; no held-out fit. Requires `A_support(0)>A_TFC(0)`. | Evidence-based baseline using the reported support branch. Selective-layer constancy is an assumption, not a measurement. |
| **T2: morphology-informed interface** | `1/A_TFC=1/A_PA+1/A_support+R_int(m_interface)` | Would require a calibrated function of independently measured interface connectivity/accessibility and positive `R_int`. | **Not fit.** No pressure-matched, independent connectivity measurement or calibration relation is available. Using Q would leak the held-out TFC target into the predictor. |
| **T3: additional physics** | Would add a state, rate law, anisotropy or other resistance. | More parameters and evidence gates. | Not warranted by the present evidence. |

These are transport resistance models, not alternatives to M2 constitutive mechanics. They do not change `core/` or claim model-to-model comparison against synthetic M11 trajectories.

## Predictive comparison

| Pressure (bar) | Measured TFC | T0 prediction | T1 prediction | T1 error / measured |
|---:|---:|---:|---:|---:|
| 0 (calibration) | 2.440 | 2.440 | 2.440 | 0% |
| 55 | 1.710 | 2.440 | 2.358 | +37.9% |
| 80 | 1.440 | 2.440 | 2.161 | +50.1% |
| 100 | 1.240 | 2.440 | 1.965 | +58.4% |

Units: LMH/bar. On the three shared held-out pressures, T0 RMSE is 0.9955 LMH/bar and MAPE is 69.6%; T1 RMSE is 0.6987 LMH/bar and MAPE is 48.8%. T1 improves the point score relative to T0 but still systematically overpredicts transport. With only three held-out points and no source uncertainty or sample counts, this is a deterministic benchmark, not a statistically significant model selection. There is no confidence interval, parameter covariance or bootstrap distribution to report. These calculations are for Veolia AD only and cannot be transferred to Davenport A1/SW30-XLE.

T0 has one observable parameter, its 0-bar composite permeance. T1 has one observable parameter, the positive selective-layer resistance determined at 0 bar conditional on the measured support value. Its three held-out residuals test that constancy assumption. T2 has no independent morphology regressor: a free pressure-specific interface resistance is algebraically recoverable from total permeance but has no predictive value; a shared morphology coefficient cannot be estimated without an independently measured connectivity metric and its state-matched transport pairs. Fisher information and covariance for T2 are therefore undefined from this dataset, rather than numerically small or finite.

The reproducible calculation is [`m13_competing_transport_models.py`](../benchmarks/m13_competing_transport_models.py). Machine-readable observations, predictions, scores, evidence boundaries and missing uncertainty fields are in [`results/m13/`](../results/m13/).

## Reproduction and quality gates

Run `python benchmarks/m13_reproducibility.py` with the declared Python 3.14 / NumPy 2 environment. It executes the current CI checks for the data contract, constitutive/layered engine, M9 equation audit, M10 optimization and Fisher handling, M11 forward observation model, and M12/M13 transport calculations. It saves one log per command and a machine-readable summary under `results/reproduction/m13/`. The runner preserves the historical M9 audit JSON/CSV by restoring their pre-run contents after those audit scripts execute.

The M13 verification script contains eight calibration/holdout/physical-bound/evidence-gate assertions. A local Windows Python 3.14.5 / NumPy 2.4.4 run passed all fifteen commands in the M13 reproduction set. The M13 commit is on the remote branch and the GitHub “Verify NF membrane” push workflow completed successfully ([run 4](https://github.com/Flacko-07/nf-membrane/actions/runs/50446795063)). The separate scheduled M11 design workflow was not run in M13 because that milestone did not change M11; M14 performs a release-level long-benchmark run with generated outputs isolated from historical records.

## What each imaging method measures

| Method | Useful observable | Cannot establish by itself |
|---|---|---|
| OCT in a pressure-rated flow cell | Loaded membrane surface displacement, ridge/valley pattern and intrusion into permeate spacer; serial scans during holds and recovery. This is suitable for a surface-position forward operator with matched module geometry. | Through-thickness support strain, nanometre support pores, PA/support connectivity or isolated support permeability. OCT values from Ranieri et al. are membrane-plus-spacer deformation. |
| Cross-sectional SEM | Layer thickness and local 2D morphology after a defined loading/unloading or pressure-preservation protocol. | 3D connectivity from one section; loaded state unless preservation is independently validated; same-state hydraulic resistance after destructive sectioning. |
| FIB-SEM serial sectioning / electron tomography | 3D pore/contact connectivity over a small, high-resolution sampled volume; candidate route to map PA nodule footprints and accessible support openings. | Representative coupon-wide connectivity without volume sampling; pressure-loaded morphology unless imaged in a suitable pressure cell or preserved without relaxation. |
| Conventional micro-XCT | Larger 3D support architecture and micrometre-scale compaction. | Nanometre-scale PA/support necks. Wu et al.'s reported 0.7 µm voxel does not resolve the interfacial pathways proposed by a nanometre-scale mechanism. |

No available publication combines measured interface connectivity, measured isolated-support resistance and composite permeance in the same coupon at the same loaded and recovered pressure/time states. Danalou provides pressure-series transport and surface morphology but the nodule disconnection state is inferred by a fitted Q. Ding's EIS/DMA are dry mechanics. Ranieri's OCT measures module-side displacement. Wu's wet transport and dry imaging use separate procedures. These studies cannot be merged as paired rows.

## Proposed paired experiment

This is a protocol design, not a validated test. First run a pilot of **six independent coupon blocks** cut from at least three locations across one membrane sheet/roll. Within each block, allocate adjacent coupons to intact-TFC flow and selective-layer-removed support flow, and retain a matched coupon for destructive interface imaging. Coupon is the independent replicate; multiple image fields are technical subsamples and must not inflate `n`. Randomize coupon allocation and pressure-test order. Record membrane lot, orientation, feed chemistry, temperature, crossflow, TMP, ramp rate and preconditioning.

For the intact TFC coupon, use matched feed chemistry and an isothermal pressure-controlled cell with 0, 30, 55, 80, 100 and 120 bar steps, and a 150-bar step only if the membrane/cell safety envelope and sample integrity have been independently established. Use a 300 s ramp and collect composite permeance plus OCT surface geometry at 1, 10 and 60 min of each hold. Acquire 10 min and 8 h holds on separately allocated coupon blocks at 55 and 100 bar to separate instantaneous and dwell-time effects without carrying one pressure history across both dwell conditions. Unload over 300 s; record OCT immediately and at 1 h and 24 h. Record loaded values before unloading, not only residual values.

For each pressure/time state, support-only permeability requires a matched adjacent coupon with the PA removed and a documented sham/handling control; removal changes the interface and is not a same-coupon observation. To preserve state for imaging, pair a pressure-held and a recovered matched coupon, rapidly immobilize using a pilot-validated cryogenic or resin protocol, then acquire at least three spatially separated FIB-SEM/electron-tomography volumes per coupon. Include unpressurized, pressure-loaded, pressure-unloaded, imaging-preparation and uncoated segmentation controls. The 150-bar sample set should remain separate if pressure history or chemistry differs from the lower-pressure series.

### Replicates and measurement targets

- Six paired coupon blocks are a variance-estimation pilot, not a claim of statistical power. After estimating within-block SD `s_d`, set the final paired replicate count from a preregistered minimum relevant effect `delta`; for two-sided 5% type-I error and 80% power, the normal approximation is `n ≈ 7.85 (s_d/delta)^2`, then inflate for attrition and use the exact paired-t or mixed-model calculation. For illustration only, if `s_d=delta=10%` of the response, this gives about 8 paired blocks; those variances are not available in current papers.
- Prospective instrument targets: replicate permeance CV ≤3%; repeatability of isolated support permeance ≤5%; OCT displacement repeatability ≤5 µm or 5% of the measured displacement, whichever is smaller; loaded support-thickness uncertainty ≤1 µm; interface contact/accessible-pore area fraction uncertainty ≤0.05 absolute. These are acceptance targets for a new protocol, not measured properties of the cited instruments.
- For interface reconstruction, first estimate the smallest neck/contact feature in a blinded pilot, then choose voxel size no larger than one-third of that feature. Report segmentation-threshold sensitivity, registration error ≤one voxel, and blinded inter-operator agreement. If the relevant neck is about 10 nm, this implies a voxel target near 3 nm; confirm the feature scale before acquiring the full study.
- Sample at least three independent interface volumes per coupon and report between-volume variation separately from between-coupon variation. Register morphology maps to coupon face/orientation and pressure history; do not substitute 2D area porosity for 3D connected pathways.

Fit only T0/T1 first. T2 may be preregistered only after an independently measured morphology descriptor (e.g., connected PA-contact fraction or accessible-pore contact area) is available in the same pressure/time state. Reserve at least one pressure and one coupon block as a true external holdout. Propagate measured errors and covariance from pressure, permeance, segmentation and support removal through the fitted model; report profile likelihood or bootstrap intervals at the coupon-block level. If the morphology descriptor does not improve held-out prediction beyond T1, retain T1 and report the failure.

## Conclusions and blockers

1. The M12 Danalou T1 baseline is reproducible and predicts better than a constant composite-permeance T0, but T1 retains large, pressure-increasing positive errors.
2. Existing data reject treating fitted Q as measured interfacial structure. They do not establish that interface disconnection uniquely accounts for the residual transport loss.
3. T2 is not independently calibratable or identifiable from existing evidence. No T2 coefficient or new internal variable is added.
4. The project still lacks A1-specific loaded support thickness, isolated support transport, interface accessibility and paired uncertainty. M11's synthetic model separation is experimental-design evidence only.
5. Research completion requires the paired experiment above, or an equivalent open dataset with the same pressure/time state pairing, plus a blinded held-out pressure prediction. Until then the project is computationally verified but not independently validated for its coupled A1 constitutive/transport predictions.
