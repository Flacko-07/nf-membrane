"""Synthetic finite-deformation graph maps, explicitly separating geometry and damage."""
from __future__ import annotations

from dataclasses import replace
import numpy as np

from research.m15_tensorial_gnn.pore_network import PoreNetwork, PoreState
from research.m15_tensorial_gnn.mechanics import validate_deformation


def affine_graph(network: PoreNetwork, F: np.ndarray) -> PoreState:
    """M15 justified affine map: x=FX, area ratio=J|F^-T n0|."""
    return network.deform(F)


def nonaffine_graph(network: PoreNetwork, F: np.ndarray, amplitude: float = 0.04) -> PoreState:
    """Apply a smooth boundary-vanishing displacement to interior nodes.

    This is a controlled kinematic probe, not a mechanical equilibrium or M2
    prediction. Throat sections use the average local Jacobian at edge ends.
    Connectivity remains fixed; connectivity changes are separate interventions.
    """
    J = validate_deformation(F)
    if not np.isfinite(amplitude) or abs(amplitude) > 0.2:
        raise ValueError("amplitude must be finite and |amplitude| <= 0.2")
    base = network.deform(F)
    X = network.reference_positions
    x = base.positions.copy()
    f = network.fractional_positions
    envelope = np.prod(4.0 * f * (1.0 - f), axis=1)
    # Smooth reference non-affine displacement, exactly zero on each cell
    # boundary. F maps the displacement vector too, so a superposed spatial
    # rotation Q transforms the entire graph by Q.
    u0 = np.zeros_like(x)
    u0[:, 0] = amplitude * np.linalg.norm(network.cell[0]) * envelope * np.sin(np.pi * f[:, 1])
    u0[:, 1] = 0.5 * amplitude * np.linalg.norm(network.cell[1]) * envelope * np.sin(np.pi * f[:, 2])
    x += (np.asarray(F, dtype=float) @ u0.T).T
    edges = network.edges
    d = x[edges[:, 1]] - x[edges[:, 0]]
    lengths = np.linalg.norm(d, axis=1)
    d0 = X[edges[:, 1]] - X[edges[:, 0]]
    l0 = np.linalg.norm(d0, axis=1)
    n0 = d0 / l0[:, None]
    # Use the affine state as reference and adjust transverse area under the
    # local axial stretch change. This explicit kinematic closure matches the
    # affine graph exactly at amplitude=0; it is not a pore mechanics law.
    radii = base.edge_radii.copy()
    for e, (i, j) in enumerate(edges):
        dX = X[j] - X[i]
        local_stretch = lengths[e] / l0[e]
        affine_stretch = base.edge_lengths[e] / l0[e]
        radii[e] *= np.sqrt(max(affine_stretch, 1e-12) / max(local_stretch, 1e-12))
    conductance = np.pi * radii**4 / (8.0 * network.viscosity * lengths) * network.history_factor
    return PoreState(network, np.asarray(F, dtype=float).copy(), x, base.cell, d, lengths, radii, conductance)


def damage(network: PoreNetwork, edge_indices: np.ndarray, multiplier: float = 0.35) -> PoreNetwork:
    """Return a graph with explicitly changed hydraulic history, same topology."""
    if not 0 < multiplier <= 1:
        raise ValueError("damage multiplier must be in (0,1]")
    h = network.history_factor.copy()
    h[np.asarray(edge_indices, dtype=int)] *= multiplier
    return replace(network, history_factor=h)
