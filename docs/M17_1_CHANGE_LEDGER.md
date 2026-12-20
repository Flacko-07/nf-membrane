# M17.1 Change Ledger

## Initial state

- Branch: `codex/rebuild-nf-membrane`
- Initial HEAD: `88003a9b57176d32d56a92d418c7e4288d600420` (`Add M17 experimental membrane evidence database`)
- Initial worktree: clean, branch tracking origin.
- Protected M2/M15/M16 implementations and historical result artifacts were not modified.

## Added deliverables

- NF270 workbook/source reconciliation with status `PARTIALLY_RESOLVED` and no disputed rows promoted.
- Raw file/image inventory with dimensions, visible annotations, hashes and no-overwrite confirmation.
- M17 builder integrity changes and offline unit tests for checksum validation, safe caching and refusal to replace corrupt originals.
- NF270 procurement assessment, supplier enquiry template and India-specific status.
- Practical five-coupon transport/mechanics/morphology protocol.
- Versioned JSON schema and header-only coupon template.
- Isolated image-to-graph software prototype with synthetic-only tests; real images rejected from quantitative graph use.
- Machine-readable image quality gate results for the two actual NF270 raster files.
- Facility/method plan and explicit M2/M15/M16 integration boundary.

## Evidence conclusions

The S05 Fig. 5 text states 10 LMH for its salt-rejection panels. The S06 workbook's `NF270` sheet has a separate 110–170.3 LMH block but no run/figure/coupon link. Its `Sheet2` has no Jw column. Status is partial: the panels and workbook block are separated, while the workbook block's exact experimental identity is unresolved. Exact NF270 flat-sheet SKU YMNF2704060 is listed by Sterlitech; shipping to India and batch-level supply remain unverified. Two raw images are AFM-style outputs but unsuitable for a 3D support graph.

## Verification record

Exact commands, Python/package versions and exit codes are in `research_data/m17_1/metadata/verification_record.json`. All nine existing `tests/verify_*.py` scripts, M15's 27-check verifier, M16's fast verifier, the 11 new M17.1 software tests and schema validation passed. The historical M15 verification output was restored after the verifier wrote it. M15/M16 full scientific regeneration commands were not run because they rewrite historical result bundles. The raw Zenodo originals match their prior M17 MD5/SHA-256 values. M17 CSV harmonization was not altered by the reconciliation. No authors or suppliers were contacted. No commit or push was made by this milestone.
