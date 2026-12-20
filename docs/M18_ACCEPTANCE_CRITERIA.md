# M18 acceptance criteria

## First real dataset gate

All items required before a dataset can be marked accepted:

1. Exact NF270 flat-sheet identity, manufacturer part and product format archived.
2. Manufacturer roll/lot provenance and receipt/package evidence recorded.
3. Five independently identified coupons from that one lot; orientation/cut position tracked.
4. Pressure/flow/temperature/chemistry/mass/thickness calibration identifiers and uncertainty recorded.
5. Cell rating documented for complete assembled system; leakage and bypass checks pass.
6. Feed composition, pH, temperature, crossflow, area and TMP convention controlled and recorded.
7. Raw transport time series and source instrument files preserved, checksumed and linked.
8. Coupon-level uncertainty and repeated-measurement nesting reported.
9. Pressure history, hold/stabilization rule, phase and cycle are reproducible.
10. Thickness method, contact force/footprint, mapped locations and validation reported.
11. Imaging preparation, state, resolution, field/volume, orientation and segmentation traceable; no unsupported wet/loaded-state label.
12. Every missing value remains null; exclusions/failures have traceable predeclared reasons.

Status: **BLOCKED**. No M18 real measurements or materials are recorded.

## M2 validation gate

Requires accepted first dataset plus measured deformation/transport histories adequate to identify the selected M2 parameters, validated boundary conditions, sensitivity/identifiability analysis, uncertainty propagation, preregistered fitting procedure and held-out coupon prediction. Layer-specific claims require layer-specific measurements. **BLOCKED** until data and identification analysis exist.

## M16 tensorial GNN validation gate

Requires accepted 3D morphology volumes with registration and quantified image/segmentation uncertainty plus a defensible directional hydraulic permeability target measured in a compatible directional fixture or otherwise independently validated. Scalar crossflow output or image-inferred conductance alone does not pass. Split by coupon (and later lot), hold out coupons, preserve synthetic-vs-measured labels, test tensor coordinate transformations and compare against model-independent baselines. **BLOCKED**.
