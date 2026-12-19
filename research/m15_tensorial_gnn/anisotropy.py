"""Exploratory transversely isotropic fiber energy; never used by M2."""
from __future__ import annotations

import numpy as np

from core.hyperelastic import energy as isotropic_energy, pk1 as isotropic_pk1


def _direction(a0: np.ndarray) -> np.ndarray:
    a = np.asarray(a0, dtype=float)
    if a.shape != (3,) or not np.all(np.isfinite(a)) or not np.isclose(np.linalg.norm(a), 1.0):
        raise ValueError("a0 must be a finite unit vector in the reference configuration")
    return a


def energy(F: np.ndarray, mu: float, lam: float, k1: float, k2: float, a0: np.ndarray) -> float:
    """Neo-Hookean matrix plus a tension-only, objective fiber contribution.

    The exponential fiber law is a synthetic demonstrator, not a calibrated
    membrane material law. It is nonnegative and stress-free at F=I.
    """
    F = np.asarray(F)
    a = _direction(a0)
    if k1 < 0.0 or k2 < 0.0:
        raise ValueError("fiber parameters k1 and k2 must be non-negative")
    I4 = (F @ a) @ (F @ a)
    delta = I4 - 1.0
    stretch = delta if np.real(delta) > 0.0 else 0.0 * delta
    if k2 == 0.0:
        fiber = 0.5 * k1 * stretch**2
    else:
        fiber = k1 / (2.0 * k2) * np.expm1(k2 * stretch**2)
    return isotropic_energy(F, mu, lam) + fiber


def pk1(F: np.ndarray, mu: float, lam: float, k1: float, k2: float, a0: np.ndarray) -> np.ndarray:
    """Analytical first Piola stress; fiber term follows dI4/dF=2 F(a0⊗a0)."""
    F = np.asarray(F)
    a = _direction(a0)
    if k1 < 0.0 or k2 < 0.0:
        raise ValueError("fiber parameters k1 and k2 must be non-negative")
    I4 = (F @ a) @ (F @ a)
    x = max(float(np.real(I4 - 1.0)), 0.0)
    derivative = 0.0 if x == 0.0 else k1 * x * np.exp(k2 * x**2)
    return isotropic_pk1(F, mu, lam) + 2.0 * derivative * F @ np.outer(a, a)


def tangent(F: np.ndarray, mu: float, lam: float, k1: float, k2: float, a0: np.ndarray,
            h: float = 1e-25) -> np.ndarray:
    F = np.asarray(F, dtype=float)
    A = np.empty((3, 3, 3, 3))
    for k in range(3):
        for L in range(3):
            Fc = F.astype(complex)
            Fc[k, L] += 1j * h
            A[:, :, k, L] = np.imag(pk1(Fc, mu, lam, k1, k2, a0)) / h
    return A
