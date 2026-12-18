"""Irreversible compaction: kinematics, bounds, porosity, permeability. SI units."""
import numpy as np

def kappa_max(phi0: float, phi_min: float) -> float:
    if not 0.0 < phi_min < phi0 < 1.0: raise ValueError("require 0<phi_min<phi0<1")
    return float(np.log((1.0 - phi_min) / (1.0 - phi0)))

def drive(sign_conv_M_trace: float, kappa: float, Hc: float) -> float:
    """A_kappa = -(1/3) tr(M_eq + M_neq) - Hc*kappa  [Pa]. Compression: tr M < 0."""
    return -sign_conv_M_trace / 3.0 - Hc * kappa

def kappa_update(kappa_n: float, A: float, dt: float, eta_k: float, kmax: float) -> float:
    """Implicit Euler, frozen-drive closed form; provably bound-preserving."""
    c = dt * max(A, 0.0) / eta_k
    return (kappa_n + c) / (1.0 + c / kmax)

def porosity(J: float, phi0: float) -> float:
    if J <= 0.0: raise ValueError("J must be positive")
    return 1.0 - (1.0 - phi0) / J

def permeability(phi: float, phi0: float, k0: float) -> float:
    if not 0.0 < phi < 1.0: raise ValueError("phi outside (0,1)")
    return k0 * (phi / phi0)**3 * ((1.0 - phi0) / (1.0 - phi))**2
