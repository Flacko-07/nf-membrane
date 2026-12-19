"""Small PyTorch graph models with explicit rotation behavior.

No PyG/e3nn dependency is used. The invariant MLPs only see scalar channels;
equivariant outputs are built from vectors and dyads rather than coordinates in
an arbitrary Cartesian frame.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from .pore_network import PoreState

PERMEABILITY_SCALE_M2 = 1e-16


@dataclass
class GraphBatch:
    node_features: torch.Tensor       # N x node_channels, invariant scalars
    edge_index: torch.Tensor          # 2 x (2E), directed arcs
    edge_features: torch.Tensor      # (2E) x edge_channels, invariant scalars
    edge_directions: torch.Tensor    # (2E) x 3, polar vectors
    node_graph: torch.Tensor         # N, graph id per node
    edge_graph: torch.Tensor         # 2E, graph id per arc
    num_graphs: int

    def to(self, device: torch.device | str) -> "GraphBatch":
        return GraphBatch(**{
            key: (value.to(device) if isinstance(value, torch.Tensor) else value)
            for key, value in self.__dict__.items()
        })


def batch_graphs(states: list[PoreState], *, view: str = "current", device: str = "cpu") -> GraphBatch:
    """Batch disjoint graphs, duplicating each physical edge in both directions."""
    if not states:
        raise ValueError("at least one graph state is required")
    if view not in {"current", "reference"}:
        raise ValueError("view must be 'current' or 'reference'")
    node_x, edge_attr, edge_vec, edge_index, node_graph, edge_graph = [], [], [], [], [], []
    offset = 0
    for graph_id, state in enumerate(states):
        if view == "reference":
            state = state.network.deform(np.eye(3))
        n = len(state.positions)
        edges = state.network.edges
        directed = np.concatenate((edges, edges[:, ::-1]), axis=0)
        vectors = state.edge_vectors / state.edge_lengths[:, None]
        directions = np.concatenate((vectors, -vectors), axis=0)
        features = np.concatenate((state.edge_features, state.edge_features), axis=0)
        node_x.append(state.node_features)
        edge_attr.append(features)
        edge_vec.append(directions)
        edge_index.append((directed + offset).T)
        node_graph.append(np.full(n, graph_id, dtype=np.int64))
        edge_graph.append(np.full(2 * len(edges), graph_id, dtype=np.int64))
        offset += n
    return GraphBatch(
        node_features=torch.as_tensor(np.concatenate(node_x), dtype=torch.float32, device=device),
        edge_index=torch.as_tensor(np.concatenate(edge_index, axis=1), dtype=torch.long, device=device),
        edge_features=torch.as_tensor(np.concatenate(edge_attr), dtype=torch.float32, device=device),
        edge_directions=torch.as_tensor(np.concatenate(edge_vec), dtype=torch.float32, device=device),
        node_graph=torch.as_tensor(np.concatenate(node_graph), dtype=torch.long, device=device),
        edge_graph=torch.as_tensor(np.concatenate(edge_graph), dtype=torch.long, device=device),
        num_graphs=len(states),
    )


def _mlp(input_dim: int, output_dim: int, hidden: int) -> nn.Sequential:
    return nn.Sequential(nn.Linear(input_dim, hidden), nn.SiLU(), nn.Linear(hidden, output_dim))


class ScalarMPNN(nn.Module):
    """Conventional invariant message-passing baseline, predicts k I."""

    def __init__(self, node_dim: int = 2, edge_dim: int = 4, hidden: int = 48, layers: int = 3):
        super().__init__()
        self.encoder = _mlp(node_dim, hidden, hidden)
        self.message = nn.ModuleList([_mlp(2 * hidden + edge_dim, hidden, hidden) for _ in range(layers)])
        self.update = nn.ModuleList([_mlp(2 * hidden, hidden, hidden) for _ in range(layers)])
        self.norm = nn.ModuleList([nn.LayerNorm(hidden) for _ in range(layers)])
        self.readout = _mlp(hidden, 1, hidden)

    def encode(self, graph: GraphBatch) -> torch.Tensor:
        h = self.encoder(graph.node_features)
        src, dst = graph.edge_index
        for message_net, update_net, norm in zip(self.message, self.update, self.norm):
            message = message_net(torch.cat((h[src], h[dst], graph.edge_features), dim=1))
            aggregate = torch.zeros_like(h).index_add(0, dst, message)
            degree = torch.zeros((len(h), 1), dtype=h.dtype, device=h.device).index_add(
                0, dst, torch.ones((len(dst), 1), dtype=h.dtype, device=h.device))
            h = norm(h + update_net(torch.cat((h, aggregate / degree.clamp_min(1.0)), dim=1)))
        return h

    def forward(self, graph: GraphBatch) -> torch.Tensor:
        h = self.encode(graph)
        pooled = torch.zeros((graph.num_graphs, h.shape[1]), dtype=h.dtype, device=h.device).index_add(
            0, graph.node_graph, h)
        count = torch.zeros((graph.num_graphs, 1), dtype=h.dtype, device=h.device).index_add(
            0, graph.node_graph, torch.ones((len(h), 1), dtype=h.dtype, device=h.device))
        pooled = pooled / count.clamp_min(1.0)
        return F.softplus(self.readout(pooled)[:, 0])

    def permeability_tensor(self, graph: GraphBatch) -> torch.Tensor:
        scalar = self(graph) * PERMEABILITY_SCALE_M2
        eye = torch.eye(3, dtype=scalar.dtype, device=scalar.device)
        return scalar[:, None, None] * eye[None, :, :]


class EquivariantMPNN(ScalarMPNN):
    """Invariant scalar messages with an exactly SO(3)-equivariant K readout."""

    def __init__(self, node_dim: int = 2, edge_dim: int = 4, hidden: int = 48, layers: int = 3):
        super().__init__(node_dim, edge_dim, hidden, layers)
        self.iso_readout = _mlp(hidden, 1, hidden)
        self.edge_readout = _mlp(2 * hidden + edge_dim, 1, hidden)

    def forward(self, graph: GraphBatch) -> torch.Tensor:
        h = self.encode(graph)
        pooled = _mean_pool(h, graph.node_graph, graph.num_graphs)
        isotropic = F.softplus(self.iso_readout(pooled)[:, 0]) + 1e-4
        src, dst = graph.edge_index
        gate = F.softplus(self.edge_readout(torch.cat((h[src], h[dst], graph.edge_features), dim=1))[:, 0])
        directions = graph.edge_directions
        dyad = directions[:, :, None] * directions[:, None, :]
        weighted = gate[:, None, None] * dyad
        tensor = torch.zeros((graph.num_graphs, 3, 3), dtype=h.dtype, device=h.device).index_add(
            0, graph.edge_graph, weighted)
        edge_count = torch.zeros((graph.num_graphs, 1), dtype=h.dtype, device=h.device).index_add(
            0, graph.edge_graph, torch.ones((len(gate), 1), dtype=h.dtype, device=h.device))
        tensor = tensor / edge_count.clamp_min(1.0)[:, :, None]
        eye = torch.eye(3, dtype=h.dtype, device=h.device)
        return (isotropic[:, None, None] * eye[None] + tensor) * PERMEABILITY_SCALE_M2

    def permeability_tensor(self, graph: GraphBatch) -> torch.Tensor:
        return self(graph)


class TensorialMPNN(EquivariantMPNN):
    """Equivariant message passing with explicit symmetric rank-2 node states.

    Tensor states are built and propagated from edge dyads. Invariant tensor
    contractions condition scalar edge gates, and the SPD graph readout is a
    positive isotropic term plus non-negative dyadic contributions.
    """

    def __init__(self, node_dim: int = 2, edge_dim: int = 4, hidden: int = 48, layers: int = 3):
        super().__init__(node_dim, edge_dim, hidden, layers)
        self.tensor_message = nn.ModuleList([_mlp(2 * hidden + edge_dim, 1, hidden) for _ in range(layers)])
        self.tensor_edge_readout = _mlp(2 * hidden + edge_dim + 4, 1, hidden)

    def _node_tensor_states(self, graph: GraphBatch, h: torch.Tensor) -> torch.Tensor:
        src, dst = graph.edge_index
        tensor_state = torch.zeros((len(h), 3, 3), dtype=h.dtype, device=h.device)
        identity = torch.eye(3, dtype=h.dtype, device=h.device)
        dyad = graph.edge_directions[:, :, None] * graph.edge_directions[:, None, :]
        trace_free_dyad = dyad - identity[None] / 3.0
        degree = torch.zeros((len(h), 1), dtype=h.dtype, device=h.device).index_add(
            0, dst, torch.ones((len(dst), 1), dtype=h.dtype, device=h.device)).clamp_min(1.0)
        for tensor_net in self.tensor_message:
            pair = torch.cat((h[src], h[dst], graph.edge_features), dim=1)
            gate = torch.sigmoid(tensor_net(pair)[:, 0])
            # Both terms are second-order tensors in the same spatial frame.
            tensor_message = gate[:, None, None] * trace_free_dyad + 0.1 * tensor_state[src]
            aggregate_tensor = torch.zeros_like(tensor_state).index_add(0, dst, tensor_message) / degree[:, :, None]
            tensor_state = 0.5 * tensor_state + aggregate_tensor
        return tensor_state

    def forward(self, graph: GraphBatch) -> torch.Tensor:
        # Preserve the scalar invariant encoder, then pass rank-2 states through
        # the graph and feed only tensor invariants into the equivariant readout.
        h = super().encode(graph)
        tensor_state = self._node_tensor_states(graph, h)
        norm = torch.linalg.matrix_norm(tensor_state, ord="fro", dim=(-2, -1), keepdim=False)
        src, dst = graph.edge_index
        u = graph.edge_directions
        projection_src = torch.einsum("ei,eij,ej->e", u, tensor_state[src], u)
        projection_dst = torch.einsum("ei,eij,ej->e", u, tensor_state[dst], u)
        edge_input = torch.cat((h[src], h[dst], graph.edge_features,
                                norm[src, None], norm[dst, None],
                                projection_src[:, None], projection_dst[:, None]), dim=1)
        gate = F.softplus(self.tensor_edge_readout(edge_input)[:, 0])
        dyad = u[:, :, None] * u[:, None, :]
        weighted = gate[:, None, None] * dyad
        tensor = torch.zeros((graph.num_graphs, 3, 3), dtype=h.dtype, device=h.device).index_add(
            0, graph.edge_graph, weighted)
        edge_count = torch.zeros((graph.num_graphs, 1), dtype=h.dtype, device=h.device).index_add(
            0, graph.edge_graph, torch.ones((len(gate), 1), dtype=h.dtype, device=h.device))
        tensor = tensor / edge_count.clamp_min(1.0)[:, :, None]
        pooled = _mean_pool(h, graph.node_graph, graph.num_graphs)
        isotropic = F.softplus(self.iso_readout(pooled)[:, 0]) + 1e-4
        eye = torch.eye(3, dtype=h.dtype, device=h.device)
        return (isotropic[:, None, None] * eye[None] + tensor) * PERMEABILITY_SCALE_M2


def _mean_pool(h: torch.Tensor, graph_index: torch.Tensor, count: int) -> torch.Tensor:
    pooled = torch.zeros((count, h.shape[1]), dtype=h.dtype, device=h.device).index_add(0, graph_index, h)
    n = torch.zeros((count, 1), dtype=h.dtype, device=h.device).index_add(
        0, graph_index, torch.ones((len(h), 1), dtype=h.dtype, device=h.device))
    return pooled / n.clamp_min(1.0)
