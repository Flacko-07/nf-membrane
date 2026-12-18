"""Independent equivalence checks for profiling-guided exact solver optimizations."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core.hyperelastic as he
import core.visco_compaction as vc


def reference_state(lam, ev, k, p):
    """Pre-optimization matrix implementation, retained as an independent oracle."""
    s = np.exp(k / 3.0)
    Fbar = np.diag(np.array([s, s, lam * s]))
    Fe = np.diag(np.array([s * np.exp(0.5 * ev), s * np.exp(0.5 * ev),
                           lam * s * np.exp(-ev)]))
    Pe = he.pk1(Fbar, p.mu_eq, p.lam_eq)
    Pn = he.pk1(Fe, p.mu_neq, p.lam_neq)
    P33 = s * (Pe[2, 2] + Pn[2, 2] * np.exp(-ev))
    Meq = Fbar.T @ Pe
    Mneq = Fe.T @ Pn
    A = -(np.trace(Meq) + np.trace(Mneq)) / 3.0 - p.H_c * k
    return P33, Mneq[2, 2], Mneq[0, 0], A


def reference_newton(x0, resid, kidx, klo, khi, tol, lamidx=None, maxit=80):
    """Original safeguarded Newton algorithm, including repeated residual calls."""
    x = np.array(x0, dtype=float)
    n = len(x)
    calls = 0

    def counted(z):
        nonlocal calls
        calls += 1
        return resid(z)

    for it in range(maxit):
        R = counted(x)
        rn = float(np.max(np.abs(R)))
        if rn < tol:
            if not (klo - 1e-10 <= x[kidx] <= khi + 1e-10):
                raise RuntimeError("reference root outside kappa bounds")
            return x, it + 1, rn, calls
        J = np.empty((n, n))
        h = 1e-20
        for j in range(n):
            xc = x.astype(complex)
            xc[j] += 1j * h
            J[:, j] = np.imag(counted(xc)) / h
        dx = np.linalg.solve(J, R)
        step = 1.0
        accepted = False
        for _ in range(50):
            xn = x - step * dx
            ok = True if lamidx is None else xn[lamidx] > 0.05
            if ok:
                rn_new = float(np.max(np.abs(counted(xn))))
                if rn_new < tol or rn_new <= (1.0 - 1e-4 * step) * rn:
                    accepted = True
                    break
            step *= 0.5
        if not accepted:
            raise RuntimeError("reference line search failed")
        x = xn
    raise RuntimeError("reference Newton did not converge")


def main():
    p = vc.FullParams(2e6, 1e7, 1e6, 5e6, 2e8, 5e5, 2e10, 0.8)
    rng = np.random.default_rng(731)
    max_state_error = 0.0
    for _ in range(100):
        x = [rng.uniform(0.55, 1.1), rng.uniform(-0.25, 0.25), rng.uniform(0.0, 0.5)]
        for index in range(3):
            z = [complex(v) for v in x]
            z[index] += 1e-20j
            a = np.asarray(vc._state(*z, p))
            b = np.asarray(reference_state(*z, p))
            max_state_error = max(max_state_error,
                                  float(np.max(np.abs(a - b)) / max(1.0, float(np.max(np.abs(b)))))
                                  if np.all(np.isfinite(a - b)) else float("inf"))
    if max_state_error > 2e-13:
        raise AssertionError(f"closed-form diagonal state differs from matrix oracle: {max_state_error}")
    print(f"PASS closed-form _state vs matrix oracle, including complex-step inputs: {max_state_error:.3e}")

    # Compare full implicit updates over loading, unloading and rest while swapping
    # only the state evaluator. The same safeguarded Newton and tolerances are used.
    current_state = vc._state
    state_errors = []
    try:
        lam_a = lam_b = 1.0
        ev_a = ev_b = kap_a = kap_b = 0.0
        for sig, dt in [(-0.1e6, 5.0), (-0.5e6, 10.0), (-1.0e6, 10.0),
                        (-0.4e6, 20.0), (0.0, 30.0), (0.0, 30.0)]:
            vc._state = reference_state
            old = vc.update_stress(sig, lam_a, ev_a, kap_a, dt, p)
            vc._state = current_state
            new = vc.update_stress(sig, lam_b, ev_b, kap_b, dt, p)
            state_errors.append(float(np.max(np.abs(np.asarray(old[:3]) - np.asarray(new[:3])))))
            lam_a, ev_a, kap_a = old[:3]
            lam_b, ev_b, kap_b = new[:3]
    finally:
        vc._state = current_state
    max_update_error = max(state_errors)
    if max_update_error > 2e-12:
        raise AssertionError(f"implicit update changed beyond roundoff: {max_update_error}")
    print(f"PASS loading/unloading implicit updates vs matrix oracle: {max_update_error:.3e}")

    def resid(x):
        return np.array([x[0] * x[0] - 2.0, x[1] + 0.25 * x[0] - 0.5])

    old_x, old_it, old_r, old_calls = reference_newton(
        [1.0, 0.0], resid, kidx=1, klo=-10.0, khi=10.0, tol=1e-13)
    calls = 0

    def counted_resid(x):
        nonlocal calls
        calls += 1
        return resid(x)

    new_x, new_it, new_r = vc._newton([1.0, 0.0], counted_resid, kidx=1,
                                      klo=-10.0, khi=10.0, tol=1e-13)
    if not np.allclose(new_x, old_x, rtol=0.0, atol=2e-15) or new_r != old_r:
        raise AssertionError("cached-residual Newton changed the reference solution/residual")
    if new_it != old_it or calls >= old_calls:
        raise AssertionError(f"expected same iterations and fewer calls: {new_it}/{old_it}, {calls}/{old_calls}")
    print(f"PASS cached Newton residual: same root/iterations ({new_it}), residual calls {old_calls}->{calls}")


if __name__ == "__main__":
    main()
