# M19-A feasibility assessment

**Assessment state:** feasibility review only; M19 has not started.
**Starting HEAD:** `01e02329907484ab7826b436b83f95737967a0bf` on `codex/rebuild-nf-membrane`; starting worktree clean.
**Decision:** **BLOCKED — EXPERIMENTAL PREREQUISITES UNRESOLVED**.

## Actual starting state

M18 is committed and its verification report records 13 offline synthetic-fixture tests passing under WSL Python 3.12.3, plus JSON schema parsing and CSV parsing. It implements standard-library validation, explicit unit conversions, append-only JSONL ingestion and first-principles baseline functions. These tests verify software behavior only. No NF270 observation, purchase, lab booking, calibration record or model fit exists. M2/M15/M16 and historical results are outside the M18 changes and remain unchanged.

M18's public evidence identifies the official NF270 flatsheet as DuPont part 366479 and a Sterlitech listing as SKU YMNF2704060. The official PDS describes a 557 m² roll; the vendor listing is a one-pack sheet listing. Neither proves current stock, fulfillment to India, actual supplied sample area, lot paperwork or delivery. Manufacturer/channel confirmation is still required. A public FIB-SEM/crossflow capability listing is not project access. No current lab inventory, cell, instruments, calibration certificates or safety approval are recorded in the repository.

## Minimum viable experiment and feasibility

The minimum M19-A scientific test is a within-coupon pressure-history series that synchronizes three measured pressure channels, feed/temperature/crossflow/area, permeate amount/time, and a calibrated mechanical signal during loading, holds, unloading and recovery. Repeated permeance must be compared at matched net driving pressure and feed conditions. Initial and recovered thickness can add a residual composite measure. With only Level A data, the project may test whether the measured history/mechanical trajectory predicts permeance trajectory. It cannot uniquely identify support compaction, support-only resistance, PA strain or interface contributions. A mechanical signal from total stack thickness is composite deformation, not PA-specific strain.

The indispensable mechanical channel should be in-situ displacement/thickness (or registered optical geometry) with a blank/fixture-compliance calibration, synchronized with pressure and permeance. An unloaded low-force gauge can supply baseline and residual total thickness, but cannot by itself distinguish elastic/viscoelastic deformation while loaded. If no suitable in-cell channel exists, a reduced transport-only experiment can characterize permeance hysteresis/recovery but cannot test the proposed mechanics-to-transport state mapping. That is a different, narrower objective and should be approved before relabeling M19.

## Dependency assessment

| Dependency | Current evidence | Assessment |
|---|---|---|
| NF270 supply | Two public product leads in M18; no confirmation of stock or delivery to India | Blocked pending actual receipt |
| Lot traceability | No physical roll, package label, invoice or COA recorded | Blocked pending supplier/receipt documents |
| Coupon quantity/area | Actual pack contents, active cell area and offcut requirements not known | Unknown; must calculate area budget before cutting |
| Laboratory access | Candidate public facilities only; no project acceptance/booking | Blocked pending access confirmation |
| Pressure system | No system or component inventory in project records | Unknown; no pressure sequence authorized |
| Pressure rating | No ratings for cell/holder, pump, tubing/fittings, valves, regulator, sensors, relief or seals | Unknown; weakest component cannot be determined |
| Instrument metrology | No instrument models/ranges/resolutions/calibrations identified | Unknown; calibration cannot be claimed |
| In-situ mechanics | No displacement/thickness instrument or rated windowed fixture identified | Unknown; essential mechanics observation not yet feasible |
| Advanced microscopy | IIT Bombay FIB-SEM public external route documented, but sample/access details require confirmation; wet samples not accepted | Not required for first Level A pilot; loaded-state morphology remains blocked |
| Safety | No site-specific risk assessment or approval in repository | Unknown; required before operation |

The minimum procurement/access actions are: confirm exact NF270 flatsheet format and shipment/lot documentation; inventory or obtain a complete rated crossflow system; obtain an operator/facility and written safe operating envelope; establish calibrations and a mechanically meaningful in-situ signal; conduct blank/standard commissioning; then freeze protocol values. Do not contact or purchase as part of this documentation task.

## Measurement feasibility and scientific risks

Pressure, area, collection time/amount, temperature and feed/permeate concentration are conventional quantities, but they are not automatically available or calibrated. TMP must be reconstructed from inlet, outlet and permeate pressures under a declared convention; one feed pressure reading is not TMP. Flux is volume/(area × time). Permeance needs net driving pressure including a defensible osmotic-pressure estimate. Pressure and permeance share calibration and often state/temperature inputs, creating covariance.

Loading-hold-unloading-recovery can reveal time dependence only over the measured time window. Slow reversible relaxation can appear irreversible if observation ends too soon. The recovery horizon must be extended until a predeclared plateau/decision rule or explicitly reported as right-censored; period/rule are `TO BE JUSTIFIED` after apparatus repeatability and expected time scales are reviewed. Preserve unstable states and raw histories.

Five coupons from one lot are an exploratory repeated-measures pilot. Pressure levels are correlated within coupon; technical repeats improve measurement precision but do not increase independent `n`. Five coupons will not support reliable full M2 parameter estimation plus a strong independent coupon test by assumption. Multiple coupon-level state measurements do not replace multiple lots. Use pilot variance/covariance and a preregistered meaningful effect for M20 sample size.

## Go/no-go recommendation

**Do not start NF270 pressure testing yet.** Go only when exact material and lot are received; coupon area is sufficient; the complete pressure system and safety envelope are documented; calibrations and blank/leak/bypass/fixture-compliance checks pass; a usable mechanical signal is available if the primary mechanics–transport question is retained; feed/TMP/history/recovery rules and analysis are locked; and the researcher approves the draft preregistration. If in-situ mechanics cannot be measured, choose either to defer M19 or explicitly approve a transport-only sub-study that cannot establish the central mechanical-state claim.

The five-coupon allocation in [M19A_COUPON_ALLOCATION.md](M19A_COUPON_ALLOCATION.md) is a conditional plan, not evidence that enough sheet or active area is available. The [metrology matrix](M19A_MEASUREMENT_AND_METROLOGY_MATRIX.md) keeps missing specifications unknown. The [preregistration draft](M19A_PREREGISTRATION_DRAFT.md) has not been locked or registered.

## Decision gates

| Gate | Status | Evidence |
|---|---|---|
| Material available | BLOCKED | M18 has public DuPont/Sterlitech product leads only; no receipt, stock, or India delivery confirmation |
| Lot traceability established | BLOCKED | No physical roll/lot label, invoice or COA is recorded |
| Laboratory access established | BLOCKED | Public facility listings exist; no project acceptance or booking |
| Pressure system identified | UNKNOWN | No project system/component inventory |
| Pressure rating verified | UNKNOWN | Component ratings and assembled system limit are absent |
| Calibration established | UNKNOWN | No instrument calibration records or certificates are recorded |
| Measurement instruments identified | UNKNOWN | Models, ranges and resolutions are unknown in M19-A matrix |
| Safety approval available | UNKNOWN | No site-specific risk review/approval is recorded |
| Five-coupon allocation feasible | UNKNOWN | Delivered sheet area, cell aperture and destructive offcut budget are unknown |
| Essential measurement matrix achievable | BLOCKED | In-situ mechanical channel and qualified pressure system are not established |
| Preregistration ready | BLOCKED | Draft contains unresolved protocol fields and lacks researcher/operator approval and lock |

No gate is marked PASS because no project-specific physical evidence supports one. These are documentary statuses at this Git baseline, not claims that a researcher has no equipment outside the repository.
