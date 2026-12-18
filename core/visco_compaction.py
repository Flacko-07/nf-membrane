"""
core/visco_compaction.py - Milestone 4: viscoelastic + irreversible compaction.

    F = F_e F_v F_c,   F_c = e^{-k/3} I,   k = kappa in [0, kmax]
    Psi = Psi0(F F_c^{-1}; eq) + Psi0(F F_v^{-1} F_c^{-1}; neq) + H_c k^2/2
    P   = e^{k/3} [ P0(Fbar; eq) + P0(Fe; neq) F_v^{-T} ]
    A_k = -(tr(Mbar_eq) + tr(M_neq))/3 - H_c k        (Mandel traces)
    ev_dot = (M33 - M11)/(3 eta_D)                    (isochoric viscous flow)
    k_dot  = (1 - k/kmax) <A_k>_+ / eta_k             (Perzyna + saturation)

Thermodynamics: D_v = ||dev M_neq||^2/(2 eta_D) >= 0;
                D_k = A_k k_dot = eta_k k_dot^2/(1-k/kmax) >= 0.
A_k = -dPsi/dk at frozen (F, F_v)  [verified by complex-step in the test suite].
Implicit Euler; safeguarded Newton (Armijo line search, lam > 0; kappa bounds
verified at the root, never clipped); complex-step Jacobian (FD only as check).
Stress-free compacted state (unconstrained): F = e^{-k/3} I, F_v = I  =>  P = 0.
Under lateral confinement the zero-axial-stress relaxed state instead satisfies
ev = (2/3) ln(lam) (neq Mandel spherical) with lam from P33 = 0; residual
lateral stresses remain, so lam_res != e^{-k}. Permanent set is measured by kappa
and by the protocol-dependent residual state, NOT by a closed-form thickness.
Units: moduli/H_c [Pa], eta_D/eta_k [Pa.s], k/ev/lam [-], D [W/m^3].
"""
from dataclasses import dataclass
import numpy as np
from core.hyperelastic import energy, pk1

@dataclass
class FullParams:
    mu_eq: float; lam_eq: float
    mu_neq: float; lam_neq: float
    eta_D: float          # Pa.s
    H_c: float            # Pa
    eta_k: float          # Pa.s
    kmax: float           # -

def _mac(x):
    """Macaulay bracket, complex-step safe (branch on real part)."""
    return x if np.real(x) > 0.0 else 0.0*x

# ---------------- general 3D ----------------
def psi_full(F, Fv, k, p):
    s = np.exp(k/3.0)
    Fbar = s*F
    Fe = s*(F @ np.linalg.inv(Fv))
    return energy(Fbar, p.mu_eq, p.lam_eq) + energy(Fe, p.mu_neq, p.lam_neq) + 0.5*p.H_c*k*k

def pk1_full(F, Fv, k, p):
    s = np.exp(k/3.0)
    Fvi = np.linalg.inv(Fv)
    Fbar = s*F
    Fe = s*(F @ Fvi)
    return s*(pk1(Fbar, p.mu_eq, p.lam_eq) + pk1(Fe, p.mu_neq, p.lam_neq) @ Fvi.T)

def mandel_pair(F, Fv, k, p):
    s = np.exp(k/3.0)
    Fbar = s*F
    Fe = s*(F @ np.linalg.inv(Fv))
    return Fbar.T @ pk1(Fbar, p.mu_eq, p.lam_eq), Fe.T @ pk1(Fe, p.mu_neq, p.lam_neq)

def A_kappa(F, Fv, k, p):
    Meq, Mneq = mandel_pair(F, Fv, k, p)
    return -(np.trace(Meq) + np.trace(Mneq))/3.0 - p.H_c*k

def kappa_rate(A, k, p):
    return (1.0 - k/p.kmax)*_mac(A)/p.eta_k

def dissipation_3d(F, Fv, k, p):
    Meq, Mneq = mandel_pair(F, Fv, k, p)
    dev = Mneq - np.trace(Mneq)/3.0*np.eye(3)
    Dv = float(np.sum(dev*dev)/(2.0*p.eta_D))
    A = -(np.trace(Meq) + np.trace(Mneq))/3.0 - p.H_c*k
    Dk = float(A*kappa_rate(A, k, p))
    return Dv, Dk

# ---------------- 1D confined material point ----------------
def _state(lam, ev, k, p):
    """(P33, M33_neq, M11_neq, A_k). Complex-safe."""
    s = np.exp(k/3.0)
    fbar_t = lam*s
    fv_t = lam*s*np.exp(-ev)
    fv_l = s*np.exp(0.5*ev)
    # For diagonal F, the checked neo-Hookean law P=mu*F+b*F^{-T} reduces
    # componentwise to scalars. Both elastic branches have J=lam*exp(k),
    # since the viscous split is isochoric. This is algebraically the same
    # calculation as constructing 3x3 diagonal arrays and calling np.linalg.
    J = lam*s**3
    b_eq = -p.mu_eq + 0.5*p.lam_eq*(J*J - 1.0)
    b_neq = -p.mu_neq + 0.5*p.lam_neq*(J*J - 1.0)
    pe_t = p.mu_eq*fbar_t + b_eq/fbar_t
    pn_t = p.mu_neq*fv_t + b_neq/fv_t
    m_eq_trace = p.mu_eq*(2.0*s*s + fbar_t*fbar_t) + 3.0*b_eq
    m_neq_33 = p.mu_neq*fv_t*fv_t + b_neq
    m_neq_11 = p.mu_neq*fv_l*fv_l + b_neq
    m_neq_trace = p.mu_neq*(2.0*fv_l*fv_l + fv_t*fv_t) + 3.0*b_neq
    P33 = s*(pe_t + pn_t*np.exp(-ev))
    A = -(m_eq_trace + m_neq_trace)/3.0 - p.H_c*k
    return P33, m_neq_33, m_neq_11, A

