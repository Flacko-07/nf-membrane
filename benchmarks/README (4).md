# M9 audit and verification package

This package contains the three derivation documents, the equation-by-equation audit
checklist, and a runner for the existing Milestone 3/4 test suites.

## Contents

- `docs/MULTIPLICATIVE_STRESS_DERIVATION.md`
- `docs/PLASTIC_CONJUGACY_DERIVATION.md`
- `docs/MAXWELL_EVOLUTION_DERIVATION.md`
- `docs/M9_EQUATION_AUDIT.md`
- `benchmarks/run_existing_verification.py`

## Important provenance limitation

The derivations were prepared from archived shell-heredoc blocks in uploaded project
notes, not from a live checkout. This package does not contain `core/*.py` or the
existing tests, and it does not claim that the user's local checkout has been checked.
The audit statuses therefore remain UNVERIFIED until the runner is executed in the
actual `~/nf_membrane` checkout and the source diff against a retained baseline is done.

## Install into the project

From the directory containing the extracted `nf_membrane_m9_audit_package` folder:

```bash
cd ~/nf_membrane
cp /path/to/nf_membrane_m9_audit_package/docs/M9_EQUATION_AUDIT.md docs/
cp /path/to/nf_membrane_m9_audit_package/benchmarks/run_existing_verification.py benchmarks/
```

The three derivation documents are copies of the previously prepared package. Keep one
canonical copy in `docs/` if desired; they are not source-code modifications.

## Run on the live checkout

```bash
cd ~/nf_membrane
python3 benchmarks/run_existing_verification.py
```

The runner performs live checks of the isochoric `F_v` form, tensor Piola pull-back,
confined 3-D/1-D reduction, evolution rates, Newton failure handling, and stress-residual
scaling. It then executes the existing `tests/verify_viscoelastic.py` and
`tests/verify_compaction.py` suites. Missing files, failed checks or failed suites produce
exit status 1. The runner does not edit the engine, tests, or audit checklist.

The runner's source hashes are inventory fingerprints, not proof of equality with
archived source excerpts. An actual `diff` against a baseline checkout remains required
for audit item 0.8.

## Quantitative interpretation caveat

The Poisson-ratio formula for `p_M/P_app` is a small-strain scenario estimate. For the
quarantined prototype's equilibrium-only neo-Hookean scenario (`mu_eq=5 MPa`,
`Lambda_eq=10 MPa`), the finite-strain calculation gives `p_M=17.22 bar` at 30 bar
applied and reaches `p_M=25 bar` at about 47.43 bar applied. These are scenario results,
not identified A1 properties. Thus the T2 failure mechanism is plausible and directionally
consistent, but the small-strain table does not close the conversion exactly.
