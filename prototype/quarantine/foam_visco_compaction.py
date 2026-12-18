"""core/foam_visco_compaction.py — Finite-strain foam-visco-compaction engine.

ADDITIVE module. Does NOT modify core/visco_compaction.py.
Replaces the Perzyna linear-hardening compaction law with the foam yield-surface
model from docs/FOAM_PLASTICITY_DERIVATION.md, while retaining the same:
  - Multiplicative kinematics: F = Fe Fv Fc, Fc = exp(-kappa/3) I
  - Compressible neo-Hookean equilibrium branch
  - Maxwell viscoelastic branch
  - Confined 1D stress-update interface

Key difference from core/visco_compaction.py:
  Perzyna:  kappa_dot = (1 - kappa/kmax) * <A_kappa> / eta_k
            A_kappa = -tr(M)/3 - H_c * kappa          (linear hardening + hard cap)
  Foam:     kappa_dot = <p_bar - sigma_y(kappa)> / eta_foam
            sigma_y = sigma_pl / (1 - kappa/kappa_d)^n (smooth lock-up, no hard cap)

Thermodynamic structure (per FOAM_PLASTICITY_DERIVATION.md):
  Psi = Psi_e(Fe) + Psi_v(xi_v) + Psi_h(kappa)
  D_p = sigma_pl * kappa_dot >= 0  (on yield surface)
  kappa_d is a STRUCTURAL INPUT from porosity: kappa_d = -ln(1 - phi_0).
"""
from __future__ import annotations
import math
import numpy as np
from dataclasses import dataclass

# Complex-step perturbation for Jacobian evaluation (matches existing engine)
CS_H = 1e-40


@dataclass(frozen=True)
class FoamViscoParams:
    """Parameters for the foam-visco-compaction model.

    Equilibrium elastic:
        mu_eq, lam_eq : Lame parameters [Pa]
    Viscoelastic (Maxwell branch):
        mu_neq, lam_neq : non-equilibrium Lame parameters [Pa]
        eta_D : viscoelastic viscosity [Pa.s]
    Foam plasticity (replaces Perzyna H_c/eta_k/kmax):
        sigma_pl : plateau yield stress [Pa] (fitted)
        kappa_d  : densification lock-up limit [-] (STRUCTURAL: -ln(1-phi_0))
        n_exp    : hardening exponent [-] (fitted)
        eta_foam : foam viscosity [Pa.s] (rate regularisation; small = quasi-static)
    """
    mu_eq: float
    lam_eq: float
    mu_neq: float = 0.0
    lam_neq: float = 0.0
    eta_D: float = 1.0
    sigma_pl: float = 25e5      # 25 bar default
    kappa_d: float = 1.02       # from phi_0 = 0.64
    n_exp: float = 0.91
    eta_foam: float = 1e4       # Pa.s; small for quasi-static

    def __post_init__(self):
        if self.sigma_pl <= 0: raise ValueError("sigma_pl must be positive")
        if self.kappa_d <= 0: raise ValueError("kappa_d must be positive")
        if self.n_exp <= 0: raise ValueError("n_exp must be positive")
        if self.eta_foam <= 0: raise ValueError("eta_foam must be positive")


def sigma_y(kappa: float, p: FoamViscoParams) -> float:
    """Foam lock-up yield stress. Diverges smoothly as kappa -> kappa_d."""
    if kappa >= p.kappa_d:
        return math.inf
    gap = 1.0 - kappa / p.kappa_d
    return p.sigma_pl * math.exp(-p.n_exp * math.log(gap))


def dsigma_y_dkappa(kappa: float, p: FoamViscoParams) -> float:
    """d(sigma_y)/d(kappa). Positive hardening modulus."""
    if kappa >= p.kappa_d:
        return math.inf
    gap = 1.0 - kappa / p.kappa_d
    return p.sigma_pl * p.n_exp / (p.kappa_d * gap ** (p.n_exp + 1))


