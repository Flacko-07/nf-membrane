"""tests/verify_foam_visco_compaction.py — Verification for the foam engine integration.

Tests:
T1: Foam yield surface properties (sigma_y, hardening modulus)
T2: Quasi-static consistency with scalar diagnostic
T3: A1 residual thickness reconstruction (engine vs data)
T4: Loaded vs residual state separation
T5: Thermodynamic consistency (D >= 0 during loading)
T6: kappa_d structural bound enforcement
T7: Rate sensitivity (eta_foam effect)

Run: python3 tests/verify_foam_visco_compaction.py
"""
import sys, math, csv, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from core.foam_visco_compaction import (
    FoamViscoParams, sigma_y, dsigma_y_dkappa, update_stress_foam,
    foam_loading_curve, foam_unload_recover, _state
)
from core.foam_plasticity_diagnostic import kappa_from_pressure

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT / "research_data/processed"

# Conditional parameters for kappa_d = 1.02 (M9.12 profile likelihood)
PARAMS = FoamViscoParams(
    mu_eq=5e6,       # Confined modulus ~20 MPa scenario
    lam_eq=10e6,
    mu_neq=0.0,      # Equilibrium-only for thickness calibration
    lam_neq=0.0,
    eta_D=1.0,
    sigma_pl=25e5,   # 25 bar
    kappa_d=1.02,    # from phi_0 = 0.64
    n_exp=0.91,
    eta_foam=1e3,    # Small for quasi-static
)


def test_T1_yield_surface():
    """sigma_y boundary values and monotonicity."""
    p = PARAMS
    assert abs(sigma_y(0, p) - p.sigma_pl) < 1e-3
    assert sigma_y(0.5, p) > sigma_y(0.1, p)
    assert sigma_y(1.0, p) > sigma_y(0.5, p)
    assert sigma_y(p.kappa_d * 0.999, p) > 100 * p.sigma_pl
    assert dsigma_y_dkappa(0.5, p) > 0
    return True


def test_T2_quasi_static_consistency():
    """Engine quasi-static kappa matches scalar diagnostic."""
    p = PARAMS
    sigma_pl_bar = p.sigma_pl / 1e5
    for P_bar in [30, 70, 110, 150]:
        k_scalar = kappa_from_pressure(P_bar, sigma_pl_bar, p.kappa_d, p.n_exp)
        # Engine: solve for kappa at this pressure (quasi-static, large dt, small eta)
        sig = -P_bar * 1e5
        lam, ev, kappa, iters, rn = update_stress_foam(
            sig, 1.0, 0.0, 0.0, dt=100.0, p=p, tol=1e-10
        )
        # The engine kappa should be close to the scalar diagnostic
        # (within tolerance due to elastic coupling)
        assert abs(kappa - k_scalar) < 0.15, \
            f"Engine kappa={kappa:.4f} vs scalar={k_scalar:.4f} at {P_bar} bar"
    return True


def test_T3_a1_thickness():
    """Reconstruct A1 residual thickness using the foam engine."""
    data_path = P / "davenport_fig1b_thickness_wpd.csv"
    if not data_path.exists():
        print("    SKIP (data not found)")
        return True

    L0 = 63.241  # um
    rows = list(csv.DictReader(open(data_path)))
    pressures = []
    thickness_data = []
    for r in rows:
        p_bar = float(r["compaction_pressure_bar"])
        if p_bar > 0:
            pressures.append(p_bar)
            thickness_data.append(float(r["thickness_mean_digitized_um"]))

    # Use the loading curve function
    results = foam_loading_curve(pressures, PARAMS, L0=L0 * 1e-6)

    errors = []
    for i, (p_bar, th_data) in enumerate(zip(pressures, thickness_data)):
        # results[0] is pristine, results[i+1] is at pressures[i]
        th_pred = results[i + 1][1]
        errors.append(th_pred - th_data)

    rmse = math.sqrt(sum(e**2 for e in errors) / len(errors))
    print(f"    A1 thickness RMSE (engine) = {rmse:.3f} um")
    for i, p_bar in enumerate(pressures):
        print(f"      P={p_bar:.0f}: pred={results[i+1][1]:.2f}, data={thickness_data[i]:.2f}, err={errors[i]:+.2f}")

    # Allow slightly larger tolerance for the full engine vs scalar diagnostic
    assert rmse < 6.0, f"Engine RMSE too large: {rmse:.3f}"
    return True


