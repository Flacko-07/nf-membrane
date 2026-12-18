"""tests/verify_membrane_base.py - engine-independent membrane modules. numpy only."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from membrane.compaction import kappa_max, kappa_update, porosity, permeability
from membrane.transport import solve_flux, pressure_profile
from membrane.protocols import protocol

def t_bounds():
    rng = np.random.default_rng(0); kmax = kappa_max(0.6, 0.3); k = 0.0
    for _ in range(20000):
        A = rng.uniform(-1e7, 1e7); dt = rng.uniform(1e-3, 100.0)
        knew = kappa_update(k, A, dt, 5e9, kmax)
        assert knew >= k - 1e-15 and knew <= kmax + 1e-15
        k = knew

def t_no_reversal():
    kmax = kappa_max(0.6, 0.3)
    k = kappa_update(0.0, 1e6, 100.0, 5e9, kmax)
    assert kappa_update(k, -1e6, 100.0, 5e9, kmax) == k

def t_kappa_order():
    kmax, eta, A = 0.5, 1e9, 1e6
    errs = []
    for dt in (10.0, 5.0, 2.5):
        k, t = 0.0, 0.0
        while t < 1000.0 - 1e-12:
            k = kappa_update(k, A, dt, eta, kmax); t += dt
        errs.append(abs(k - kmax*(1 - np.exp(-A*1000/(eta*kmax)))))
    assert errs[0]/errs[1] > 1.7 and errs[1]/errs[2] > 1.7, errs

def t_porosity_k():
    assert abs(porosity(1.0, 0.6) - 0.6) < 1e-14
    kmax = kappa_max(0.6, 0.3)
    assert abs(porosity(np.exp(-kmax), 0.6) - 0.3) < 1e-12
    for J in np.linspace(np.exp(-kmax), 1.0, 50):
        assert permeability(porosity(J, 0.6), 0.6, 5e-16) > 0.0

def t_resistance():
    delta = np.array([2e-7, 1e-4]); k = np.array([1e-18, 5e-16]); mu, dp = 8.9e-4, 1e6
    q = solve_flux(dp, mu, delta, k)
    assert abs(q - dp/(mu*(delta[0]/k[0] + delta[1]/k[1]))) / q < 1e-14
    p = pressure_profile(dp, mu, q, delta, k)
    assert abs(p[-1] - 0.5*mu*q*delta[-1]/k[-1]) < 1e-6
    sig = p - dp
    assert np.all(sig <= 0) and abs(sig[-1]) < dp

def t_protocols():
    t = np.linspace(0, 7200, 72001)
    for name in ("A", "B", "C", "D1", "D2", "D3"):
        p = protocol(name)(t)
        assert abs(p.max() - 1e6) < 1e-9 and np.all(p >= 0)

if __name__ == "__main__":
    tests = [t_bounds, t_no_reversal, t_kappa_order, t_porosity_k, t_resistance, t_protocols]
    fails = 0
    for f in tests:
        try: f(); print("PASS ", f.__name__)
        except AssertionError as e: fails += 1; print("FAIL ", f.__name__, e)
    print(f"{len(tests)-fails}/{len(tests)} tests passed")
    sys.exit(1 if fails else 0)
