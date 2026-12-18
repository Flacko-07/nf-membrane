"""
core/viscoelastic.py - Finite-strain viscoelastic extension (Milestone 3).

Multiplicative split F = F_e F_v (Reese-Govindjee type), one Maxwell arm in
parallel with the equilibrium branch, BOTH using the verified core energy Psi0:

    Psi(F, F_v) = Psi0(F; eq) + Psi0(F F_v^{-1}; neq)
    P           = P0(F; eq) + P0(F_e; neq) F_v^{-T}
    M_neq       = F_e^T P0(F_e; neq)        (symmetric by isotropy)
    L_v         = dev(M_neq) / (2 eta_D)    (isochoric flow, det F_v = 1)
    D_v         = ||dev M_neq||^2 / (2 eta_D) >= 0

1D confined reduction: F = diag(1,1,lam), F_v = diag(e^{-ev/2}, e^{-ev/2}, e^{ev}):
    ev_dot = (M33 - M11) / (3 eta_D)
    implicit Euler; discrete dissipation D = (M33-M11)^2/(3 eta_D) >= 0 EXACTLY
    (update is collinear with end-step dev M).
Small-strain shear relaxation time: tau_D = eta_D / mu_neq.
Confined small-strain step response (exact):
    sigma33(t) = M_inf*eps0 + (4 mu_neq/3)*eps0*exp(-t/tau_D),
    M_inf = lam_eq + 2 mu_eq + lam_neq + 2 mu_neq/3   (volumetric neq does not relax).
Irreversible compaction (kappa) NOT active here - Milestone 4.
Units: moduli [Pa], eta_D [Pa.s], ev [-], lam [-], D [W/m^3].
"""
from dataclasses import dataclass
import numpy as np
from core.hyperelastic import energy, pk1

@dataclass
class Params:
    mu_eq: float    # Pa
    lam_eq: float   # Pa
    mu_neq: float   # Pa
    lam_neq: float  # Pa
    eta_D: float    # Pa.s

def _Fv_of(ev):
    return np.diag(np.exp(np.array([-0.5*ev, -0.5*ev, ev])))

# ---------- general 3D (for objectivity / stress-consistency verification) ----------
def psi_total(F, Fv, p):
    Fe = F @ np.linalg.inv(Fv)
    return energy(F, p.mu_eq, p.lam_eq) + energy(Fe, p.mu_neq, p.lam_neq)

def pk1_total(F, Fv, p):
    Fvi = np.linalg.inv(Fv)
    Fe = F @ Fvi
    return pk1(F, p.mu_eq, p.lam_eq) + pk1(Fe, p.mu_neq, p.lam_neq) @ Fvi.T

def mandel_neq(F, Fv, p):
    Fe = F @ np.linalg.inv(Fv)
    return Fe.T @ pk1(Fe, p.mu_neq, p.lam_neq)

def dissipation(F, Fv, p):
    M = mandel_neq(F, Fv, p)
    dev = M - np.trace(M)/3.0*np.eye(3)
    return float(np.sum(dev*dev)/(2.0*p.eta_D))

# ---------- 1D confined material point ----------
def _confined(lam, ev, p):
    """Returns (P33_total, M33, M11). Complex-safe for complex-step derivatives."""
    F = np.diag(np.array([1.0, 1.0, lam]))
    Fv = _Fv_of(ev)
    Fe = F @ np.linalg.inv(Fv)
    Pn = pk1(Fe, p.mu_neq, p.lam_neq)
    M = Fe.T @ Pn
    P33 = pk1(F, p.mu_eq, p.lam_eq)[2, 2] + Pn[2, 2]*np.exp(-ev)
    return P33, M[2, 2], M[0, 0]

def confined_pk1(lam, ev, p):
    return _confined(lam, ev, p)[0]

def confined_rate(lam, ev, p):
    _, M33, M11 = _confined(lam, ev, p)
    return (M33 - M11)/(3.0*p.eta_D)

def confined_update(lam, ev_n, dt, p, tol=1e-14, maxit=60):
    """Implicit Euler for ev; Newton with complex-step Jacobian (analytic-grade)."""
    ev = ev_n
    for it in range(maxit):
        R = ev - ev_n - dt*confined_rate(lam, ev, p)
        if abs(R) < tol:
            return ev, it + 1, abs(R)
        h = 1e-20
        dR = (ev + 1j*h - ev_n - dt*confined_rate(lam, ev + 1j*h, p)).imag/h
        ev = ev - R/dR
    raise RuntimeError(f"confined_update: Newton failed, |R|={abs(R):.3e}")

def confined_tangent(lam, ev_n, dt, p):
    """Consistent algorithmic tangent dP33/dlam via implicit function theorem + cs."""
    ev, _, _ = confined_update(lam, ev_n, dt, p)
    h = 1e-20
    f_lam = confined_rate(lam + 1j*h, ev, p).imag/h
    f_ev  = confined_rate(lam, ev + 1j*h, p).imag/h
    dev_dlam = dt*f_lam/(1.0 - dt*f_ev)
    P_lam = confined_pk1(lam + 1j*h, ev, p).imag/h
    P_ev  = confined_pk1(lam, ev + 1j*h, p).imag/h
    return P_lam + P_ev*dev_dlam
