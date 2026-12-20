# M17 Data Collection Protocol

## Search and source handling

Search primary literature and supplementary repositories for commercial PA TFC membranes with PSf support. Track exact product variants and separate flat-sheet, element, and generic product-family evidence. Inspect data-availability statements, SI and repository metadata. Log search channel, query target, date, result and access restrictions in `research_data/m17/metadata/search_log.csv`.

Use sources in this order for measurements: primary paper tables/text; licensed supplementary files; public repository datasets with file-level metadata; manufacturer sheets for clearly labelled specifications only. Do not treat an abstract as full text. Do not infer a material property from a product family description without labelling the uncertainty.

## Extraction rules

For each value record source ID, product identity, location, original value/unit, standardized value/unit, method, pressure, time, temperature, feed/pH, sample count, reported uncertainty and evidence class. Keep flux, permeance and thickness-normalized permeability distinct. Preserve source terminology and add a note where the terminology conflicts with units. Do not pool observations across product variants or unmatched conditions.

Use `DIRECT_MEASUREMENT`, `MANUFACTURER_REPORTED`, `DIGITIZED_FROM_FIGURE`, `DERIVED_FROM_MEASUREMENTS`, `SIMULATION`, `THEORETICAL`, `SECONDARY_CITATION`, or `UNKNOWN`. No M17 value is digitized from a plot. Label calculated conversions and differences as derived, not direct. Missing sample counts remain missing.

## Files and provenance

The reproducible builder `research/m17/build_m17_database.py` creates the candidate, transport, morphology, mechanical and condition CSVs, plus source, measurement-provenance, missing-data, quality, raw-dataset-audit and search-log metadata. Public files are downloaded only when repository/publisher metadata exposes a reuse license; record URL, license, bytes, API metadata, MD5 and SHA-256. Keep a raw file unchanged and record any derived output separately.

Before adding a workbook value to a canonical table, verify sheet name, specimen identity, units, methods, conditions and consistency with the paper. Record unresolved contradictions and keep conflicting raw files out of the harmonized measurement table until reconciled. For images, preserve original bytes and metadata; do not infer pressure state, modality or 3D structure from a filename.

## Candidate selection and model mapping

Score evidence coverage on a 0–3 scale and explain each score in prose. A datasheet can document a manufacturer test but cannot establish independent validation or same-product research-coupon procurement. Assess compatibility across specimen, lot, pressure, hydration, chemistry and measurement state rather than adding unrelated evidence into one composite claim.

Map evidence separately to M2 mechanics, viscoelasticity, irreversible compaction, 3D graph reconstruction, tensorial GNN transport labels, pressure-matched aqueous transport and continuum coupling. A model is experimentally validated only when independent experimental labels correspond to the model's product and state. Synthetic or image-inferred graphs remain synthetic/inferred.

## Reproduction and change control

From the repository root run:

```bash
python3 research/m17/build_m17_database.py
```

Then check downloaded file hashes against `research_data/m17/manifests/checksums.sha256`, inspect CSV row/source IDs, and review `git status --short --branch`. The builder refreshes public downloads and emits a timestamp in JSON, so file-manifest JSON is not byte-reproducible across runs. It does not alter M2, M15 or M16 implementation files.
