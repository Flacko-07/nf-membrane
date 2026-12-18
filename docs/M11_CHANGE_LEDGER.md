# M11 change ledger

## Baseline and clean-commit verification

- Exact baseline commit: 750ae3cce9de31ac782e0b2561186a6847ecbc5c.
- Baseline tree: 0d3642fdcbe96025c2cfebf009c4bacfae0a0abe.
- Windows Git confirmed the worktree was clean before baseline verification.
- Environment: Windows Python 3.14.5, NumPy 2.4.4, supported by requirements.txt.
- Ten baseline commands passed: canonical data contract, all five core suites, M10
  optimization equivalence, M9 final verification, M9 manifest and the M10 synthetic
  identifiability run. Per-command logs and timings are under
  results/reproduction/m11/baseline_750ae3c/.
- Historical M10 Windows and WSL runs under results/reproduction/m10/ were preserved.
- After the M11 source commit, 13 verification commands passed on its exact tree
  5cd1213d8f4b3817fcc80ed3ab86e9e8d93b23bc (commit 98e342c157b3a9173f8d95b5a8575255bafdaab4)
  under the same supported environment. The run began from a clean worktree. Its
  per-command logs and summary are committed under
  results/reproduction/m11/committed_98e342c/.

## M10 scientific closeout

- Corrected the final report wording: A1 support thickness is residual post-unloading;
  A1 permeance is separately measured under applied hydraulic pressure. Corrected the
  M10 identifiability table to call the four contrasts residual-thickness contrasts.
- Replaced the pseudoinverse coordinate CRLB calculation in
  benchmarks/m10_synthetic_identifiability.py. Rank-deficient Jacobians now report
  singular values, identifiable right-singular combinations, nullspace directions,
  parameter nullspace loading and unbounded coordinate uncertainty. Finite coordinate
  CRLBs and covariance are computed only after a full-rank Fisher solve.
- Added tests/verify_m10_fisher_identifiability.py for both rank-deficient and
  full-rank examples. Both pass.
- Updated results/m10/synthetic_identifiability.json and the M10 identifiability report.

## M9 source fingerprints and live-source audit

- Recomputed full SHA-256 fingerprints in docs/M9_EQUATION_AUDIT.md for all
  constitutive source files and the two historical material tests, and added the M10
  optimization reference test fingerprint.
- The audit explicitly distinguishes changed source-code identity from equation-level
  equivalence. The scalar confined state and cached Newton residual were compared with
  retained pre-M10 matrix/Newton reference implementations.
- Reran benchmarks/m9_constitutive_audit.py on live source: 32 PASS, 0 FAIL,
  0 NOT RUN. Its log and JSON are stored under
  results/reproduction/m11/live_source_audit/.
- The first audit run exposed two stale auditor issues: it rejected valid dt=0 despite
  the amended contract, and left the independent lateral-stress check as NOT RUN. The
  auditor now tests dt<0 rejection and dt=0 frozen internal variables, and checks the
  lateral factor against the independent matrix formula. The pre-fix log and JSON are
  retained with explicit pre-fix names.

## Actual forward observation operators and design

- Added benchmarks/m11_forward_observation_model.py. Its observation operators report
  loaded support thickness, cell axial stretch, loaded total-stack permeance,
  pressure-hold deformation, post-unload residual thickness and frozen-geometry
  residual permeance, plus recovery-time thickness and transport.
- Each load, hold, unload and recovery step advances the same committed state through
  core.visco_compaction and membrane.layered.Stack. No reduced phenomenological
  response replaces the active solver.
- M0 has no active Maxwell or compaction evolution; M1 uses the Maxwell branch with
  compaction disabled; M2 uses the current compaction formulation. The central support
  stiffness multiplier is 5 because the scale-1 material scenario leaves the current
  porosity domain / coupled flux solve at some higher pressures. This is disclosed as
  a scenario limitation, not treated as an identified modulus.
- Residual permeance is the infinitesimal-gradient Darcy limit on frozen residual
  geometry. Finite probe-induced deformation, isolated-layer state changes, in-plane
  deformation, directional permeability and temperature dependence cannot be computed
  from the present model.
- Added tests/verify_m11_forward_observation_model.py; it verifies actual load/hold/
  unload/recovery histories and the expected M0 elastic, M1 delayed-recovery and M2
  persistent-set signatures.
- Added benchmarks/m11_design_analysis.py. It compares four candidate programmes
  using three deterministic material/rate scenarios and three measurement-noise levels.
  The parameter ranges are coverage assumptions, not priors or probability
  distributions.
- Minimum candidate meeting the specified 3-sigma pairwise model-separation rule is
  one fresh coupon: 150 bar, 300 s ramp, 3,600 s hold, 300 s unload, concurrent loaded
  support thickness/local axial stretch/permeance, hold deformation, immediate
  residual measurements, and recovery observations at 60, 300, 1,800 and 7,200 s.
  Worst pairwise distances across the three scenario points at twice nominal noise are
  11.23 (M0/M1), 59.43 (M0/M2) and 58.90 (M1/M2).
- The four-pressure permeance-only and residual-only candidates fail to distinguish
  all model pairs. Two-pressure full-state measurements improve M2 local sensitivity
  but require two fresh coupons.
- M2 local sensitivities cover four grouped support parameters, not the full eight
  physical constants. The full-state design is rank 4/4 with condition number 148.5;
  residual-only is rank 2/4 and all coordinate uncertainties are unbounded. Pressure-
  only is formally rank 4/4 but has condition number 2.71e6 and huge parameter
  correlations. Noise factors of 0.5, 1 and 2 are saved.
- Results are in results/m11/forward_model_trajectories.csv,
  design_scores.csv and design_analysis.json.

## Continuous integration

- Added benchmarks/m11_reproducibility.py to capture tested commit/tree, environment,
  per-command exit status and runtime, with an individual log per check.
- Added .github/workflows/verify.yml for supported Python 3.14 / NumPy 2 checks on
  pushes, pull requests and manual dispatch. It runs data, core, M9, M10 and M11
  forward-observation checks.
- Added .github/workflows/long-benchmarks.yml for weekly and manual execution of the
  long layered-history benchmark and M11 forward/design analyses.

## Publishing

All work remains local. No push or publication was made under the M11 directive.
