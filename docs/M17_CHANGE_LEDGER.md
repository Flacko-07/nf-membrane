# M17 Change Ledger

## Scope

Added a traceable online experimental-evidence collection for commercial NF/RO membranes, with NF270 recommended as the primary research candidate. No M2 engine or M15/M16 implementation files were changed. No commit or push was made.

## Deliverables

- `docs/M17_ONLINE_EVIDENCE_REPORT.md` — evidence synthesis, access limits, data conflict and M2/M16 suitability.
- `docs/M17_MEMBRANE_CANDIDATE_COMPARISON.md` — six-candidate comparison and evidence-based recommendation.
- `docs/M17_EXPERIMENTAL_DATA_GAPS.md` — model evidence gaps and a minimum NF270 pilot.
- `docs/M17_DATA_COLLECTION_PROTOCOL.md` — extraction, provenance, licensing and reproduction rules.
- `research/m17/build_m17_database.py` — reproducible CSV builder, licensed-file downloader and checksum verification.
- `research_data/m17/processed/` — five structured evidence CSVs.
- `research_data/m17/metadata/` — source register, measurement provenance, missing-data register, quality assessment, raw dataset audit, search log and repository API metadata.
- `research_data/m17/raw/` — six licensed public files, preserved in original formats.
- `research_data/m17/manifests/` — file download metadata and SHA-256 manifest.

## Evidence and limitations

Ten source records cover six candidates. Four source families contribute product-specific experimental evidence: aqueous pressure-dependent transport, comparative transport, dry compaction, and PA-layer FIB-SEM. Public supplementary/raw files were downloaded from one Zenodo and two ACS Figshare records. The restricted S09 main article is not represented as fully inspected; S01 raw data remain available on request and were not requested. The unresolved NF270 workbook/paper flux mismatch is explicitly retained and excluded from canonical transport values.

The selected candidate has no complete same-state package of wet mechanics, loaded 3D support morphology, directional aqueous permeability and independent graph labels. NF270 is a research starting point, not a fully validated digital-twin dataset.

## Verification record

Run the builder from the repository root with `python3 research/m17/build_m17_database.py`. It fetches six files, checks expected size and MD5 from public API metadata, and writes SHA-256 values. A verification run and exact Git status are recorded in the completion response. Manifest timestamps vary between builder runs.
