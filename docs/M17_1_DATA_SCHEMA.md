# M17.1 Coupon-Level Data Schema

## Record model

Schema version `1.0.0` defines one observation at one physical coupon state. The schema file is `research_data/m17_1/schema/nf270_experimental_schema.json`; `research_data/m17_1/templates/nf270_coupon_template.csv` is a header-only long-form template. No experimental row is populated. Missing values are JSON `null` or blank CSV cells, never zero.

Each measurement links `specimen_id`, `lot_id`, `membrane_product_id`, `coupon_id`, `measurement_id`, `state_id`, `source_id` and `instrument_id`. `pressure_history` can hold timestamped pressure/phase events. Feed chemistry is a JSON object of solute molarity in mol/m³; temperature is K, pressure Pa and time seconds. Validate the schema and its structural null fixture from WSL using `python3 tests/validate_m17_1_schema.py` in an environment with `jsonschema`.

Canonical quantities use SI units where meaningful: flux m/s; water permeance m·Pa⁻¹·s⁻¹; thickness-normalized water permeability m²; salt rejection fraction; salt permeability m/s; thickness/pore/throat size m; strain dimensionless; porosity fraction; tortuosity dimensionless; directional hydraulic permeability a 3×3 tensor in m². `original_value`/`original_unit` preserve the source representation. Uncertainty includes its value, coverage factor, replicate count and unit. Do not fill different quantity definitions into the same field.

## Evidence classes

The schema distinguishes direct measurements, derived results, manufacturer values, figure-digitized data, simulations, image-inferred quantities, synthetic quantities, secondary citations and unknown evidence. Image graph nodes/edges must be marked `INFERRED_FROM_IMAGE`, with separate provenance to source image and segmentation settings. M15/M16-generated graphs and labels must be `SYNTHETIC`; M16 predictions are not experimental. A model output should be stored as a separate record with model/version/input lineage, not in a measured field.

## Model linkage

`state_id` joins time, pressure, feed, measured strain and morphology. `directional_hydraulic_permeability_m2` is the experimental tensor target after the measurement method, coordinate frame and uncertainty are defined. Store reference/current coordinate convention and measured deformation gradient `F` in a future schema extension or an explicit instrument record; do not infer F from pressure. Graph export may carry coordinates, adjacency, edge direction, radius and segmentation uncertainty, but an image-inferred graph is not equivalent to the M15 synthetic graph schema or its Kirchhoff target. The data structure is intended for future adapters and does not change any model implementation.
