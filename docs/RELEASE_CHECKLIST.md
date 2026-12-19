# M14 research release checklist

## Release candidate record

- Branch: `codex/rebuild-nf-membrane`.
- M14 commit is recorded in `docs/M14_CHANGE_LEDGER.md` after final verification.
- Scientific classification: **B — computationally complete, experimental validation still required**.
- The M2 constitutive implementation is unchanged.
- M14 reproduction logs and artifact comparisons are under `results/reproduction/m14/`.

## Content and reproducibility

- [x] Primary source DOIs, source-access limitations and A1/A2/Danalou distinctions retained in the source register and reports.
- [x] Original source PDFs and generated ZIP archives excluded from version control; stable publication links and hashes remain recorded where supplied.
- [x] Reproduction commands use repository-relative paths; the release reproduction runner does not assume a named user's home directory.
- [x] Core, layered, data, M9, M10, M11 and M13 checks are included in the release procedure; M10/M11 long analyses are run if resources permit.
- [x] Experimental assumptions, fitted Q, synthetic design claims and missing sample uncertainty are labeled.
- [x] Historical milestone outputs are retained; regenerated output differences are reported separately.
- [x] Relative Markdown links and `git diff --check` are checked.

## Before assigning a public reuse license or DOI

- [ ] Choose and approve a software/data license with the project owner. This checkout has no top-level `LICENSE`; no license is inferred or added by this preparation.
- [ ] Confirm the preferred author list, corresponding contact and citation metadata before adding `CITATION.cff` or publishing a DOI. These details are not established by the tracked project files.
- [ ] If redistributing any source article or supplementary PDF, confirm its license and repository policy first. Current public-tree policy excludes those PDFs; do not add them to generated bundles unless private/legal use is confirmed.
- [ ] For a scientific category-A claim, acquire and publish same-state paired TFC/support/interface measurements with uncertainty and a withheld-coupon/pressure validation. The present project remains category B.

## Release interpretation

The repository can be reviewed as a reproducible research-software/evidence candidate once the M14 verification record passes. It is **not yet ready for a fully licensed, citable public research release** until the project owner selects reuse terms and confirms citation authorship. It is not an independently validated A1 membrane predictor. No release, DOI registration or external publication is performed by this checklist.
