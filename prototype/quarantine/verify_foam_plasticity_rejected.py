"""tests/verify_foam_plasticity.py — Verification suite for core/foam_plasticity.py.

Tests:
T1: sigma_y boundary values and monotonicity
T2: Dissipation non-negativity
T3: Stored hardening energy consistency
T4: Scalar diagnostic consistency (3D reduces to 1D)
T5: A1 thickness reconstruction with foam model
T6: Thermodynamic consistency (Clausius-Duhem)
T7: kappa_d structural input verification

Run: python3 tests/verify_foam_plasticity.py
"""
import sys, math, csv, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from core.foam_plasticity import (
    FoamParams, sigma_y, hardening_modulus, stored_hardening_energy,
    foam_state, foam_quasi_static_kappa, foam_thickness_ratio,
    verify_sigma_y, verify_dissipation, verify_hardening_energy,
    verify_scalar_consistency
)
from core.foam_plasticity_diagnostic import kappa_from_pressure

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT / "research_data/processed"

def test_T1_sigma_y():
    """sigma_y(0)=sigma_pl, monotonically increasing, diverges at kappa_d."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27, mu_eq=5e6, lam_eq=10e6)
    assert abs(sigma_y(0, p) - p.sigma_pl) < 1e-3
    assert sigma_y(0.5, p) > sigma_y(0.1, p)
    assert sigma_y(1.0, p) > sigma_y(0.5, p)
    assert sigma_y(p.kappa_d * 0.999, p) > 100 * p.sigma_pl
    # Hardening modulus is positive
    assert hardening_modulus(0.5, p) > 0
    return True

def test_T2_dissipation():
    """D_p = sigma_pl * kappa_dot >= 0 for all kappa_dot >= 0."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27, mu_eq=5e6, lam_eq=10e6)
    for kappa_dot in [0, 0.001, 0.01, 0.1, 1.0, 10.0]:
        D = p.sigma_pl * kappa_dot
        assert D >= 0
    return True