def pk1(F, mu, lam):
    """First Piola-Kirchhoff for compressible neo-Hookean."""
    J = np.linalg.det(F)
    F_inv_T = np.linalg.inv(F).T
    b = -mu + 0.5 * lam * (J * J - 1.0)
    return mu * F + b * F_inv_T


def _state(lam, ev, kappa, p: FoamViscoParams):
    """Compute all stress measures for the given state.

    Returns: (P33_total, M_eq_trace, M_neq_trace, p_bar_total, sigma_y_val)
    where p_bar_total = -(tr(M_eq) + tr(M_neq))/3 is the foam driving pressure.
    """
    s = math.exp(kappa / 3.0)
    sv = math.exp(ev / 3.0)
    # Fbar for equilibrium branch (relative to compacted + viscoelastic config)
    Fbar = np.diag([s / sv, s / sv, lam * s / sv])
    # Equilibrium stress
    P_eq = pk1(Fbar, p.mu_eq, p.lam_eq)
    M_eq = Fbar.T @ P_eq
    # Non-equilibrium stress (viscous branch sees Fbar_v = diag(sv, sv, sv)^{-1} Fbar)
    if p.mu_neq > 0:
        Fbar_v = np.diag([1.0 / sv, 1.0 / sv, lam * s / (sv * sv)])
        # Actually: Fe_v = F * Fc^{-1} * Fv^{-1} for the viscous branch
        # Simplified: the viscous branch sees the elastic stretch relative to Fv
        Fv_bar = np.diag([s, s, lam * s]) @ np.diag([1/sv, 1/sv, 1/sv])
        P_neq = pk1(Fv_bar, p.mu_neq, p.lam_neq)
        M_neq = Fv_bar.T @ P_neq
    else:
        M_neq = np.zeros((3, 3))
        P_neq = np.zeros((3, 3))

    # Total axial nominal stress (scaled by compaction factor)
    P33 = s * (P_eq[2, 2] + P_neq[2, 2] * math.exp(-ev))

    # Foam driving pressure (mean Mandel, both branches)
    p_bar = -(np.trace(M_eq) + np.trace(M_neq)) / 3.0
    sy = sigma_y(kappa, p)

    return P33, np.trace(M_eq), np.trace(M_neq), p_bar, sy


def _foam_kappa_rate(p_bar, kappa, p: FoamViscoParams):
    """Rate-dependent foam flow rule (Perzyna regularisation of yield surface).
    kappa_dot = <p_bar - sigma_y(kappa)> / eta_foam
    """
    f = p_bar - sigma_y(kappa, p)
    if f <= 0:
        return 0.0
    return f / p.eta_foam


def _visco_rate(M_neq_trace_diag, p: FoamViscoParams):
    """Maxwell viscoelastic evolution rate for ev.
    ev_dot = (M33_neq - M11_neq) / (3 * eta_D)  [deviatoric relaxation]
    For confined 1D with isotropic Fv, this simplifies.
    """
    if p.mu_neq <= 0 or p.eta_D <= 0:
        return 0.0
    # In confined compression, the deviatoric Mandel stress of the neq branch
    # drives volumetric-viscoelastic relaxation
    # Simplified: use the axial-lateral difference
    return M_neq_trace_diag / (3.0 * p.eta_D)


