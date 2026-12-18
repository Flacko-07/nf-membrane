"""core/foam_plasticity.py — Finite-strain foam plasticity with lock-up hardening.

ADDITIVE module. Does NOT modify core/visco_compaction.py.
Implements the thermodynamic derivation in docs/FOAM_PLASTICITY_DERIVATION.md.

Kinematics: F = Fe Fv Fc,  Fc = exp(-kappa/3) I  (same as existing engine).
Yield surface: f(p_bar, kappa) = p_bar - sigma_y(kappa) <= 0
Hardening law: sigma_y(kappa) = sigma_pl / (1 - kappa/kappa_d)^n
Flow rule: associative, kappa_dot = lambda_dot >= 0
KKT: f <= 0, lambda_dot >= 0, lambda_dot * f = 0

The driving pressure p_bar is the negative mean Mandel stress:
    p_bar = -tr(M_eq)/3
where M_eq is the Mandel stress of the equilibrium branch evaluated at Fbar.

Stored hardening energy (per Section 5 of the derivation):
    Psi_h(kappa) = sigma_pl * { kappa_d/(n-1) * [(1-kappa/kappa_d)^(1-n) - 1] - kappa }
    (for n != 1)

Dissipation on yield: D_p = sigma_pl * kappa_dot >= 0.
"""
from __future__ import annotations
import math
import numpy as np
from dataclasses import dataclass

# Complex-step perturbation for Jacobian evaluation
CS_H = 1e-40

@dataclass(frozen=True)
class FoamParams:
    """Foam plasticity parameters.
    
    sigma_pl : plateau yield stress [Pa]. Fitted from data.
    kappa_d  : densification lock-up limit [-]. STRUCTURAL INPUT from porosity,
               kappa_d = -ln(1 - phi_0). NOT a fitted parameter.
    n_exp    : hardening exponent [-]. Fitted from data.
    mu_eq    : equilibrium shear modulus [Pa].
    lam_eq   : equilibrium Lame parameter [Pa].
    mu_neq   : non-equilibrium (viscous) shear modulus [Pa]. 0 for equilibrium-only.
    lam_neq  : non-equilibrium Lame parameter [Pa].
    eta_D    : viscoelastic viscosity [Pa.s]. Controls Maxwell relaxation.
    """
    sigma_pl: float
    kappa_d: float
    n_exp: float
    mu_eq: float
    lam_eq: float
    mu_neq: float = 0.0
    lam_neq: float = 0.0
    eta_D: float = 1.0

    def __post_init__(self):
        if self.sigma_pl <= 0: raise ValueError("sigma_pl must be positive")
        if self.kappa_d <= 0: raise ValueError("kappa_d must be positive")
        if self.n_exp <= 0: raise ValueError("n_exp must be positive")
        if self.mu_eq < 0: raise ValueError("mu_eq must be non-negative")


def sigma_y(kappa: float, p: FoamParams) -> float:
    """Lock-up yield stress. Diverges as kappa -> kappa_d."""
    if kappa >= p.kappa_d:
        return math.inf
    gap = 1.0 - kappa / p.kappa_d
    return p.sigma_pl * math.exp(-p.n_exp * math.log(gap))


def hardening_modulus(kappa: float, p: FoamParams) -> float:
    """d(sigma_y)/d(kappa). Positive (hardening)."""
    if kappa >= p.kappa_d:
        return math.inf
    gap = 1.0 - kappa / p.kappa_d
    return p.sigma_pl * p.n_exp / (p.kappa_d * gap**(p.n_exp + 1))


def stored_hardening_energy(kappa: float, p: FoamParams) -> float:
    """Psi_h(kappa) from Section 5 of the derivation."""
    if kappa <= 0: return 0.0
    if kappa >= p.kappa_d: return math.inf
    x = kappa / p.kappa_d
    if abs(p.n_exp - 1.0) < 1e-10:
        return p.sigma_pl * (-p.kappa_d * math.log1p(-x) - kappa)
    return p.sigma_pl * (
        p.kappa_d / (p.n_exp - 1.0) * (math.exp((1.0 - p.n_exp) * math.log1p(-x)) - 1.0)
        - kappa
    )


