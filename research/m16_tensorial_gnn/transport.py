"""Reference/spatial Darcy transformations for finite deformation."""
from __future__ import annotations

import numpy as np

from research.m15_tensorial_gnn.mechanics import validate_deformation


def _symmetric_spd(K: np.ndarray) -> np.ndarray:
    K = np.asarray(K, dtype=float)
    if K.shape != (3, 3) or not np.all(np.isfinite(K)):
        raise ValueError("K must be a finite 3x3 tensor")
    if not np.allclose(K, K.T, rtol=1e-10, atol=1e-30):
        raise ValueError("K must be symmetric")
    if np.linalg.eigvalsh(K)[0] <= 0:
        raise ValueError("K must be positive definite")
    return K


def spatial_to_reference(F: np.ndarray, K: np.ndarray) -> np.ndarray:
    """K0=J F^-1 K F^-T from Q=J F^-1 q and Grad p=F.T grad p."""
    J = validate_deformation(F)
    K = _symmetric_spd(K)
    invF = np.linalg.inv(F)
    return J * invF @ K @ invF.T


def reference_to_spatial(F: np.ndarray, K0: np.ndarray) -> np.ndarray:
    """Inverse Piola transform K=J^-1 F K0 F.T."""
    J = validate_deformation(F)
    K0 = _symmetric_spd(K0)
    return (F @ K0 @ F.T) / J


def darcy_flux(K: np.ndarray, viscosity: float, grad_x_p: np.ndarray) -> np.ndarray:
    K = _symmetric_spd(K)
    if not np.isfinite(viscosity) or viscosity <= 0:
        raise ValueError("viscosity must be positive")
    grad = np.asarray(grad_x_p, dtype=float)
    if grad.shape != (3,) or not np.all(np.isfinite(grad)):
        raise ValueError("pressure gradient must be a finite 3-vector")
    return -(K @ grad) / viscosity


def piola_flux(F: np.ndarray, q: np.ndarray) -> np.ndarray:
    J = validate_deformation(F)
    q = np.asarray(q, dtype=float)
    if q.shape != (3,):
        raise ValueError("spatial flux must have shape (3,)")
    return J * np.linalg.solve(F, q)


def reference_flux(K0: np.ndarray, viscosity: float, grad_X_p: np.ndarray) -> np.ndarray:
    return darcy_flux(K0, viscosity, grad_X_p)