def update_stress_foam(sig_target, lam_n, ev_n, kappa_n, dt, p: FoamViscoParams,
                       tol=1e-12, max_iter=80):
    """Implicit stress update for the foam-visco-compaction model.

    Solves for (lam, ev, kappa) at the new time step given target axial stress.
    Uses Newton-Raphson with complex-step Jacobian.

    The foam yield surface is enforced via the rate-dependent regularisation:
        kappa_{n+1} = kappa_n + dt * <p_bar - sigma_y(kappa_{n+1})> / eta_foam

    In the quasi-static limit (eta_foam small, dt large), this enforces
    p_bar = sigma_y(kappa) on the yield surface.

    Returns: (lam_new, ev_new, kappa_new, iterations, residual_norm)
    """
    def residual(x):
        lam, ev, kappa = x[0], x[1], max(x[2], 0.0)
        kappa = min(kappa, p.kappa_d * (1.0 - 1e-12))

        P33, trM_eq, trM_neq, p_bar, sy = _state(lam, ev, kappa, p)

        # R1: stress equilibrium
        R1 = P33 - sig_target

        # R2: viscoelastic evolution (implicit Euler)
        if p.mu_neq > 0 and p.eta_D > 0:
            # Simplified: ev relaxes toward equilibrium
            # ev_dot = -(ev - ev_eq) / tau_D where tau_D = eta_D / mu_neq
            # For confined compression, ev_eq ~ 0 at long times
            tau_D = p.eta_D / max(p.mu_neq, 1e-30)
            R2 = ev - ev_n + dt * ev / max(tau_D, 1e-30)
        else:
            R2 = ev - ev_n  # No viscous evolution

        # R3: foam plasticity evolution (implicit Euler)
        f_yield = p_bar - sy
        kappa_rate = max(f_yield, 0.0) / p.eta_foam
        R3 = kappa - kappa_n - dt * kappa_rate

        return np.array([R1, R2, R3])

    def jacobian_cs(x):
        """Complex-step Jacobian."""
        J = np.zeros((3, 3))
        for j in range(3):
            x_cs = x.astype(complex)
            x_cs[j] += 1j * CS_H
            # Evaluate residual with complex perturbation
            lam_c, ev_c, kap_c = x_cs[0], x_cs[1], x_cs[2]
            kap_c = max(kap_c.real, 0.0) + 1j * kap_c.imag if isinstance(kap_c, complex) else max(kap_c, 0.0)
            # Simplified: use real part for clamping, keep imaginary for derivative
            kap_real = max(x_cs[2].real, 0.0)
            kap_real = min(kap_real, p.kappa_d * (1.0 - 1e-12))
            x_eval = np.array([x_cs[0], x_cs[1], kap_real + 1j * (x_cs[2].imag if isinstance(x_cs[2], complex) else 0.0)])

            # Compute residual with complex arithmetic
            lam_v, ev_v, kap_v = x_eval[0], x_eval[1], x_eval[2]
            s_v = np.exp(kap_v / 3.0)
            sv_v = np.exp(ev_v / 3.0)
            Fbar_v = np.diag([s_v / sv_v, s_v / sv_v, lam_v * s_v / sv_v])
            J_det = np.linalg.det(Fbar_v)
            F_inv_T_v = np.linalg.inv(Fbar_v).T
            b_v = -p.mu_eq + 0.5 * p.lam_eq * (J_det * J_det - 1.0)
            P_eq_v = p.mu_eq * Fbar_v + b_v * F_inv_T_v
            M_eq_v = Fbar_v.T @ P_eq_v
            P33_v = s_v * P_eq_v[2, 2]
            p_bar_v = -np.trace(M_eq_v) / 3.0

            # sigma_y with complex kappa
            gap_v = 1.0 - kap_v / p.kappa_d
            sy_v = p.sigma_pl * np.exp(-p.n_exp * np.log(gap_v))

            f_yield_v = p_bar_v - sy_v
            # Macaulay bracket (complex-safe approximation)
            kappa_rate_v = f_yield_v / p.eta_foam if f_yield_v.real > 0 else 0.0 + 0j

            R1_v = P33_v - sig_target
            if p.mu_neq > 0 and p.eta_D > 0:
                tau_D = p.eta_D / max(p.mu_neq, 1e-30)
                R2_v = ev_v - ev_n + dt * ev_v / max(tau_D, 1e-30)
            else:
                R2_v = ev_v - ev_n
            R3_v = kap_v - kappa_n - dt * kappa_rate_v

            J[:, j] = np.array([R1_v.imag, R2_v.imag, R3_v.imag]) / CS_H
        return J

    # Initial guess
    x = np.array([lam_n, ev_n, kappa_n], dtype=float)

    for iteration in range(max_iter):
        R = residual(x)
        rn = np.linalg.norm(R)
        if rn < tol:
            kappa_final = min(max(x[2], 0.0), p.kappa_d * (1.0 - 1e-12))
            return x[0], x[1], kappa_final, iteration + 1, rn

        J = jacobian_cs(x)

        try:
            dx = np.linalg.solve(J, -R)
        except np.linalg.LinAlgError:
            # Damped fallback
            dx = -0.01 * R

        # Line search
        alpha = 1.0
        for _ in range(30):
            x_trial = x + alpha * dx
            x_trial[0] = max(x_trial[0], 0.05)
            x_trial[2] = max(x_trial[2], 0.0)
            x_trial[2] = min(x_trial[2], p.kappa_d * (1.0 - 1e-12))
            R_trial = residual(x_trial)
            if np.linalg.norm(R_trial) < rn:
                break
            alpha *= 0.5
        x = x_trial

    kappa_final = min(max(x[2], 0.0), p.kappa_d * (1.0 - 1e-12))
    return x[0], x[1], kappa_final, max_iter, np.linalg.norm(residual(x))