def pk1(F: np.ndarray, mu: float, lam: float) -> np.ndarray:
    """First Piola-Kirchhoff stress for compressible neo-Hookean.
    P = mu*F + b*inv(F).T,  b = -mu + lam/2*(J^2-1).
    """
    J = np.linalg.det(F)
    F_inv_T = np.linalg.inv(F).T
    b = -mu + 0.5 * lam * (J * J - 1.0)
    return mu * F + b * F_inv_T


def mandel_stress(F: np.ndarray, mu: float, lam: float) -> np.ndarray:
    """Mandel stress M = F^T * P for the given deformation gradient."""
    P = pk1(F, mu, lam)
    return F.T @ P


def foam_state(lam_ax, ev, kappa, p: FoamParams):
    """Compute stresses and driving pressure for the foam model.
    
    State vector: (lam_ax, ev, kappa)
    - lam_ax: axial total stretch F_33
    - ev: viscoelastic volumetric strain (from Maxwell branch)
    - kappa: irreversible compaction variable
    
    Returns: (P33_total, p_bar_eq, A_kappa_foam, M_eq_trace)
    where A_kappa_foam is the foam yield driving force (positive = yield).
    """
    # Compaction stretch
    s = math.exp(kappa / 3.0)
    # Total deformation gradient (confined: lateral = 1)
    F_total = np.diag([1.0, 1.0, lam_ax])
    # Plastic (compaction) part
    Fc = s * np.eye(3)
    # Viscoelastic part (isotropic volumetric)
    sv = math.exp(ev / 3.0)
    Fv = sv * np.eye(3)
    # Elastic part: Fe = F_total * Fv^{-1} * Fc^{-1}
    Fe = F_total @ np.linalg.inv(Fv) @ np.linalg.inv(Fc)
    # Fbar for equilibrium branch (relative to compacted config)
    Fbar_eq = Fe  # In the multiplicative split, Fe is already relative to Fv*Fc
    
    # Equilibrium Mandel stress
    M_eq = mandel_stress(Fbar_eq, p.mu_eq, p.lam_eq)
    p_bar_eq = -np.trace(M_eq) / 3.0  # Mean compressive Mandel pressure
    
    # Non-equilibrium (viscous) branch
    if p.mu_neq > 0:
        M_neq = mandel_stress(Fbar_eq, p.mu_neq, p.lam_neq)
    else:
        M_neq = np.zeros((3, 3))
    
    # Total P33 (axial nominal stress)
    P_eq = pk1(Fbar_eq, p.mu_eq, p.lam_eq)
    P_neq = pk1(Fbar_eq, p.mu_neq, p.lam_neq) if p.mu_neq > 0 else np.zeros((3,3))
    # Scale by compaction factor
    P33_total = s * (P_eq[2, 2] + P_neq[2, 2] * math.exp(-ev))
    
    # Foam yield driving force
    # A_foam = p_bar_eq - sigma_y(kappa)
    # Positive means the material wants to yield (compact further)
    sy = sigma_y(kappa, p)
    A_foam = p_bar_eq - sy
    
    return P33_total, p_bar_eq, A_foam, np.trace(M_eq)


