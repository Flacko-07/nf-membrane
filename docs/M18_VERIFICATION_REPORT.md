# M18 verification report

## Baseline and scope

Initial and final HEAD are both `c9909cec098cbf60f539e133094cc024a5cc1a69`; no commit or push occurred. Branch remains `codex/rebuild-nf-membrane`, tracking origin. Initial worktree was clean. Final changes are untracked M18 docs, acquisition package, metadata CSVs and `tests/test_m18_acquisition.py`. `git diff --check` passed in WSL. No tracked file changed; M2/M15/M16 code and historical outputs remain unchanged.

## Environment and commands

Environment: WSL Ubuntu, Python 3.12.3; standard-library-only implementation; no external packages required. Actual command:

```sh
python3 -m unittest discover -s tests -p "test_m18*.py" -v
```

Exit code: 0. Result: **13 tests passed**. Coverage includes schema/record validation and synthetic classification, unit conversions, hand-calculated flux/permeance/rejection, pressure-history chronology, repeated-measure grouping, null preservation, uncertainty propagation, coupon/lot identity, duplicate IDs, direct-measurement provenance, append duplicate guard, and thickness-derived mechanics.

```sh
python3 -c 'import json; json.load(open("research/m18_experimental/schema.json", encoding="utf-8")); print("M18 schema JSON parsed")'
```

Exit code: 0. JSON schema syntax parsed successfully. `git diff --check` exit code 0. No full M17/M2/M15/M16 regeneration or study was run; doing so is unnecessary for this isolated acquisition code and could rewrite historical results. No environmental package install occurred.

An initial attempt used the Windows `python` command (MGLTools Python 2.7) and an invalid unittest module import, so that invocation failed before exercising tests. The correct WSL Python 3.12 discovery command above was then run and passed. This failed setup attempt did not alter repository files.

## Limits

Tests use only synthetic in-memory fixtures explicitly labelled `SYNTHETIC`; no sample measurements are included. JSON parsing is verified, and semantic behavior is tested through the custom Python validator; a third-party JSON Schema validator was not installed or required. No experiment, procurement, facility booking, model fit, or scientific regeneration was performed.