def foam_loading_curve(pressures_bar, p: FoamViscoParams, L0=63.241e-6,
                       hold_time=3600.0, n_steps=100):
    """Simulate a full loading curve (pressure ramp + hold) using the foam engine.

    For each target pressure, ramp from previous pressure and hold.
    Returns arrays of (pressure, thickness_um, kappa) at each point.

    This is the engine-level replacement for the scalar diagnostic.
    """
    dt = hold_time / n_steps
    lam, ev, kappa = 1.0, 0.0, 0.0
    results = [(0.0, L0 * 1e6, 0.0)]  # pristine state

    for P_bar in pressures_bar:
        sig = -P_bar * 1e5  # Pa (compression negative)
        # Ramp: apply stress in small increments
        n_ramp = max(1, int(abs(P_bar) / 10))  # ~10 bar per ramp step
        for i in range(n_ramp):
            sig_step = sig * (i + 1) / n_ramp
            lam, ev, kappa, iters, rn = update_stress_foam(
                sig_step, lam, ev, kappa, dt / n_ramp, p
            )
        # Hold at target pressure
        for _ in range(n_steps):
            lam, ev, kappa, iters, rn = update_stress_foam(
                sig, lam, ev, kappa, dt, p
            )
        thickness_um = L0 * lam * 1e6
        results.append((P_bar, thickness_um, kappa))

    return results


def foam_unload_recover(pressures_bar, p: FoamViscoParams, L0=63.241e-6,
                        hold_time=3600.0, recovery_time=3600.0, n_steps=100):
    """Simulate load -> hold -> unload -> recover for each pressure.

    Returns loaded and residual thickness at each pressure.
    This addresses the M9.13 state-consistency requirement.
    """
    dt = hold_time / n_steps
    dt_rec = recovery_time / n_steps
    results = []

    for P_bar in pressures_bar:
        # Load
        lam, ev, kappa = 1.0, 0.0, 0.0
        sig = -P_bar * 1e5
        n_ramp = max(1, int(abs(P_bar) / 10))
        for i in range(n_ramp):
            sig_step = sig * (i + 1) / n_ramp
            lam, ev, kappa, _, _ = update_stress_foam(sig_step, lam, ev, kappa, dt/n_ramp, p)
        for _ in range(n_steps):
            lam, ev, kappa, _, _ = update_stress_foam(sig, lam, ev, kappa, dt, p)
        loaded_thickness = L0 * lam * 1e6

        # Unload and recover
        for _ in range(n_steps):
            lam, ev, kappa, _, _ = update_stress_foam(0.0, lam, ev, kappa, dt_rec, p)
        residual_thickness = L0 * lam * 1e6

        results.append({
            'pressure_bar': P_bar,
            'loaded_thickness_um': loaded_thickness,
            'residual_thickness_um': residual_thickness,
            'kappa': kappa,
            'elastic_recovery_um': loaded_thickness - residual_thickness,
        })

    return results