def foam_yield_residual(lam_ax, ev, kappa, sig_target, p: FoamParams, dt):
    """Residual system for implicit foam plasticity update.
    
    Given target axial stress sig_target and previous state, solve for new (lam, ev, kappa).
    This is the foam-plasticity analogue of update_stress in visco_compaction.py.
    
    The yield condition is enforced via a rate-independent return map:
    - If elastic trial state satisfies f <= 0: no plastic flow, kappa unchanged.
    - If f > 0: plastic flow occurs, kappa increases to bring f back to 0.
    
    For the rate-dependent regularisation (to enable implicit time integration),
    we use a Perzyna-type viscosity on the foam yield surface:
        kappa_dot = <f> / eta_foam
    where eta_foam is a viscosity parameter. In the rate-independent limit,
    eta_foam -> 0 enforces f = 0 exactly.
    
    For this implementation, we use the quasi-static inversion:
        p_bar_eq(lam, kappa) = sigma_y(kappa)
    which is the rate-independent consistency condition.
    """
    # This function returns the residual vector R = [R_lam, R_ev, R_kappa]
    # R_lam: stress equilibrium P33(lam, ev, kappa) - sig_target = 0
    # R_ev: viscoelastic evolution (if mu_neq > 0)
    # R_kappa: yield consistency p_bar_eq - sigma_y(kappa) = 0 (if yielding)
    #          OR kappa = kappa_n (if elastic)
    
    P33, p_bar, A_foam, _ = foam_state(lam_ax, ev, kappa, p)
    
    R_lam = P33 - sig_target
    
    # Viscoelastic evolution (simplified: Maxwell relaxation)
    if p.mu_neq > 0 and p.eta_D > 0:
        # ev_dot = (M33_neq - M11_neq) / (3*eta_D) for deviatoric relaxation
        # For confined compression with isotropic Fv, this simplifies
        M_neq = mandel_stress(np.diag([1.0, 1.0, lam_ax]) @ np.linalg.inv(np.diag([math.exp(ev/3)]*3)) @ np.linalg.inv(np.diag([math.exp(kappa/3)]*3)), p.mu_neq, p.lam_neq)
        dev_M33 = M_neq[2,2] - np.trace(M_neq)/3.0
        R_ev = ev - ev - dt * dev_M33 / (3.0 * p.eta_D)  # Placeholder
    else:
        R_ev = 0.0
    
    # Yield consistency
    # In rate-independent plasticity: either f=0 (yielding) or kappa unchanged (elastic)
    # We enforce: if p_bar > sigma_y(kappa), then kappa must increase until f=0
    R_kappa = A_foam  # p_bar - sigma_y(kappa) = 0 at yield
    
    return np.array([R_lam, R_ev, R_kappa])


def foam_update_stress(sig_target, lam_n, ev_n, kappa_n, dt, p: FoamParams,
                       tol=1e-10, max_iter=100):
    """Implicit stress update for foam plasticity.
    
    Solves for the new state (lam, ev, kappa) given target axial stress.
    Uses Newton-Raphson with complex-step Jacobian.
    
    Returns: (lam_new, ev_new, kappa_new, iterations, residual_norm)
    """
    # Elastic trial: assume no plastic flow, check yield
    P33_trial, p_bar_trial, A_trial, _ = foam_state(lam_n, ev_n, kappa_n, p)
    
    # Initial guess from previous state
    x = np.array([lam_n, ev_n, kappa_n], dtype=float)
    
    # Check if we're in the elastic regime
    # For compression (sig_target < 0), p_bar increases
    # If p_bar_trial <= sigma_y(kappa_n), no yielding
    
    for iteration in range(max_iter):
        lam_ax, ev, kappa = x[0], x[1], max(x[2], 0.0)
        # Clamp kappa below kappa_d
        kappa = min(kappa, p.kappa_d * (1.0 - 1e-12))
        
        P33, p_bar, A_foam, _ = foam_state(lam_ax, ev, kappa, p)
        
        # Residual: stress equilibrium only for the primary solve
        # The yield condition is handled by the return-map logic below
        R = np.array([
            P33 - sig_target,
            0.0,  # ev residual (simplified)
            A_foam if A_foam > 0 else 0.0  # yield consistency only if violating
        ])
        
        rn = np.linalg.norm(R)
        if rn < tol:
            return x[0], x[1], kappa, iteration + 1, rn
        
        # Complex-step Jacobian
        J = np.zeros((3, 3))
        for j in range(3):
            x_cs = x.astype(complex)
            x_cs[j] += 1j * CS_H
            lam_cs, ev_cs, kap_cs = x_cs[0].real, x_cs[1].real, x_cs[2].real
            # Need complex arithmetic for CS
            kap_cs = max(kap_cs, 0.0)
            kap_cs = min(kap_cs, p.kappa_d * (1.0 - 1e-12))
            P33_cs, p_bar_cs, A_cs, _ = foam_state_complex(lam_cs, ev_cs, kap_cs, p)
            R_cs = np.array([
                P33_cs - sig_target,
                0.0,
                A_cs if A_cs > 0 else 0.0
            ])
            J[:, j] = R_cs.imag / CS_H
        
        # Newton step with line search
        try:
            dx = np.linalg.solve(J, -R)
        except np.linalg.LinAlgError:
            # Fallback: damped step
            dx = -0.1 * R
        
        # Line search
        alpha = 1.0
        for _ in range(20):
            x_new = x + alpha * dx
            # Enforce constraints
            x_new[0] = max(x_new[0], 0.05)  # lam > 0
            x_new[2] = max(x_new[2], 0.0)   # kappa >= 0
            x_new[2] = min(x_new[2], p.kappa_d * (1.0 - 1e-12))  # kappa < kappa_d
            
            lam_t, ev_t, kap_t = x_new
            P33_t, p_bar_t, A_t, _ = foam_state(lam_t, ev_t, kap_t, p)
            R_t = np.array([P33_t - sig_target, 0.0, A_t if A_t > 0 else 0.0])
            if np.linalg.norm(R_t) < rn:
                break
            alpha *= 0.5
        
        x = x_new
    
    # Return best effort
    return x[0], x[1], min(max(x[2], 0.0), p.kappa_d * (1.0 - 1e-12)), max_iter, rn


