#!/usr/bin/env python3
"""Re-run existing M3/M4 suites and perform live-source Step-0 spot checks.

This script adds no constitutive code and edits no project source. It must be copied
into ~/nf_membrane/benchmarks/ and run from that checkout. Missing files, failed
checks, or missing suites make the run incomplete (exit status 1).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import inspect
import importlib.util
import pathlib
import subprocess
import sys
import traceback
from typing import Callable

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCES = (
    "core/hyperelastic.py",
    "core/viscoelastic.py",
    "core/visco_compaction.py",
)
SUITES = (
    "tests/verify_viscoelastic.py",
    "tests/verify_compaction.py",
)

checks: list[tuple[str, bool, str]] = []

def record(name: str, ok: bool, detail: str) -> None:
    checks.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL':4s} {name}: {detail}")

def max_abs(a, b) -> float:
    import numpy as np
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b))))

def complex_step_gradient(fun: Callable, F, h: float = 1e-20):
    import numpy as np
    grad = np.zeros((3, 3), dtype=float)
    for i in range(3):
        for j in range(3):
            Fc = np.asarray(F, dtype=complex).copy()
            Fc[i, j] += 1j * h
            grad[i, j] = float(np.imag(fun(Fc)) / h)
    return grad

print("=" * 78)
print("M9 live-source audit: provenance checks + existing M3/M4 verification")
print(f"Repository root: {ROOT}")
print("No source files will be modified.")
print("=" * 78)

# Inventory hashes are provenance fingerprints for this run, not proof of equality
# with the archived conversation heredocs (no baseline hashes are embedded).
print("\n[1] Live source inventory")
source_missing = []
for rel in SOURCES:
    path = ROOT / rel
    if path.is_file():
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"  PRESENT  {rel}  sha256={digest}")
    else:
        source_missing.append(rel)
        print(f"  MISSING  {rel}")
record("required source files present", not source_missing,
       "all three source files found" if not source_missing else "missing: " + ", ".join(source_missing))

# All checks below require the expected modules. A failed import is NOT RUN, not pass.
modules_ok = False
try:
    sys.path.insert(0, str(ROOT))
    import numpy as np
    from core import hyperelastic as he
    from core import viscoelastic as ve
    from core import visco_compaction as vc
    modules_ok = True
except Exception as exc:  # import errors are audit failures
    record("live source import", False, f"{type(exc).__name__}: {exc}")

if modules_ok:
    print("\n[2] Step-0 runtime and equation spot checks")

    # 0.1 + 0.2: exact anisotropic Fv form and unit determinant.
    try:
        expected_errors = []
        det_errors = []
        for ev_value in (-0.5, -0.1, 0.0, 0.1, 0.5):
            actual = np.asarray(ve._Fv_of(ev_value), dtype=float)
            expected = np.diag([np.exp(-ev_value / 2), np.exp(-ev_value / 2), np.exp(ev_value)])
            expected_errors.append(max_abs(actual, expected))
            det_errors.append(abs(float(np.linalg.det(actual)) - 1.0))
        form_err = max(expected_errors)
        det_err = max(det_errors)
        ok = form_err <= 1e-13 and det_err <= 1e-12
        record("0.1/0.2 Fv form and isochoric determinant", ok,
               f"max matrix error={form_err:.3e}; max |det(Fv)-1|={det_err:.3e}")
    except Exception as exc:
        record("0.1/0.2 Fv form and isochoric determinant", False,
               f"{type(exc).__name__}: {exc}")

    # 0.3: full tensor Piola pull-back and derivative of the actual energy.
    try:
        p = vc.FullParams(2.0e6, 1.0e7, 1.0e6, 5.0e6, 2.0e8,
                          5.0e5, 2.0e10, 0.55)
        F = np.array([[1.02, 0.03, 0.01], [0.00, 0.97, 0.02], [0.01, 0.00, 0.94]])
        Fv = ve._Fv_of(0.17)
        kappa = 0.13
        s = np.exp(kappa / 3.0)
        Fbar = s * F
        Fe = s * (F @ np.linalg.inv(Fv))
        expected_P = s * (
            he.pk1(Fbar, p.mu_eq, p.lam_eq)
            + he.pk1(Fe, p.mu_neq, p.lam_neq) @ np.linalg.inv(Fv).T
        )
        actual_P = vc.pk1_full(F, Fv, kappa, p)
        formula_err = max_abs(actual_P, expected_P)
        grad = complex_step_gradient(lambda G: vc.psi_full(G, Fv, kappa, p), F)
        derivative_err = max_abs(actual_P, grad)
        scale = max(1.0, float(np.max(np.abs(grad))))
        rel_derivative_err = derivative_err / scale
        ok = formula_err <= 1e-8 and rel_derivative_err <= 1e-10
        record("0.3 tensor Piola pull-back and P=dPsi/dF", ok,
               f"formula abs err={formula_err:.3e}; complex-step rel err={rel_derivative_err:.3e}")
    except Exception as exc:
        record("0.3 tensor Piola pull-back and P=dPsi/dF", False,
               f"{type(exc).__name__}: {exc}")

    # 0.4 + 0.5: compare the confined reduction to the 3-D functions.
    try:
        p = vc.FullParams(2.0e6, 1.0e7, 1.0e6, 5.0e6, 2.0e8,
                          5.0e5, 2.0e10, 0.55)
        errors = []
        for lam in (0.96, 1.0, 1.04):
            for ev in (-0.12, 0.0, 0.09):
                for kappa in (0.0, 0.08, 0.2):
                    F = np.diag([1.0, 1.0, lam])
                    Fv = ve._Fv_of(ev)
                    P3 = vc.pk1_full(F, Fv, kappa, p)
                    Meq, Mneq = vc.mandel_pair(F, Fv, kappa, p)
                    A3 = vc.A_kappa(F, Fv, kappa, p)
                    state = vc._state(lam, ev, kappa, p)
                    errors.extend([
                        abs(float(P3[2, 2]) - float(state[0])),
                        abs(float(Mneq[2, 2]) - float(state[1])),
                        abs(float(Mneq[0, 0]) - float(state[2])),
                        abs(float(A3) - float(state[3])),
                    ])
                    rv, rk = vc.rates(lam, ev, kappa, p)
                    rv_expected = (Mneq[2, 2] - Mneq[0, 0]) / (3.0 * p.eta_D)
                    A_expected = -(np.trace(Meq) + np.trace(Mneq)) / 3.0 - p.H_c * kappa
                    rk_expected = (1.0 - kappa / p.kmax) * max(float(A_expected), 0.0) / p.eta_k
                    errors.extend([abs(float(rv) - float(rv_expected)), abs(float(rk) - float(rk_expected))])
        worst = max(errors, default=0.0)
        ok = worst <= 1e-7
        record("0.4/0.5 confined _state and rates reduction", ok,
               f"worst absolute component difference={worst:.3e}")
    except Exception as exc:
        record("0.4/0.5 confined _state and rates reduction", False,
               f"{type(exc).__name__}: {exc}")

    # 0.6: force the generic Newton routine to exhaust its iteration budget.
    try:
        def impossible_residual(x):
            return np.array([x[0] * x[0] + 1.0])
        try:
            vc._newton([1.0], impossible_residual, kidx=0, klo=0.0, khi=1.0,
                       tol=1e-14, maxit=1)
        except RuntimeError as exc:
            record("0.6 Newton non-convergence raises", True, str(exc))
        else:
            record("0.6 Newton non-convergence raises", False,
                   "returned a state instead of raising RuntimeError")
    except Exception as exc:
        record("0.6 Newton non-convergence raises", False,
               f"unexpected {type(exc).__name__}: {exc}")

    # 0.7: scaled force residual is visible in the live update_stress implementation.
    try:
        update_source = inspect.getsource(vc.update_stress)
        has_scale = "scale = max" in update_source and "(P33 - sig)/scale" in update_source
        record("0.7 stress residual scaling", has_scale,
               "scaled P33 residual found" if has_scale else "expected scaling pattern not found")
    except Exception as exc:
        record("0.7 stress residual scaling", False, f"{type(exc).__name__}: {exc}")

    # Verify the actual parameter objects, not source-text markers. The test
    # files use positional dataclass constructors, so searching for the literal
    # field name `mu_neq` can incorrectly reject a valid nonzero configuration.
    print("\n[3] Maxwell branch exercise in existing tests")
    for rel in SUITES:
        path = ROOT / rel
        if not path.is_file():
            record(f"Maxwell branch active in {rel}", False, "NOT RUN: suite file absent")
            continue
        try:
            spec = importlib.util.spec_from_file_location(
                f"_m9_audit_{path.stem}", path
            )
            if spec is None or spec.loader is None:
                raise RuntimeError("could not create an import specification")
            test_module = importlib.util.module_from_spec(spec)
            # Test files call sys.exit() after running their checks.
            # Catch successful exits so the audit runner can continue.
            # Suppress this probe output; section [4] runs the suites visibly.
            with contextlib.redirect_stdout(io.StringIO()), \
                 contextlib.redirect_stderr(io.StringIO()):
                try:
                    spec.loader.exec_module(test_module)
                except SystemExit as exc:
                    if exc.code not in (None, 0):
                        raise RuntimeError(
                            f"suite probe exited with status {exc.code!r}"
                        )
            params = getattr(test_module, "P", None)
            if params is None:
                record(f"Maxwell branch active in {rel}", False,
                       "suite has no primary P parameter object")
                continue
            mu_neq = float(getattr(params, "mu_neq"))
            lam_neq = float(getattr(params, "lam_neq"))
            active = mu_neq > 0.0 and lam_neq >= 0.0
            record(f"Maxwell branch active in {rel}", active,
                   f"runtime P: mu_neq={mu_neq:.6g} Pa; "
                   f"lam_neq={lam_neq:.6g} Pa")
        except Exception as exc:
            record(f"Maxwell branch active in {rel}", False,
                   f"{type(exc).__name__}: {exc}")
else:
    print("\n[2] Step-0 runtime checks NOT RUN because live source import failed.")
    record("Step-0 runtime checks", False, "NOT RUN: required modules could not be imported")

# Execute the original suites. Capture and print full output so individual checks
# and their measured residuals are visible in the saved terminal transcript.
print("\n[4] Existing suite execution")
suite_results = []
for rel in SUITES:
    path = ROOT / rel
    if not path.is_file():
        print(f"NOT RUN {rel}: file absent")
        suite_results.append((rel, False, "NOT RUN: file absent"))
        continue
    print(f"\n--- {rel} ---")
    proc = subprocess.run([sys.executable, str(path)], cwd=ROOT,
                          capture_output=True, text=True)
    output = (proc.stdout or "") + (proc.stderr or "")
    if output.strip():
        print(output.rstrip())
    ok = proc.returncode == 0
    status = "PASS" if ok else "FAIL"
    print(f"--- {status}: exit code {proc.returncode} ---")
    suite_results.append((rel, ok, f"exit code {proc.returncode}"))

print("\n[5] Summary")
for name, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
for rel, ok, detail in suite_results:
    print(f"{'PASS' if ok else 'FAIL/NOT RUN'}  {rel}: {detail}")

n_bad_checks = sum(not ok for _, ok, _ in checks)
n_bad_suites = sum(not ok for _, ok, _ in suite_results)
print("-" * 78)
print(f"Spot checks: {len(checks) - n_bad_checks}/{len(checks)} passed")
print(f"Suites: {len(suite_results) - n_bad_suites}/{len(suite_results)} passed")
if n_bad_checks or n_bad_suites:
    print("VERIFICATION INCOMPLETE. Do not proceed to implementation or sign off audit rows.")
    raise SystemExit(1)
print("All live-source spot checks and existing suites passed. Archived/live diff is still a separate provenance task.")
