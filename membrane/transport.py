"""Quasi-steady layered Darcy transport. q [m/s], k [m^2], mu [Pa.s], p [Pa]."""
import numpy as np

def solve_flux(dp: float, mu: float, delta: np.ndarray, k: np.ndarray) -> float:
    """q = dp / (mu * R_h), R_h = sum(delta_j / k_j); delta = CURRENT thicknesses."""
    if np.any(k <= 0) or np.any(delta <= 0): raise ValueError("k, delta must be positive")
    return dp / (mu * float(np.sum(delta / k)))

def pressure_profile(pf: float, mu: float, q: float,
                     delta: np.ndarray, k: np.ndarray) -> np.ndarray:
    """Cell-centre pressures; sigma'_j = p_j - pf (Terzaghi, alpha=1)."""
    drop = mu * q * delta / k
    return pf - (np.cumsum(drop) - 0.5 * drop)
