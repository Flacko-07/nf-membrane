# M18 model validation and integration plan

No M2/M15/M16 code or output is modified. No model is fitted in M18.

## M2 continuum model

Potential mappings: measured pressure/TMP and in-situ displacement/strain to continuum deformation; layer-resolved stress/deformation histories to constitutive and reversible viscoelastic response; irreversible residual thickness/deformation after unload to compaction; flux/permeance plus feed chemistry and temperature to transport closure. A scalar total-composite thickness change cannot identify layer-specific constitutive properties. Required identification data include independently calibrated pressure and deformation histories, loading/unloading/recovery time series, initial geometry, matched transport, layer properties/constraints, and sufficient independent pressure/time trajectories to distinguish elastic, viscoelastic and irreversible terms. M2 needs identifiability/sensitivity checks and held-out coupons before claims.

## M15/M16 tensorial graph model

Image provenance and preparation define any graph input. A valid 3D support graph requires a representative resolved volume, voxel spacing, segmentation/version, pore/throat definitions, uncertainty and orientation registered to coupon coordinates. Image-inferred edges and descriptors remain image-derived. Synthetic graph labels stay synthetic. Direct crossflow flux/permeance is an integral system response and does not measure a 3D directional permeability tensor. A defensible tensor target needs directional transport measurements in a fixture with independently controlled/measured gradients along registered axes, edge sealing and bypass validation, or a justified homogenization target with independent ground truth. Record coordinate basis and tensor transformation convention. M16 deformation-dependent graph features require measured deformation state associated with the imaged volume; pressure alone is not a deformation gradient.

## Validation boundary

Keep four namespaces: synthetic labels, image-inferred graph quantities, direct measured transport and model predictions. Do not train on a scalar flux relabeled as tensor permeability or on graph-inferred permeability as an independent measured target. First validation gate is a preregistered coupon-level transport comparison; tensorial GNN validation remains blocked until compatible morphology and directional hydraulic targets exist. Existing M15/M16 verification remains mathematical/interface verification only.
