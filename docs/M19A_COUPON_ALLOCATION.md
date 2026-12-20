# M19-A five-coupon allocation

**Planned IDs only.** No physical coupons have been received or assigned. Replace the placeholder roll and position fields from package/roll evidence at receipt; never treat these identifiers as existing specimens.

## Parent-coupon plan

Every parent coupon is planned for the same non-destructive transport/history sequence. Parent coupon is the experimental unit. Offcuts/strips, repeated measurements, pressure states and image fields remain nested under that parent.

| Planned parent ID | Roll position / orientation | Active transport area | Baseline | Pressure history | Recovery | Destructive characterisation | Adjacent support-only piece | Independence |
|---|---|---|---|---|---|---|---|---|
| NF270-[LOT]-C01 | To map after receipt; machine/cross direction to mark | Unknown until selected cell and gasket are identified | Identity, dimensions, mapped total thickness, conditioning, feed baseline | Same locked load/hold/unload history as C02–C05; synchronize pressure, transport and in-situ mechanics | Same locked post-unload schedule | Reserve mapped offcut after transport for post-history cross-section; baseline offcut only if area allows | Nested, matched strip only if sufficient sheet and removal method validated | One independent parent coupon |
| NF270-[LOT]-C02 | To map after receipt; mark orientation | Unknown | Same baseline set | Same sequence | Same schedule | Same allocation as C01 | Same condition | One independent parent coupon |
| NF270-[LOT]-C03 | To map after receipt; mark orientation | Unknown | Same baseline set | Same sequence | Same schedule | Same allocation as C01 | Same condition | One independent parent coupon |
| NF270-[LOT]-C04 | To map after receipt; mark orientation | Unknown | Same baseline set | Same sequence | Same schedule | Same allocation as C01 | Same condition | One independent parent coupon |
| NF270-[LOT]-C05 | To map after receipt; mark orientation | Unknown | Same baseline set | Same sequence | Same schedule | Same allocation as C01 | Same condition | One independent parent coupon |

The table is a balanced allocation, not a statement of available material or validated measurement capacity. No coupon is presently designated as a pressure-free control because removing one of five from the transport experiment would reduce primary `n` to four. If a no-cycle control is scientifically necessary, procure/identify additional material or explicitly revise the primary sample size before preregistration.

## Nested specimen map and destructive use

Within each parent, reserve a mapped edge/offcut only after actual sheet geometry, cell active-area/gasket footprint and cutting constraints are known:

- `Cxx-T`: intact primary crossflow transport piece, reused across repeated pressure states; not destructive between states.
- `Cxx-B0`: optional baseline neighboring strip, never pressure tested; baseline support/layer imaging or support-only flow. It is a nested strip, not an independent coupon, and adjacency does not guarantee identical morphology.
- `Cxx-PR`: optional strip subjected to a documented pressure history for a matched-state destructive section or support-only test. Only use a method that reproduces the parent history/state; otherwise label state mismatch.
- `Cxx-R`: optional post-recovery strip for destructive imaging. Different from loaded-state strips; does not preserve the state during primary test.

If enough material is not available to generate baseline and loaded/recovered destructive pieces while retaining five intact transport coupons, prioritize all five intact Level A trajectories and calibrated non-destructive mechanics. Defer destructive Level B/C allocation to M21 or procure additional material. Do not cut a tested coupon into multiple pieces and count them as independent `n`.

## Area/material feasibility check (must be completed at receipt)

For each parent, total required width/length must include the cell manufacturer's minimum membrane dimensions, gasket/edge seal, orientation margin, cutting loss and a mapped offcut for any approved destructive work. Active area is the exposed aperture, not the cut piece area. Record the actual area and method. The M18 listings do not establish delivered sample area, and no selected cell dimensions or specimen cutting yield are on record. Thus it is not currently possible to say that five parent coupons plus matched destructive pieces can be obtained from one pack/roll.

## Measurement/replication hierarchy and custody

1. Roll/lot is the material batch; only one lot is proposed, so there is no lot replication.
2. Five parent coupons are independent material units, subject to spatial correlation from one roll; record roll positions and randomize the run order.
3. Repeated pressure/time readings are repeated measures within parent coupon.
4. Technical replicates/assay repeats are nested by parent and state.
5. Adjacent support-only pieces, cross-sections, 3D volumes and image fields are nested subsamples, each with location/state/preparation IDs. They do not increase coupon count.

On receipt, photograph the sealed package and labels; record invoice/COA if supplied, product/part/lot, date, transport/storage state, package opening, environmental conditions, time out of package, hydration/preservation, operator and every transfer. Use clean labeled sealed storage per current manufacturer instruction. Log each cut, orientation, roll position, dimensions, mass if protocol-relevant, and assigned use. Reserve an untouched strip only if area permits; do not silently change the five-coupon sequence after observing outcomes.

## Reduced-design alternatives and scientific cost

**A. Five intact coupons + load/hold/unload/recovery transport + calibrated in-situ total displacement (preferred Level A).** Tests whether pressure history and measured composite mechanical trajectory co-vary with permeance. Does not identify support-specific compaction, support hydraulic resistance or PA/interface contribution. High scientific value per coupon; requires mechanical fixture channel.

**B. Five intact coupons + transport + initial/final low-force total thickness only.** Can test transport hysteresis and residual composite thickness change. Cannot observe loaded deformation/relaxation, so slow viscoelastic response and permanent set remain confounded; cannot claim support-only compaction.

**C. Allocate one parent to baseline/destructive reference and four to repeated history.** Provides a limited uncycled comparison but reduces transport `n` to four and confounds coupon with treatment. Do not choose unless an uncycled control is required and additional coupons are unavailable; report the loss and lack of balanced independent replication.

**D. Add nested adjacent support-only strips to all five.** May compare baseline and post-history support flow if removal and edge sealing are validated. Does not automatically represent intact same-state support because PA removal changes boundary/interface conditions. Area consumption and processing validity are unknown.

**E. Add loaded-state microscopy strips.** Defer unless pressure-state preservation is validated end-to-end and the facility accepts the polymer/state. Conventional vacuum FIB-SEM requires dry samples at the cited IIT Bombay facility; it cannot represent a hydrated pressure-loaded state. Without preservation, use explicitly labeled unloaded/prepared sections only.

The recommended initial allocation is A, plus baseline and recovered low-force thickness for all five. Add D only if area and removal validation are adequate. Defer E to M21 unless a valid pressure-preservation workflow is demonstrated before preregistration.