def pk1_33(lam, ev, k, p):
    return _state(lam, ev, k, p)[0]

def rates(lam, ev, k, p):
    _, M33, M11, A = _state(lam, ev, k, p)
    return (M33 - M11)/(3.0*p.eta_D), kappa_rate(A, k, p)

def _newton(x0, resid, kidx, klo, khi, tol, lamidx=None, maxit=80):
    """Safeguarded Newton: Armijo residual line search + lam>0 guard.
    kappa bounds are verified AT THE ROOT (raise on violation, never clip):
    the monotone flow rule guarantees the root lies in [k_n, kmax], but
    intermediate Newton iterates need not (coupled linearisation overshoot)."""
    x = np.array(x0, dtype=float)
    n = len(x)
    R = resid(x)
    for it in range(maxit):
        rn = float(np.max(np.abs(R)))
        if rn < tol:
            if not (klo - 1e-10 <= x[kidx] <= khi + 1e-10):
                raise RuntimeError(f"_newton: root violates kappa bounds: "
                                   f"k={x[kidx]:.6e} not in [{klo:.6e}, {khi:.6e}]")
            return x, it + 1, rn
        J = np.empty((n, n))
        h = 1e-20
        for j in range(n):
            xc = x.astype(complex); xc[j] += 1j*h
            J[:, j] = np.imag(resid(xc))/h
        dx = np.linalg.solve(J, R)
        step = 1.0
        accepted = False
        for _ in range(50):
            xn = x - step*dx
            ok = True if lamidx is None else xn[lamidx] > 0.05
            if ok:
                R_new = resid(xn)
                rn_new = float(np.max(np.abs(R_new)))
                if rn_new < tol or rn_new <= (1.0 - 1e-4*step)*rn:
                    accepted = True
                    break
            step *= 0.5
        if not accepted:
            raise RuntimeError(f"_newton: line search failed at |R|={rn:.3e}")
        # The accepted line-search residual is precisely the next iterate's
        # residual. Reuse it instead of evaluating the same point again.
        x, R = xn, R_new
    raise RuntimeError(f"_newton: no convergence, |R|={rn:.3e}")

def update_strain(lam, ev_n, k_n, dt, p, tol=1e-13):
    """Given lam^{n+1}: implicit (ev, k). Returns (ev, k, iters, |R|)."""
    def resid(x):
        fv, fk = rates(lam, x[0], x[1], p)
        return np.array([x[0] - ev_n - dt*fv, x[1] - k_n - dt*fk])
    x, it, rn = _newton([ev_n, k_n], resid, kidx=1, klo=k_n, khi=p.kmax, tol=tol)
    return x[0], x[1], it, rn

def update_stress(sig, lam_n, ev_n, k_n, dt, p, tol=1e-12):
    """Given effective stress sig = sigma'_33: implicit (lam, ev, k)."""
    # characteristic confined modulus keeps the tolerance meaningful at sig=0
    scale = max(1.0, abs(sig), p.mu_eq + 0.5*p.lam_eq)
    def resid(x):
        P33, M33, M11, A = _state(x[0], x[1], x[2], p)
        fv = (M33 - M11)/(3.0*p.eta_D)
        fk = kappa_rate(A, x[2], p)
        return np.array([(P33 - sig)/scale, x[1] - ev_n - dt*fv, x[2] - k_n - dt*fk])
    x, it, rn = _newton([lam_n, ev_n, k_n], resid, kidx=2, klo=k_n, khi=p.kmax,
                        tol=tol, lamidx=0)
    return x[0], x[1], x[2], it, rn

def dissipation_step(lam, ev_n, k_n, ev, k, dt, p):
    """Discrete D_v, D_k [W/m^3] from the converged implicit step."""
    _, M33, M11, A = _state(lam, ev, k, p)
    return (M33 - M11)*(ev - ev_n)/dt, A*(k - k_n)/dt

def strain_tangent(lam, ev_n, k_n, dt, p):
    """Consistent algorithmic dP33/dlam (implicit function theorem + cs)."""
    ev, k, _, _ = update_strain(lam, ev_n, k_n, dt, p)
    h = 1e-20
    def rint(lam_, ev_, k_):
        fv, fk = rates(lam_, ev_, k_, p)
        return np.array([ev_ - ev_n - dt*fv, k_ - k_n - dt*fk])
    J = np.empty((2, 2))
    J[:, 0] = np.imag(rint(lam, ev + 1j*h, k))/h
    J[:, 1] = np.imag(rint(lam, ev, k + 1j*h))/h
    r_lam = np.imag(rint(lam + 1j*h, ev, k))/h
    dx = -np.linalg.solve(J, r_lam)
    P_lam = np.imag(pk1_33(lam + 1j*h, ev, k, p))/h
    P_ev  = np.imag(pk1_33(lam, ev + 1j*h, k, p))/h
    P_k   = np.imag(pk1_33(lam, ev, k + 1j*h, p))/h
    return P_lam + P_ev*dx[0] + P_k*dx[1]
