# M18 five-coupon experimental design

## Unit and allocation

Use five independent coupons cut from one manufacturer-traceable NF270 roll/lot. Coupon is the experimental unit; pressure states and repeated samples are within-coupon measures. Fields/sections are nested imaging subsamples. Record manufacturer part, lot/roll, invoice/COA, package state, receipt/storage history, coupon orientation and cut position. Assign immutable IDs before conditioning. Randomize coupon run order. Reserve matched material for destructive imaging if supply permits.

## Baseline and preparation

Record as-received dry/wet state, package opening time, storage temperature, exposure, prewet/rinse chemistry, conditioning history, machine/cross direction, dimensions, active area and mapped low-force total thickness (instrument, contact force/footprint, calibration and uncertainty). Record mass only with a defined hydration state and repeatable blotting protocol. Do not convert composite thickness to selective-layer thickness.

## Transport campaign

Use a written feed recipe and maintain pH, ionic strength, temperature and crossflow. A suggested screening feed is 1.0 mmol/L NaCl near pH 7 and 25 °C, but final chemistry is a protocol decision to freeze before runs; document reagent, measured chemistry and osmotic-pressure calculation. Measure inlet/outlet/permeate pressure, calculate TMP from a declared pressure convention, and retain the raw time series. Record crossflow, temperature, conductivity, concentration assay, volume/mass, area and duration.

Conditional sequence: stabilize at 5 bar, then load 5/10/20/30/40 bar, descend through the same levels, unload and observe recovery. The 40 bar point is omitted if system limits or risk review do not permit it. Predeclare hold duration and stabilization: candidate rule is three consecutive five-minute windows with flux and conductivity each changing by at most 2% from the preceding window, with a maximum hold and explicit “not stabilized” flag. Treat this as a proposed operational criterion to pilot, not a universal physical threshold. Log continuously where sensors allow; otherwise record time-stamped readings at a fixed interval plus raw balance/conductivity exports.

`Jw = Vp/(Am t)`; mass may be converted using measured water density and stated temperature. `A = Jw/(TMP - Δπ)` only if feed/permeate osmotic pressure is measured or calculated by a documented composition/model; reject nonpositive net driving pressure. Flux is m/s; permeance is m Pa⁻¹ s⁻¹. Salt rejection `R = 1 - Cp/Cf` uses measured concentrations and assay method/calibration. Do not calculate salt permeability from rejection alone. Record loading, unloading, recovery and cycle IDs; preserve any failed or unstable runs and reason-coded exclusions.

## Mechanics and imaging

Without an instrumented cell, report only unloaded initial and post-recovery total thickness change on mapped sites, not in-situ strain. Layer-specific PA/PSf thickness requires validated cross-section contrast and resolution; total composite change cannot partition layers. In-situ displacement requires a calibrated pressure-compatible sensor/optical cell and blank/fixture compliance correction. Pressure alone never yields strain.

Stage morphology: baseline cross-section; matched coupon/region after defined loading; after recovery. Conventional SEM/FIB preparation is dry/vacuum and cannot be labeled hydrated loaded-state imaging. Do not call ordinary unloaded images pressure-state morphology. For any descriptor report pixel/voxel scale, field/volume dimensions, section orientation, preparation, segmentation version/threshold, repeat fields and uncertainty. Resolve features at least 3–5 pixels across for shape-based quantification and demonstrate field/volume spans before estimating a descriptor. Report sub-resolution features as unresolved. Demonstrate that the FIB volume spans the target support depth and contains representative lateral area before graph metrics; a 2D section is not 3D connectivity. Existing M17 AFM surface image is not a support pore-network reference.

## Analysis and limits

Plot each coupon's pressure/load/unload histories separately, then summarize coupon-level endpoints and between-coupon variation. Repeated readings estimate within-coupon/instrument variation; they do not increase `n`. Separate instrument uncertainty, coupon variability, image-field variability and lot variability. A single lot cannot establish lot-to-lot generality. Predeclare exclusions and retain raw files. Optional repeat cycle is within-coupon only. No campaign is represented as run in M18.
