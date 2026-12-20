# M18 initial audit

**Starting HEAD:** `c9909cec098cbf60f539e133094cc024a5cc1a69`  
**Branch:** `codex/rebuild-nf-membrane`, tracking `origin/codex/rebuild-nf-membrane`  
**Initial worktree:** clean. The requested M17.1 baseline matches exactly.

## Scope and protected areas

Reviewed M17/M17.1 protocol, evidence/reconciliation, procurement/facility, model integration, schema, metadata and verification record. M18 changes are isolated to `research/m18_experimental/`, M18 docs/data metadata and one offline test module. M2 (`membrane/`, `core/`), M15, M16 and historical result files are protected and are not part of this milestone's edit scope.

## Evidence available

M17 includes public literature/source records, digitized or literature-reported transport/mechanical/morphology observations, manufacturer specifications and downloaded files with provenance/checksums. M17.1 audits the supplied NF270 workbooks and microscopy images and provides a blank coupon template. Its workbook-to-figure mapping is only partly resolved; the images do not establish 3D support connectivity. Existing M15/M16 graph/permeability evidence is synthetic, and M17.1 records no newly acquired NF270 coupon measurements. The template and prior datasets are not treated as M18 observations.

Evidence classes retained: direct measurements in cited publications (not project-generated); derived quantities; manufacturer-reported specifications; figure digitizations; synthetic simulation; and image-inferred descriptors. Provenance varies across legacy sources, so each source's quality and mapping limits must remain attached. M17.1 schema 1.0 has coupon/lot/measurement/state identifiers and broad SI fields but no operator, UTC timestamp, calibration ID, image/raw-file links or explicit original-value map; M18 adds these without altering the historical schema.

## Unresolved scientific/access questions

- A true NF270 flat-sheet listing exists, but the actual shipped pack area, current stock, India shipment, price, duties and lot paperwork are not verified.
- No project-owned pressure cell, calibration set, lab booking, operator or facility acceptance is documented.
- Public Indian membrane-lab listings do not establish access, pressure rating or compatibility with a commercial flat coupon.
- Dry/vacuum microscopy cannot establish the hydrated pressure-loaded state. A scalar crossflow flux cannot identify a directional permeability tensor.
- Total composite thickness cannot separate PA and PSf deformation. Pressure alone cannot supply a deformation gradient.
- No M2 or M16 parameter fit/experimental validation is possible from the current evidence.

## Starting verification

`git status --short --branch` reported the clean tracking branch. `git rev-parse HEAD` returned the exact M17.1 commit above. No intervening commits were found.