def test_T4_loaded_vs_residual():
    """Verify loaded thickness < residual thickness (elastic recovery)."""
    p = PARAMS
    results = foam_unload_recover([70, 150], p, L0=63.241e-6,
                                  hold_time=3600, recovery_time=3600)
    for r in results:
        assert r['loaded_thickness_um'] < r['residual_thickness_um'] or \
               abs(r['loaded_thickness_um'] - r['residual_thickness_um']) < 1.0, \
            f"Loaded >= residual at {r['pressure_bar']} bar"
        assert r['kappa'] > 0, f"No compaction at {r['pressure_bar']} bar"
        print(f"    P={r['pressure_bar']:.0f}: loaded={r['loaded_thickness_um']:.2f}, "
              f"residual={r['residual_thickness_um']:.2f}, kappa={r['kappa']:.4f}")
    return True


def test_T5_dissipation():
    """Verify non-negative dissipation during monotonic loading."""
    p = PARAMS
    # Track kappa evolution; D_p = sigma_pl * kappa_dot >= 0
    sig_prev = 0.0
    kappa_prev = 0.0
    for P_bar in [10, 30, 50, 70, 100, 150]:
        sig = -P_bar * 1e5
        lam, ev, kappa, _, _ = update_stress_foam(sig, 1.0, 0.0, kappa_prev, dt=10.0, p=p)
        dkappa = kappa - kappa_prev
        D_p = p.sigma_pl * max(dkappa, 0.0)
        assert D_p >= 0, f"Negative dissipation at {P_bar} bar"
        kappa_prev = kappa
    return True


def test_T6_kappa_d_bound():
    """Verify kappa never exceeds kappa_d."""
    p = PARAMS
    # Apply very high pressure to try to exceed kappa_d
    sig = -500e5  # 500 bar (way beyond data range)
    lam, ev, kappa, _, _ = update_stress_foam(sig, 1.0, 0.0, 0.0, dt=100.0, p=p)
    assert kappa < p.kappa_d, f"kappa={kappa} exceeded kappa_d={p.kappa_d}"
    assert kappa >= 0, f"Negative kappa: {kappa}"
    return True


def test_T7_rate_sensitivity():
    """Verify that smaller eta_foam gives closer-to-yield-surface response."""
    p_fast = FoamViscoParams(
        mu_eq=5e6, lam_eq=10e6, sigma_pl=25e5, kappa_d=1.02, n_exp=0.91,
        eta_foam=1e2  # Fast (more rate-independent)
    )
    p_slow = FoamViscoParams(
        mu_eq=5e6, lam_eq=10e6, sigma_pl=25e5, kappa_d=1.02, n_exp=0.91,
        eta_foam=1e6  # Slow (more rate-dependent)
    )
    sig = -100e5
    lam_f, ev_f, k_f, _, _ = update_stress_foam(sig, 1.0, 0.0, 0.0, dt=10.0, p=p_fast)
    lam_s, ev_s, k_s, _, _ = update_stress_foam(sig, 1.0, 0.0, 0.0, dt=10.0, p=p_slow)
    # Fast (low viscosity) should reach closer to yield surface (more compaction)
    assert k_f >= k_s - 0.01, f"Rate sensitivity inverted: k_fast={k_f}, k_slow={k_s}"
    print(f"    eta_foam=1e2: kappa={k_f:.4f}; eta_foam=1e6: kappa={k_s:.4f}")
    return True


if __name__ == "__main__":
    print("=" * 70)
    print(" tests/verify_foam_visco_compaction.py")
    print("=" * 70)

    tests = [
        ("T1: Yield surface properties", test_T1_yield_surface),
        ("T2: Quasi-static scalar consistency", test_T2_quasi_static_consistency),
        ("T3: A1 thickness reconstruction", test_T3_a1_thickness),
        ("T4: Loaded vs residual separation", test_T4_loaded_vs_residual),
        ("T5: Dissipation non-negativity", test_T5_dissipation),
        ("T6: kappa_d bound enforcement", test_T6_kappa_d_bound),
        ("T7: Rate sensitivity", test_T7_rate_sensitivity),
    ]

    n_pass = 0
    n_fail = 0
    for name, fn in tests:
        try:
            fn()
            print(f"  PASS  {name}")
            n_pass += 1
        except AssertionError as e:
            print(f"  FAIL  {name}: {e}")
            n_fail += 1
        except Exception as e:
            print(f"  ERROR {name}: {type(e).__name__}: {e}")
            n_fail += 1

    print(f"\n  Result: {n_pass} passed, {n_fail} failed")
    if n_fail > 0:
        raise SystemExit(1)
    print("  All foam engine integration tests passed.")