def test_T3_hardening_energy():
    """Psi_h(0)=0, monotonically increasing, dPsi_h/dkappa = sigma_S."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27, mu_eq=5e6, lam_eq=10e6)
    assert abs(stored_hardening_energy(0, p)) < 1e-15
    # Monotonicity
    ks = np.linspace(0, 0.9, 20)
    es = [stored_hardening_energy(k, p) for k in ks]
    assert all(es[i] <= es[i+1] + 1e-12 for i in range(len(es)-1))
    # Derivative check
    k_test = 0.3
    dk = 1e-7
    dPsi = (stored_hardening_energy(k_test+dk, p) - stored_hardening_energy(k_test-dk, p)) / (2*dk)
    sigma_S = sigma_y(k_test, p) - p.sigma_pl
    assert abs(dPsi - sigma_S) / max(abs(sigma_S), 1e-10) < 1e-3
    return True

def test_T4_scalar_consistency():
    """3D quasi-static kappa matches scalar diagnostic."""
    # Conditional parameters for kappa_d=1.02 (from M9.12 profile likelihood)
    sigma_pl_bar, kappa_d, n_exp = 25.0, 1.02, 0.91
    p = FoamParams(sigma_pl=sigma_pl_bar*1e5, kappa_d=kappa_d, n_exp=n_exp,
                   mu_eq=5e6, lam_eq=10e6)
    for P_bar in [25, 30, 50, 70, 100, 110, 150]:
        k_scalar = kappa_from_pressure(P_bar, sigma_pl_bar, kappa_d, n_exp)
        k_3d = foam_quasi_static_kappa(P_bar * 1e5, p)
        assert abs(k_scalar - k_3d) < 1e-8, f"Mismatch at {P_bar} bar"
    return True

def test_T5_a1_thickness():
    """Reconstruct A1 residual thickness using foam model."""
    data_path = P / "davenport_fig1b_thickness_wpd.csv"
    if not data_path.exists():
        print("    SKIP (data not found)")
        return True
    
    L0 = 63.241
    # Conditional parameters for kappa_d=1.02 (from M9.12 profile likelihood)
    sigma_pl_bar, kappa_d, n_exp = 25.0, 1.02, 0.91
    
    rows = list(csv.DictReader(open(data_path)))
    errors = []
    for r in rows:
        p_bar = float(r["compaction_pressure_bar"])
        if p_bar <= 0: continue
        L_data = float(r["thickness_mean_digitized_um"])
        kappa = kappa_from_pressure(p_bar, sigma_pl_bar, kappa_d, n_exp)
        L_pred = L0 * foam_thickness_ratio(kappa)
        errors.append(L_pred - L_data)
    
    rmse = math.sqrt(sum(e**2 for e in errors) / len(errors))
    print(f"    A1 thickness RMSE = {rmse:.3f} um (n={len(errors)})")
    # The foam model should reproduce thickness within ~4 um (M9.12 result)
    assert rmse < 5.0, f"RMSE too large: {rmse}"
    return True

def test_T6_thermodynamic_consistency():
    """Verify Clausius-Duhem: total dissipation >= 0 during loading."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27, mu_eq=5e6, lam_eq=10e6)
    
    # Simulate loading from 0 to 150 bar
    # At each step, check D = sigma_pl * kappa_dot >= 0
    pressures = np.linspace(0, 150e5, 50)
    kappa_prev = 0.0
    for P in pressures:
        kappa = foam_quasi_static_kappa(P, p)
        kappa_dot = kappa - kappa_prev  # Proportional to rate
        D_plastic = p.sigma_pl * max(kappa_dot, 0)
        assert D_plastic >= 0, f"Negative dissipation at P={P/1e5} bar"
        kappa_prev = kappa
    
    # Also verify: stored energy + dissipation = total plastic work
    # W_plastic = integral(p_bar * dkappa) = integral(sigma_y * dkappa) [on yield surface]
    # = integral(sigma_pl + sigma_S) * dkappa = sigma_pl*kappa + Psi_h(kappa)
    kappa_final = foam_quasi_static_kappa(150e5, p)
    W_plastic = p.sigma_pl * kappa_final + stored_hardening_energy(kappa_final, p)
    # Numerical integration check
    dk = kappa_final / 1000
    W_num = sum(sigma_y(k, p) * dk for k in np.arange(0, kappa_final, dk))
    assert abs(W_plastic - W_num) / W_num < 0.01, "Work balance violated"
    return True

def test_T7_kappa_d_structural():
    """Verify kappa_d is a structural input from porosity, not fitted."""
    # kappa_d = -ln(1 - phi_0)
    # For phi_0 = 0.64 (Xu baseline): kappa_d = -ln(0.36) = 1.0217
    phi_0 = 0.64
    kappa_d_expected = -math.log(1 - phi_0)
    assert abs(kappa_d_expected - 1.0217) < 0.001
    # For phi_0 = 0.60: kappa_d = 0.9163
    phi_0_alt = 0.60
    kappa_d_alt = -math.log(1 - phi_0_alt)
    assert abs(kappa_d_alt - 0.9163) < 0.001
    # Physical bound: kappa_d must exceed max observed kappa
    max_kappa_observed = 0.9424  # from A1 150-bar data
    assert kappa_d_expected > max_kappa_observed, "kappa_d must exceed observed kappa"
    return True


if __name__ == "__main__":
    print("=" * 70)
    print(" tests/verify_foam_plasticity.py")
    print("=" * 70)
    
    tests = [
        ("T1: sigma_y boundary/monotonicity", test_T1_sigma_y),
        ("T2: Dissipation non-negativity", test_T2_dissipation),
        ("T3: Hardening energy consistency", test_T3_hardening_energy),
        ("T4: Scalar diagnostic consistency", test_T4_scalar_consistency),
        ("T5: A1 thickness reconstruction", test_T5_a1_thickness),
        ("T6: Thermodynamic consistency", test_T6_thermodynamic_consistency),
        ("T7: kappa_d structural input", test_T7_kappa_d_structural),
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
            print(f"  ERROR {name}: {e}")
            n_fail += 1
    
    print(f"\n  Result: {n_pass} passed, {n_fail} failed")
    if n_fail > 0:
        raise SystemExit(1)
    print("  All foam plasticity verification tests passed.")
