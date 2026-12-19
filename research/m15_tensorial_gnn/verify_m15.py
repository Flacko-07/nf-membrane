"""Independent mathematical, network-flow and model-transformation checks."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

from core import hyperelastic
from . import anisotropy, mechanics
from .data import generate_examples, grouped_split
from .models import EquivariantMPNN, ScalarMPNN, TensorialMPNN, batch_graphs
from .pore_network import PoreNetwork, effective_permeability, solve_pressure_gradient


def _rotation(rng: np.random.Generator) -> np.ndarray:
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q @ np.diag(np.sign(np.diag(r)))
    if np.linalg.det(q) < 0:
        q[:, -1] *= -1
    return q


def main() -> None:
    rng = np.random.default_rng(1516)
    checks: dict[str, float | bool] = {}
    F = np.array([[1.11, 0.04, -0.02], [0.01, 0.94, 0.05], [0.03, -0.01, 1.06]])
    Q = _rotation(rng)
    mu, lam = 3.2, 5.4

    C, B, E = mechanics.right_cauchy_green(F), mechanics.left_cauchy_green(F), mechanics.green_lagrange(F)
    checks["C_B_E_symmetric"] = bool(np.allclose(C, C.T) and np.allclose(B, B.T) and np.allclose(E, E.T))
    checks["C_B_positive_definite"] = bool(np.min(np.linalg.eigvalsh(C)) > 0 and np.min(np.linalg.eigvalsh(B)) > 0)
    assert checks["C_B_E_symmetric"] and checks["C_B_positive_definite"]
    assert np.isclose(mechanics.validate_deformation(F), np.linalg.det(F))
    try:
        mechanics.validate_deformation(np.diag([1.0, 1.0, -1.0]))
        raise AssertionError("orientation-reversing F was accepted")
    except ValueError:
        checks["rejects_nonpositive_J"] = True

    stress = mechanics.stresses(F, mu, lam)
    rotated = mechanics.stresses(Q @ F, mu, lam)
    checks["PK1_objective_error"] = float(np.max(np.abs(rotated["P"] - Q @ stress["P"])))
    checks["PK2_material_invariance_error"] = float(np.max(np.abs(rotated["S"] - stress["S"])))
    checks["Cauchy_objective_error"] = float(np.max(np.abs(rotated["sigma"] - Q @ stress["sigma"] @ Q.T)))
    assert checks["PK1_objective_error"] < 1e-11
    assert checks["PK2_material_invariance_error"] < 1e-11
    assert checks["Cauchy_objective_error"] < 1e-11

    psi_grad = hyperelastic.cs_grad(lambda X: hyperelastic.energy(X, mu, lam), F)
    checks["energy_stress_derivative_error"] = float(np.max(np.abs(psi_grad - stress["P"])))
    assert checks["energy_stress_derivative_error"] < 1e-10
    tangent_cs = mechanics.material_tangent(F, mu, lam)
    tangent_core = hyperelastic.tangent(F, mu, lam)
    checks["core_tangent_independent_CS_error"] = float(np.max(np.abs(tangent_cs - tangent_core)))
    assert checks["core_tangent_independent_CS_error"] < 1e-9
    checks["material_tangent_major_symmetry_error"] = float(
        np.max(np.abs(tangent_cs - tangent_cs.transpose(2, 3, 0, 1))))
    assert checks["material_tangent_major_symmetry_error"] < 1e-9
    checks["isotropic_material_stress_symmetry_error"] = float(max(
        np.max(np.abs(stress["S"] - stress["S"].T)),
        np.max(np.abs(stress["M"] - stress["M"].T)),
        np.max(np.abs(stress["tau"] - stress["tau"].T)),
        np.max(np.abs(stress["sigma"] - stress["sigma"].T))))
    assert checks["isotropic_material_stress_symmetry_error"] < 1e-10
    spatial_tangent = mechanics.push_forward_material_tangent(F, tangent_cs)
    spatial_tangent_rot = mechanics.push_forward_material_tangent(Q @ F, mechanics.material_tangent(Q @ F, mu, lam))
    checks["spatial_tangent_rotation_error"] = float(
        np.max(np.abs(spatial_tangent_rot - mechanics.fourth_order_rotation(Q, spatial_tangent))))
    assert checks["spatial_tangent_rotation_error"] < 1e-9

    Fdot = rng.normal(scale=0.03, size=(3, 3))
    power = mechanics.power_identity(F, Fdot, stress["P"])
    power_error = max(abs(power["reference_power"] - power["material_power"]),
                      abs(power["reference_power"] - power["current_power_per_reference_volume"]))
    checks["work_conjugacy_error"] = float(power_error)
    assert power_error < 1e-10

    a0 = np.array([1.0, 0.0, 0.0])
    fiber = dict(mu=mu, lam=lam, k1=2.0, k2=0.8, a0=a0)
    grad = np.zeros((3, 3))
    h = 1e-25
    for i in range(3):
        for j in range(3):
            Fc = F.astype(complex)
            Fc[i, j] += 1j * h
            grad[i, j] = np.imag(anisotropy.energy(Fc, **fiber)) / h
    P_fiber = anisotropy.pk1(F, **fiber)
    checks["anisotropic_energy_stress_error"] = float(np.max(np.abs(grad - P_fiber)))
    assert checks["anisotropic_energy_stress_error"] < 1e-9
    checks["anisotropic_objectivity_error"] = float(
        abs(anisotropy.energy(F, **fiber) - anisotropy.energy(Q @ F, **fiber)))
    assert checks["anisotropic_objectivity_error"] < 1e-10
    angle = 0.73
    R = np.array([[1.0, 0.0, 0.0], [0.0, np.cos(angle), -np.sin(angle)],
                  [0.0, np.sin(angle), np.cos(angle)]])
    checks["transverse_material_symmetry_error"] = float(
        abs(anisotropy.energy(F @ R, **fiber) - anisotropy.energy(F, **fiber)))
    assert checks["transverse_material_symmetry_error"] < 1e-10
    checks["fiber_reference_energy"] = float(anisotropy.energy(np.eye(3), **fiber))
    assert abs(checks["fiber_reference_energy"]) < 1e-12

    # Analytical equal-radius cubic network: exact affine-boundary solution.
    n, side, radius, viscosity = 3, 1e-6, 7.0e-8, 1e-3
    grid = np.indices((n, n, n)).reshape(3, -1).T
    frac = grid / (n - 1)
    lookup = {tuple(p): i for i, p in enumerate(grid.tolist())}
    edges = []
    for i, p in enumerate(grid):
        for axis in range(3):
            q = p.copy(); q[axis] += 1
            if q[axis] < n:
                edges.append((i, lookup[tuple(q)]))
    edges = np.asarray(edges, dtype=int)
    network = PoreNetwork(frac, np.eye(3) * side, edges, np.full(len(edges), radius),
                          np.ones(len(edges)), viscosity, "analytic-cube")
    state = network.deform(np.eye(3))
    flow = solve_pressure_gradient(state, np.array([1.0, 0.0, 0.0]))
    K = effective_permeability(state)
    analytic = n**2 * np.pi * radius**4 / (8.0 * side**2)
    checks["network_analytic_relative_error"] = float(abs(K[0, 0] - analytic) / analytic)
    checks["network_off_diagonal_max_m2"] = float(np.max(np.abs(K - np.diag(np.diag(K)))))
    checks["network_mass_residual_relative"] = float(
        flow["max_interior_mass_residual"] / max(flow["max_edge_flow"], 1e-300))
    checks["network_global_mass_balance"] = float(flow["global_mass_balance_residual"])
    assert checks["network_analytic_relative_error"] < 1e-10
    assert checks["network_off_diagonal_max_m2"] < 1e-28
    assert checks["network_mass_residual_relative"] < 1e-10
    assert checks["network_global_mass_balance"] < 1e-25
    assert np.min(np.linalg.eigvalsh(K)) > 0.0

    radius_scaled = PoreNetwork(frac, np.eye(3) * side, edges, np.full(len(edges), 2.0 * radius),
                                np.ones(len(edges)), viscosity, "radius-scaling").deform(np.eye(3))
    checks["poiseuille_radius_fourth_power_error"] = float(
        np.max(np.abs(effective_permeability(radius_scaled) / K - 16.0)))
    assert checks["poiseuille_radius_fourth_power_error"] < 1e-10
    viscosity_scaled_network = PoreNetwork(frac, np.eye(3) * side, edges, np.full(len(edges), radius),
                                           np.ones(len(edges)), 2.0 * viscosity, "viscosity-scaling")
    checks["permeability_viscosity_cancellation_error"] = float(
        np.max(np.abs(effective_permeability(viscosity_scaled_network.deform(np.eye(3))) - K)))
    assert checks["permeability_viscosity_cancellation_error"] < 1e-28

    Krot = effective_permeability(network.deform(Q))
    checks["network_rotation_covariance_error"] = float(np.max(np.abs(Krot - Q @ K @ Q.T)))
    assert checks["network_rotation_covariance_error"] < 1e-25
    F_def = np.diag([1.05, 0.93, 0.88])
    state_def = network.deform(F_def)
    assert np.all(state_def.edge_lengths > 0.0) and np.all(state_def.edge_radii > 0.0)

    # Group split and GNN output constraints/equivariance on independent graphs.
    examples = generate_examples(parents=12, seed=1517, nodes_per_axis=3)
    split = grouped_split(examples, seed=1518)
    assert not (set(split["train"]) & set(split["validation"]))
    assert not (set(split["train"]) & set(split["test"]))
    assert not (set(split["validation"]) & set(split["test"]))
    checks["group_split_parent_counts"] = {key: len(value) for key, value in split.items()}
    sample = examples[-1]
    graph = batch_graphs([sample.current])
    for name, model in (("equivariant", EquivariantMPNN(hidden=16, layers=2)),
                        ("tensorial", TensorialMPNN(hidden=16, layers=2))):
        model.eval()
        with torch.no_grad():
            pred = model.permeability_tensor(graph).cpu().numpy()[0]
            rotated_state = sample.current.network.deform(Q @ sample.F)
            pred_rot = model.permeability_tensor(batch_graphs([rotated_state])).cpu().numpy()[0]
        assert np.allclose(pred, pred.T, atol=1e-12)
        assert np.min(np.linalg.eigvalsh(pred)) > 0.0
        error = float(np.max(np.abs(pred_rot - Q @ pred @ Q.T)))
        checks[f"{name}_rotation_equivariance_error_untrained_m2"] = error
        assert error < 2e-5 * max(float(np.max(np.abs(pred))), 1e-18)
    scalar = ScalarMPNN(hidden=16, layers=2).eval()
    with torch.no_grad():
        k0 = scalar(batch_graphs([sample.current])).cpu().numpy()
        k1 = scalar(batch_graphs([sample.current.network.deform(Q @ sample.F)])).cpu().numpy()
    checks["conventional_scalar_rotation_invariance_error"] = float(np.max(np.abs(k0 - k1)))
    assert np.allclose(k0, k1, rtol=1e-6, atol=1e-7)

    output = Path(__file__).resolve().parents[2] / "results" / "m15" / "verification.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    summary = {"status": "PASS", "check_count": len(checks), "checks": checks,
               "classification": "mathematical and synthetic numerical verification; no experimental validation"}
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({"status": summary["status"], "check_count": summary["check_count"], "checks": checks}, indent=2))


if __name__ == "__main__":
    main()