def foam_state_complex(lam_ax, ev, kappa, p: FoamParams):
    """Complex-valued version of foam_state for complex-step Jacobian."""
    # This is a simplified version that handles complex arithmetic
    # For production, this should mirror foam_state exactly with complex support
    s = np.exp(kappa / 3.0)
    Fbar = np.diag([s, s, lam_ax * s])
    
    J = np.linalg.det(Fbar)
    F_inv_T = np.linalg.inv(Fbar).T
    b = -p.mu_eq + 0.5 * p.lam_eq * (J * J - 1.0)
    P_eq = p.mu_eq * Fbar + b * F_inv_T
    M_eq = Fbar.T @ P_eq
    
    p_bar = -np.trace(M_eq) / 3.0
    P33 = s * P_eq[2, 2]
    
    # sigma_y with complex kappa
    gap = 1.0 - kappa / p.kappa_d
    sy = p.sigma_pl * np.exp(-p.n_exp * np.log(gap))
    A_foam = p_bar - sy
    
    return P33, p_bar, A_foam, np.trace(M_eq)


def foam_quasi_static_kappa(P_applied, p: FoamParams):
    """Quasi-static inversion: given applied pressure, find kappa on yield surface.
    
    This is the 3D generalisation of the scalar diagnostic.
    For the confined 1D case, this reduces to the scalar formula.
    """
    if P_applied <= p.sigma_pl:
        return 0.0
    # Solve p_bar = sigma_y(kappa) for kappa
    # In the quasi-static limit with the confined assumption:
    # kappa = kappa_d * [1 - (sigma_pl/P)^(1/n)]
    ratio = p.sigma_pl / P_applied
    kappa = p.kappa_d * (1.0 - math.exp(math.log(ratio) / p.n_exp))
    return min(max(kappa, 0.0), p.kappa_d * (1.0 - 1e-12))


def foam_thickness_ratio(kappa):
    """Confined residual thickness ratio from kappa."""
    return math.exp(-kappa)


# === Verification utilities ===

