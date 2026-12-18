"""
core/hyperelastic.py - Foundation finite-strain engine (reference implementation).

Compressible neo-Hookean, Simo-Pister type, polyconvex variant:
    Psi(F) = mu/2 (I1 - 3) - mu ln J + lam/4 (J^2 - 1 - 2 ln J)
    I1 = tr(F^T F),  J = det F > 0
    P   = mu F + b F^{-T},   b = -mu + lam/2 (J^2 - 1)
    S   = F^{-1} P,  tau = P F^T,  sigma = tau / J
    A_{iJkL} = mu d_ik d_JL + lam J^2 F^{-1}_{Ji} F^{-1}_{Lk}
               - b F^{-1}_{Jk} F^{-1}_{Li}

Properties (verified in tests/verify_core.py):
  * stress-free reference: Psi(I)=0, P(I)=0
  * exact Lame identification: sigma = lam tr(eps) I + 2 mu eps + O(eps^2)
  * polyconvex for mu>0, lam>0: sum of convex functions of F and J
    (mu/2||F||^2 convex; -mu ln J convex in J; lam/4(J^2-1-2ln J) convex in J)
  * Psi >= 0, Psi = 0 iff F in SO(3); Psi -> +inf as J->0+ or J->inf
  * confined compression closed form: P33 = (mu + lam/2)(lambda - 1/lambda)
Units: mu, lam [Pa]; F [-]; P, S, tau, sigma [Pa]; A [Pa].
"""
import numpy as np

def energy(F, mu, lam):
    F = np.asarray(F)
    J = np.linalg.det(F)
    I1 = np.sum(F * F)            # analytic continuation (no conjugation)
    lnJ = np.log(J)
    return 0.5*mu*(I1 - 3.0) - mu*lnJ + 0.25*lam*(J*J - 1.0 - 2.0*lnJ)

def pk1(F, mu, lam):
    F = np.asarray(F)
    J = np.linalg.det(F)
    b = -mu + 0.5*lam*(J*J - 1.0)
    return mu*F + b*np.linalg.inv(F).T

def pk2(F, mu, lam):
    return np.linalg.inv(F) @ pk1(F, mu, lam)

def kirchhoff(F, mu, lam):
    return pk1(F, mu, lam) @ np.asarray(F).T

def cauchy(F, mu, lam):
    return kirchhoff(F, mu, lam) / np.linalg.det(F)

def tangent(F, mu, lam):
    F = np.asarray(F, dtype=float)
    Fi = np.linalg.inv(F)
    J = np.linalg.det(F)
    b = -mu + 0.5*lam*(J*J - 1.0)
    d = np.eye(3)
    A  = mu*np.einsum('ik,JL->iJkL', d, d)
    A += (lam*J*J)*np.einsum('Ji,Lk->iJkL', Fi, Fi)
    A -= b*np.einsum('Jk,Li->iJkL', Fi, Fi)
    return A

def cs_grad(fun, F, h=1e-20):
    """Complex-step gradient: independent, machine-precision verification."""
    g = np.empty((3, 3))
    for k in range(3):
        for L in range(3):
            Fc = np.asarray(F, dtype=complex).copy(); Fc[k, L] += 1j*h
            g[k, L] = fun(Fc).imag / h
    return g

def cs_jac(fun, F, h=1e-20):
    """Complex-step Jacobian of a tensor-valued function of F."""
    out = np.empty((3, 3, 3, 3))
    for k in range(3):
        for L in range(3):
            Fc = np.asarray(F, dtype=complex).copy(); Fc[k, L] += 1j*h
            out[:, :, k, L] = fun(Fc).imag / h
    return out
