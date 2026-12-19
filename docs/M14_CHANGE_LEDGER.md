# M14 change ledger — final research consolidation and release preparation

## Baseline

- Baseline branch: `codex/rebuild-nf-membrane`.
- Baseline HEAD at audit start: `5b3f1807ce843c45fa1e8055fa5494da9f8fd53d` (M13 commit).
- Worktree was clean and tracking `origin/codex/rebuild-nf-membrane` before M14 edits.
- M13 is already committed and pushed; M14 preserves that history and adds one release-preparation commit after verification.

## Independent M13 check

From `R0=1/2.44−1/93.14`, the one-point fit gives `A_PA=2.5056405733 LMH/bar`. Reapplying the recorded T1 equation yields held-out predictions 2.3579023, 2.1607895 and 1.9646765 LMH/bar at 55/80/100 bar. Independently calculated T1 RMSE is 0.6986823 LMH/bar and MAPE 48.7952%, matching the stored result. The remaining errors are all positive (0.64790, 0.72079, 0.72468 LMH/bar). T2 remains unsupported because Q is fit to the transport target and no state-matched independent interface-connectivity predictor is available.

## Audit findings and edits

- Replaced the additive M9–M13 report fragments with one consolidated research report that distinguishes mathematical verification, numerical verification, internal comparisons, and independent experimental evidence.
- Added a complete environment/reproduction guide and public-release checklist.
- Added portable Markdown link verification and an M9–M14 runner that executes M10/M11 long analyses and all M13 checks, compares regenerated scientific artifacts with stored files, records mismatches separately, and restores historical results.
- Removed the M13 runner's hard-coded `/home/nflacko/nf_membrane` reference; Git metadata capture now uses the repository root discovered by Python.
- Corrected stale M13 documentation about pending CI: commit `5b3f180` is on origin and GitHub Verify NF membrane run 4 completed successfully.
- No scientific source measurements were added or changed. No M2 source file or equation was modified.

## Verification and commit

Final release verification used Windows Python 3.14.5 and NumPy 2.4.4 on baseline M13 commit `5b3f1807ce843c45fa1e8055fa5494da9f8fd53d`:

- M14 runner: 8/8 command groups passed. These include documentation links, canonical dataset rebuild and data contract; M10's 18/18 command suite (including the 67-second layered-history benchmark); M11 forward trajectories, the 200-second design analysis and its 13/13 verification set; and M13's 15/15 checks.
- Canonical dataset hash matched its stored version; all 176 baseline result files were restored after comparison.
- Zero scientific-result mismatches. Twenty-five files had line-ending-only changes between Windows-generated and stored outputs; normalized text hashes match. New or changed reproduction logs are retained under `results/reproduction/m14/regenerated_outputs/`.
- Markdown check: 49 files, 39 local links, zero broken links. `git diff --check` passed.
- Git release audit found 353 tracked files totaling approximately 1.4 MB; source PDFs and generated ZIP archives are excluded from tracking. The repository has no top-level reuse license or citation metadata, so the public reuse/citation gates remain open pending project-owner decisions.
- The three protected M2 source files were not changed.

The machine-readable command and artifact record is `results/reproduction/m14/run_summary.json`. The M14 release-preparation commit SHA and exact changed-file list are recorded after commit. No push is performed by M14.