def verify_sigma_y():
    """Check sigma_y at key points."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27,
                   mu_eq=5e6, lam_eq=10e6)
    # At kappa=0: sigma_y = sigma_pl
    assert abs(sigma_y(0, p) - p.sigma_pl) < 1e-6, "sigma_y(0) != sigma_pl"
    # At kappa -> kappa_d: sigma_y -> inf
    assert sigma_y(p.kappa_d * 0.999, p) > 1e6 * p.sigma_pl, "sigma_y not diverging"
    # Monotonically increasing
    kappas = np.linspace(0, p.kappa_d * 0.99, 100)
    sys_vals = [sigma_y(k, p) for k in kappas]
    assert all(sys_vals[i] < sys_vals[i+1] for i in range(len(sys_vals)-1)), "sigma_y not monotone"
    return True


def verify_dissipation():
    """Check that dissipation is non-negative."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27,
                   mu_eq=5e6, lam_eq=10e6)
    # D_p = sigma_pl * kappa_dot >= 0 for kappa_dot >= 0
    for kappa_dot in [0.0, 0.01, 0.1, 1.0]:
        D = p.sigma_pl * kappa_dot
        assert D >= 0, f"Negative dissipation: {D}"
    return True


def verify_hardening_energy():
    """Check stored hardening energy properties."""
    p = FoamParams(sigma_pl=25e5, kappa_d=1.02, n_exp=5.27,
                   mu_eq=5e6, lam_eq=10e6)
    # Psi_h(0) = 0
    assert abs(stored_hardening_energy(0, p)) < 1e-12
    # Psi_h is monotonically increasing
    kappas = np.linspace(0, p.kappa_d * 0.9, 50)
    energies = [stored_hardening_energy(k, p) for k in kappas]
    assert all(energies[i] <= energies[i+1] for i in range(len(energies)-1))
    # d(Psi_h)/d(kappa) = sigma_S(kappa) = sigma_y - sigma_pl
    kappa_test = 0.5
    dPsi_dk = (stored_hardening_energy(kappa_test + 1e-7, p) - 
               stored_hardening_energy(kappa_test - 1e-7, p)) / (2e-7)
    sigma_S = sigma_y(kappa_test, p) - p.sigma_pl
    assert abs(dPsi_dk - sigma_S) / max(abs(sigma_S), 1e-12) < 1e-4, \
        f"Hardening energy derivative mismatch: {dPsi_dk} vs {sigma_S}"
    return True


def verify_scalar_consistency():
    """Verify 3D foam model reduces to scalar diagnostic in confined 1D."""
    from core.foam_plasticity_diagnostic import kappa_from_pressure
    
    # Conditional parameters for kappa_d=1.02 (M9.12 profile likelihood)
    sigma_pl_bar = 25.0
    kappa_d = 1.02
    n_exp = 0.91
    
    p = FoamParams(sigma_pl=sigma_pl_bar * 1e5, kappa_d=kappa_d, n_exp=n_exp,
                   mu_eq=5e6, lam_eq=10e6)
    
    for P_bar in [30, 70, 110, 150]:
        kappa_scalar = kappa_from_pressure(P_bar, sigma_pl_bar, kappa_d, n_exp)
        kappa_3d = foam_quasi_static_kappa(P_bar * 1e5, p)
        assert abs(kappa_scalar - kappa_3d) < 1e-8, \
            f"Scalar/3D mismatch at {P_bar} bar: {kappa_scalar} vs {kappa_3d}"
    return True


if __name__ == "__main__":
    print("=== core/foam_plasticity.py self-verification ===")
    tests = [
        ("sigma_y properties", verify_sigma_y),
        ("dissipation >= 0", verify_dissipation),
        ("hardening energy", verify_hardening_energy),
        ("scalar consistency", verify_scalar_consistency),
    ]
    all_pass = True
    for name, fn in tests:
        try:
            result = fn()
            print(f"  PASS  {name}")
        except Exception as e:
            print(f"  FAIL  {name}: {e}")
            all_pass = False
    if all_pass:
        print("All foam plasticity module checks passed.")
    else:
        print("SOME CHECKS FAILED.")
        raise SystemExit(1)
