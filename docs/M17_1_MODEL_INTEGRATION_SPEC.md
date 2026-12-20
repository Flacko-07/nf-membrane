# M17.1 M2/M15/M16 Integration Specification

## Evidence-aware data flow

```text
Traceable NF270 coupon
    -> measured pressure/time/chemistry and deformation state
    -> measured morphology or explicitly image-inferred graph
    -> independently measured directional aqueous hydraulic permeability
    -> M16 tensorial GNN prediction comparison
    -> M2 continuum mechanical state and scalar closure comparison
    -> held-out coupon/lot validation against experiments
```

This is a proposed interface, not a claim that the existing models are trained or calibrated on NF270. No M2, M15 or M16 files were changed.

## Separate quantities and labels

- **M2 mechanics:** continuum constitutive deformation/stress and its scalar transport closure. Existing M2 parameters have not been identified from NF270 coupons.
- **M15/M16 graph models:** graph-based tensor prediction trained/tested on synthetic pore networks and solver labels. M16's Kirchhoff/Poiseuille labels, deformed graphs and coupling probe remain synthetic/math verification, not NF270 graph data.
- **Experiment:** flux and rejection are measured transport observables. A permeability tensor requires a directional hydraulic experiment and defined tensor coordinate basis; scalar crossflow flux is not a tensor.
- **Image-inferred graph:** segmented nodes/edges and morphology are inferred from image pixels. An inferred edge is a candidate connection, not a measured 3D throat. The currently audited images are not eligible support graphs.
- **Synthetic network label:** solver output generated from assumed topology, radii, viscosity and Poiseuille conductance. It is not experimental truth.
- **Coupled prediction:** M2 scalar and GNN directional shape may be compared only after both are linked to the same measured coupon/state, with independent calibration and held-out validation. The existing trace-normalization adapter is not experimentally calibrated.

## Interface contract

Each input row must carry coupon, lot, product, measurement, state, source and instrument IDs plus time, pressure history, temperature, feed/pH and uncertainty. Graph inputs additionally carry pixel/voxel scale, coordinate frame, segmentation algorithm/version/parameters, segmentation uncertainty, physical coordinates and provenance to source images. Transport labels carry measurement direction, fixture geometry, viscosity/temperature and independent uncertainty. Deformation must be an experimentally measured `F` or explicitly estimated from a documented measurement method; pressure alone is not a deformation field.

Before model comparison, enforce product identity, coupon/lot and state matching. Train/validation/test splits must group by independent coupon or fabrication lot so repeated pressure states and image crops from one coupon cannot leak across partitions. Store predictions separately from measured records and preserve model commit/configuration, input-record hashes, seed and environment.

## M2/M16 comparison order

1. Validate image/morphology representations and their uncertainty without a transport prediction.
2. Validate M2 mechanical response against measured deformation/stress on held-out coupons.
3. Validate graph tensor outputs against measured directional aqueous permeability on held-out coupons/lots. Synthetic graph solver tests stay separate.
4. Compare M2 scalar closure and GNN tensor magnitude/direction only after each model has independent same-state calibration. Report scalar, tensor and coupled errors against measurement uncertainty.

Until those conditions are met, all NF270-to-model mappings are proposed data interfaces only; no experimental validation claim is allowed.
