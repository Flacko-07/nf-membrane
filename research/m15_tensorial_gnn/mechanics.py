"""Finite-strain tensor definitions and transformations used by M15.

Convention: vectors are columns, F maps reference to current coordinates, and
material indices are capitalized in the documentation. All stress quantities
are derived from the unchanged M2 hyperelastic energy in ``core.hyperelastic``.
"""
from __future__ import annotations

import numpy as np

from core import hyperelastic


def _matrix(value: np.ndarray, name: str) -> np.ndarray:
    result = np.asarray(value)
    if result.shape != (3, 3) or not np.all(np.isfinite(result)):
        raise ValueError(f"{name} must be a finite 3x3 tensor")
    return result


def validate_deformation(F: np.ndarray, *, det_min: float = 0.0) -> float:
    """Return J after requiring an orientation-preserving nonsingular F."""
    F = _matrix(F, "F")
    J = float(np.linalg.det(F))
    if not J > det_min:
        raise ValueError(f"F must have positive determinant greater than {det_min}; got {J}")
    return J


def right_cauchy_green(F: np.ndarray) -> np.ndarray:
    F = _matrix(F, "F")
    validate_deformation(F)
    return F.T @ F


def left_cauchy_green(F: np.ndarray) -> np.ndarray:
    F = _matrix(F, "F")
    validate_deformation(F)
    return F @ F.T


def green_lagrange(F: np.ndarray) -> np.ndarray:
    return 0.5 * (right_cauchy_green(F) - np.eye(3))


def spatial_velocity_gradient(F: np.ndarray, Fdot: np.ndarray) -> np.ndarray:
    F = _matrix(F, "F")
    Fdot = _matrix(Fdot, "Fdot")
    validate_deformation(F)
    return Fdot @ np.linalg.inv(F)


def rate_of_deformation(F: np.ndarray, Fdot: np.ndarray) -> np.ndarray:
    L = spatial_velocity_gradient(F, Fdot)
    return 0.5 * (L + L.T)


def spin_tensor(F: np.ndarray, Fdot: np.ndarray) -> np.ndarray:
    L = spatial_velocity_gradient(F, Fdot)
    return 0.5 * (L - L.T)


def stresses(F: np.ndarray, mu: float, lam: float) -> dict[str, np.ndarray | float]:
    """Return P, S, Kirchhoff tau, Cauchy sigma and Mandel M consistently."""
    F = _matrix(F, "F")
    J = validate_deformation(F)
    P = hyperelastic.pk1(F, mu, lam)
    S = np.linalg.solve(F, P)
    tau = P @ F.T
    sigma = tau / J
    M = F.T @ P
    return {"J": J, "P": P, "S": S, "tau": tau, "sigma": sigma, "M": M}


def material_tangent(F: np.ndarray, mu: float, lam: float, h: float = 1e-25) -> np.ndarray:
    """Complex-step dP_iJ/dF_kL; independent of the core's closed-form tangent."""
    F = np.asarray(_matrix(F, "F"), dtype=float)
    result = np.empty((3, 3, 3, 3), dtype=float)
    for k in range(3):
        for L in range(3):
            Fc = F.astype(complex)
            Fc[k, L] += 1j * h
            result[:, :, k, L] = np.imag(hyperelastic.pk1(Fc, mu, lam)) / h
    return result


def push_forward_material_tangent(F: np.ndarray, A: np.ndarray) -> np.ndarray:
    """Push forward dP/dF as c_ijkl=J^-1 F_jJ F_lL A_iJkL.

    This is the push-forward of the material derivative, not by itself the
    complete spatial tangent for an objective stress-rate formulation.
    """
    F = _matrix(F, "F")
    A = np.asarray(A, dtype=float)
    if A.shape != (3, 3, 3, 3):
        raise ValueError("A must have shape (3,3,3,3)")
    J = validate_deformation(F)
    return np.einsum("jJ,lL,iJkL->ijkl", F, F, A) / J


def second_order_rotation(Q: np.ndarray, T: np.ndarray) -> np.ndarray:
    Q, T = _matrix(Q, "Q"), _matrix(T, "T")
    return Q @ T @ Q.T


def fourth_order_rotation(Q: np.ndarray, C: np.ndarray) -> np.ndarray:
    Q = _matrix(Q, "Q")
    C = np.asarray(C)
    if C.shape != (3, 3, 3, 3):
        raise ValueError("C must have shape (3,3,3,3)")
    return np.einsum("ia,jb,kc,ld,abcd->ijkl", Q, Q, Q, Q, C)


def is_rotation(Q: np.ndarray, atol: float = 1e-10) -> bool:
    Q = _matrix(Q, "Q")
    return bool(np.allclose(Q.T @ Q, np.eye(3), atol=atol) and np.linalg.det(Q) > 0.0)


def power_identity(F: np.ndarray, Fdot: np.ndarray, P: np.ndarray) -> dict[str, float]:
    """Check reference and current power, using sigma:d = P:Fdot/J."""
    F, Fdot, P = _matrix(F, "F"), _matrix(Fdot, "Fdot"), _matrix(P, "P")
    J = validate_deformation(F)
    s = stresses_from_P(F, P)
    d = rate_of_deformation(F, Fdot)
    return {
        "reference_power": float(np.sum(P * Fdot)),
        "material_power": float(np.sum(s["S"] * (F.T @ Fdot + Fdot.T @ F) * 0.5)),
        "current_power_per_reference_volume": float(J * np.sum(s["sigma"] * d)),
    }


def stresses_from_P(F: np.ndarray, P: np.ndarray) -> dict[str, np.ndarray]:
    F, P = _matrix(F, "F"), _matrix(P, "P")
    J = validate_deformation(F)
    tau = P @ F.T
    return {"S": np.linalg.solve(F, P), "tau": tau, "sigma": tau / J}


def tensor_properties(F: np.ndarray) -> dict[str, object]:
    """Expose SPD and symmetry facts without imposing them on strain/stress."""
    C, B = right_cauchy_green(F), left_cauchy_green(F)
    return {
        "C_symmetric": bool(np.allclose(C, C.T)),
        "B_symmetric": bool(np.allclose(B, B.T)),
        "C_eigenvalues": np.linalg.eigvalsh(C).tolist(),
        "B_eigenvalues": np.linalg.eigvalsh(B).tolist(),
        "green_lagrange_symmetric": bool(np.allclose(green_lagrange(F), green_lagrange(F).T)),
    }
