"""Conservative pore-network hydraulics and affine graph deformation.

The conductance law is cylindrical Poiseuille flow. It is a controlled
synthetic approximation; it omits entrance effects, slip, noncircular throats,
inertial flow, surface chemistry, and unresolved pore/throat variability.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .mechanics import validate_deformation


@dataclass(frozen=True)
class PoreState:
    network: "PoreNetwork"
    F: np.ndarray
    positions: np.ndarray
    cell: np.ndarray
    edge_vectors: np.ndarray
    edge_lengths: np.ndarray
    edge_radii: np.ndarray
    edge_conductance: np.ndarray

    @property
    def edge_directions(self) -> np.ndarray:
        return self.edge_vectors / self.edge_lengths[:, None]

    @property
    def node_features(self) -> np.ndarray:
        n = len(self.positions)
        degree = np.zeros(n, dtype=float)
        np.add.at(degree, self.network.edges[:, 0], 1.0)
        np.add.at(degree, self.network.edges[:, 1], 1.0)
        frac = self.network.fractional_positions
        boundary = np.any((frac < 1e-12) | (frac > 1.0 - 1e-12), axis=1).astype(float)
        return np.column_stack((degree / max(float(degree.max()), 1.0), boundary))

    @property
    def edge_features(self) -> np.ndarray:
        # All channels are rotationally invariant scalars.
        g0 = self.network.conductance_scale
        r0 = self.network.radius_scale
        l0 = self.network.length_scale
        return np.column_stack((
            np.log10(self.edge_conductance / g0),
            np.log10(self.edge_lengths / l0),
            np.log10(self.edge_radii / r0),
            self.network.history_factor,
        ))


@dataclass(frozen=True)
class PoreNetwork:
    fractional_positions: np.ndarray  # N x 3, reference unit-cell coordinates
    cell: np.ndarray                  # 3 x 3; lattice vectors stored by row [m]
    edges: np.ndarray                 # E x 2 undirected graph edges
    throat_radii: np.ndarray          # E [m]
    history_factor: np.ndarray       # E dimensionless synthetic conductance factor
    viscosity: float                  # [Pa s]
    parent_id: str
    radius_scale: float = 1e-7
    length_scale: float = 1e-6
    conductance_scale: float = 1e-19

    def __post_init__(self) -> None:
        x = np.asarray(self.fractional_positions, dtype=float)
        cell = np.asarray(self.cell, dtype=float)
        edges = np.asarray(self.edges, dtype=int)
        radii = np.asarray(self.throat_radii, dtype=float)
        history = np.asarray(self.history_factor, dtype=float)
        if x.ndim != 2 or x.shape[1] != 3 or len(x) < 4:
            raise ValueError("fractional_positions must have shape (N>=4,3)")
        if not np.all(np.isfinite(x)) or np.any(x < -1e-12) or np.any(x > 1.0 + 1e-12):
            raise ValueError("fractional node positions must be finite and inside the unit cell")
        if cell.shape != (3, 3) or not np.all(np.isfinite(cell)) or abs(np.linalg.det(cell)) <= 0:
            raise ValueError("cell must be a nonsingular 3x3 lattice matrix")
        if edges.ndim != 2 or edges.shape[1] != 2 or not len(edges):
            raise ValueError("edges must have shape (E>0,2)")
        if np.any(edges < 0) or np.any(edges >= len(x)) or np.any(edges[:, 0] == edges[:, 1]):
            raise ValueError("edges contain invalid node indices or self-loops")
        if radii.shape != (len(edges),) or history.shape != (len(edges),):
            raise ValueError("radii and history_factor must have one value per edge")
        if np.any(radii <= 0.0) or not np.all(np.isfinite(radii)):
            raise ValueError("all throat radii must be finite and positive")
        if np.any(history <= 0.0) or not np.all(np.isfinite(history)):
            raise ValueError("history factors must be finite and positive")
        if not np.isfinite(self.viscosity) or self.viscosity <= 0:
            raise ValueError("viscosity must be finite and positive")
        if len({tuple(sorted(edge)) for edge in edges.tolist()}) != len(edges):
            raise ValueError("undirected edges must be unique")

    @property
    def reference_positions(self) -> np.ndarray:
        return self.fractional_positions @ self.cell

    @property
    def volume(self) -> float:
        return float(abs(np.linalg.det(self.cell)))

    def deform(self, F: np.ndarray) -> PoreState:
        """Affine map of nodes and throat sections, with optional history loss.

        A reference cross-sectional area normal to n0 maps by
        J ||F^-T n0||. Circular cross-sections are then represented by an
        equal-area radius. This is a modeling assumption, not measured pore
        collapse. history_factor is a separate synthetic irreversible change.
        """
        F = np.asarray(F, dtype=float)
        J = validate_deformation(F)
        cell = self.cell @ F.T
        positions = self.fractional_positions @ cell
        x0 = self.reference_positions
        d0 = x0[self.edges[:, 1]] - x0[self.edges[:, 0]]
        l0 = np.linalg.norm(d0, axis=1)
        n0 = d0 / l0[:, None]
        d = positions[self.edges[:, 1]] - positions[self.edges[:, 0]]
        lengths = np.linalg.norm(d, axis=1)
        invF = np.linalg.inv(F)
        # Row n0 @ inv(F) is (F^-T n0) in column notation.
        area_ratio = J * np.linalg.norm(n0 @ invF, axis=1)
        radii = self.throat_radii * np.sqrt(area_ratio)
        conductance = (np.pi * radii**4 / (8.0 * self.viscosity * lengths)
                       * self.history_factor)
        if np.any(lengths <= 0.0) or np.any(conductance <= 0.0):
            raise ValueError("deformation produced a degenerate hydraulic edge")
        return PoreState(self, F.copy(), positions, cell, d, lengths, radii, conductance)


def cubic_network(
    *,
    seed: int,
    parent_id: str,
    nodes_per_axis: int = 4,
    side_length: float = 1e-6,
    radius: float = 8e-8,
    viscosity: float = 1e-3,
    anisotropy: tuple[float, float, float] | None = None,
    diagonal_probability: float = 0.1,
    history_loss_fraction: float = 0.0,
) -> PoreNetwork:
    """Deterministic random cubic topology with an always-connected grid.

    Variability, optional diagonal connections and irreversible factors are
    synthetic. The ``parent_id`` must be the group key for every split.
    """
    if nodes_per_axis < 3:
        raise ValueError("nodes_per_axis must be at least 3")
    if not 0.0 <= diagonal_probability <= 1.0 or not 0.0 <= history_loss_fraction < 1.0:
        raise ValueError("probabilities must be in [0,1]")
    rng = np.random.default_rng(seed)
    grid = np.indices((nodes_per_axis,) * 3).reshape(3, -1).T
    frac = grid / float(nodes_per_axis - 1)
    index = {tuple(p): i for i, p in enumerate(grid.tolist())}
    edges: list[tuple[int, int]] = []
    edge_axis: list[int] = []
    for i, p in enumerate(grid):
        for axis in range(3):
            q = p.copy()
            q[axis] += 1
            if q[axis] < nodes_per_axis:
                edges.append((i, index[tuple(q)]))
                edge_axis.append(axis)
    # Add face-diagonal throats, while the axial grid guarantees connectivity.
    for i, p in enumerate(grid):
        for a in range(3):
            for b in range(a + 1, 3):
                q = p.copy()
                q[a] += 1
                q[b] += 1
                if q[a] < nodes_per_axis and q[b] < nodes_per_axis and rng.random() < diagonal_probability:
                    edges.append((i, index[tuple(q)]))
                    edge_axis.append(3 + (a + b))
    edge_array = np.asarray(edges, dtype=int)
    axes = np.asarray(edge_axis)
    scales = np.asarray(anisotropy if anisotropy is not None else (1.0, 1.0, 1.0), dtype=float)
    if scales.shape != (3,) or np.any(scales <= 0.0):
        raise ValueError("anisotropy must contain three positive axis scales")
    radial_scale = np.where(axes < 3, scales[np.minimum(axes, 2)], np.cbrt(np.prod(scales)))
    radii = radius * radial_scale * np.exp(rng.normal(0.0, 0.12, len(edges)))
    history = np.ones(len(edges), dtype=float)
    n_loss = int(round(history_loss_fraction * len(edges)))
    if n_loss:
        damaged = rng.choice(len(edges), size=n_loss, replace=False)
        history[damaged] = 0.35
    return PoreNetwork(
        fractional_positions=frac,
        cell=np.eye(3) * side_length,
        edges=edge_array,
        throat_radii=radii,
        history_factor=history,
        viscosity=viscosity,
        parent_id=parent_id,
    )


def solve_pressure_gradient(state: PoreState, gradient: np.ndarray) -> dict[str, object]:
    """Solve fixed affine boundary pressures and return conservative node flows."""
    gradient = np.asarray(gradient, dtype=float)
    if gradient.shape != (3,) or not np.all(np.isfinite(gradient)):
        raise ValueError("gradient must be a finite 3-vector")
    n = len(state.positions)
    edges = state.network.edges
    g = state.edge_conductance
    laplacian = np.zeros((n, n), dtype=float)
    for (i, j), conductance in zip(edges, g):
        laplacian[i, i] += conductance
        laplacian[j, j] += conductance
        laplacian[i, j] -= conductance
        laplacian[j, i] -= conductance
    frac = state.network.fractional_positions
    boundary = np.any((frac < 1e-12) | (frac > 1.0 - 1e-12), axis=1)
    fixed = np.flatnonzero(boundary)
    free = np.flatnonzero(~boundary)
    pressure = -state.positions @ gradient
    if len(free):
        rhs = -laplacian[np.ix_(free, fixed)] @ pressure[fixed]
        pressure[free] = np.linalg.solve(laplacian[np.ix_(free, free)], rhs)
    edge_flow = g * (pressure[edges[:, 0]] - pressure[edges[:, 1]])
    net = np.zeros(n, dtype=float)
    np.add.at(net, edges[:, 0], edge_flow)
    np.add.at(net, edges[:, 1], -edge_flow)
    power = float(np.sum(g * (pressure[edges[:, 0]] - pressure[edges[:, 1]])**2))
    return {
        "pressure": pressure,
        "edge_flow": edge_flow,
        "node_net_outflow": net,
        "boundary_nodes": fixed,
        "max_interior_mass_residual": float(np.max(np.abs(net[free]))) if len(free) else 0.0,
        "max_edge_flow": float(np.max(np.abs(edge_flow))) if len(edge_flow) else 0.0,
        "global_mass_balance_residual": float(abs(np.sum(net))),
        "dissipation_power": power,
    }


def effective_permeability(state: PoreState) -> np.ndarray:
    """Compute K from six independent network energy/Dirichlet solves.

    For imposed macro pressure gradient g, the minimized network power equals
    (V/mu) g.K.g. The reconstructed symmetric tensor has units m^2.
    """
    energies: dict[tuple[int, ...], float] = {}
    directions = [np.eye(3)[i] for i in range(3)]
    for i in range(3):
        result = solve_pressure_gradient(state, directions[i])
        energies[(i,)] = float(result["dissipation_power"])
        if result["max_interior_mass_residual"] > 1e-10 * max(result["max_edge_flow"], 1e-300):
            raise RuntimeError("interior node mass conservation failed")
    K = np.zeros((3, 3), dtype=float)
    scale = state.network.viscosity / abs(np.linalg.det(state.cell))
    for i in range(3):
        K[i, i] = scale * energies[(i,)]
    for i in range(3):
        for j in range(i + 1, 3):
            gsum = directions[i] + directions[j]
            e_sum = solve_pressure_gradient(state, gsum)["dissipation_power"]
            K[i, j] = K[j, i] = 0.5 * scale * (e_sum - energies[(i,)] - energies[(j,)])
    K = 0.5 * (K + K.T)
    eigenvalues = np.linalg.eigvalsh(K)
    if eigenvalues[0] < -1e-10 * max(float(eigenvalues[-1]), 1e-300):
        raise RuntimeError(f"network energy produced non-PSD K; eigenvalues={eigenvalues}")
    return K
