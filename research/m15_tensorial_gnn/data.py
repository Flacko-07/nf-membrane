"""Deterministic synthetic pore graphs and leakage-safe grouped splits."""
from __future__ import annotations

from dataclasses import dataclass, replace
import json
from pathlib import Path

import numpy as np

from .pore_network import PoreNetwork, PoreState, cubic_network, effective_permeability


@dataclass(frozen=True)
class Example:
    sample_id: str
    parent_id: str
    state_name: str
    F: np.ndarray
    reference: PoreState
    current: PoreState
    permeability: np.ndarray


def random_rotation(rng: np.random.Generator) -> np.ndarray:
    """Haar-like proper rotation from QR of a seeded Gaussian matrix."""
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q @ np.diag(np.sign(np.diag(r)))
    if np.linalg.det(q) < 0:
        q[:, -1] *= -1
    return q


def generate_examples(*, parents: int = 48, seed: int = 1501, nodes_per_axis: int = 4) -> list[Example]:
    """Generate four deformation/history states for each independent graph.

    No project experiment is used. Each parent is an independent synthetic
    topology/material realization. All variants remain in the same split group.
    """
    if parents < 10:
        raise ValueError("at least ten parents are required for grouped train/validation/test splits")
    rng = np.random.default_rng(seed)
    diagonal_states = [
        ("reference", np.diag([1.0, 1.0, 1.0])),
        ("anisotropic_load", np.diag([1.08, 0.96, 0.94])),
        ("transverse_compaction", np.diag([0.96, 0.93, 0.86])),
        ("post_compaction_unloaded", np.diag([1.0, 1.0, 1.0])),
    ]
    examples: list[Example] = []
    for parent in range(parents):
        pid = f"synthetic-parent-{parent:04d}"
        axis_scales = tuple(np.exp(rng.uniform(-0.35, 0.35, size=3)))
        network = cubic_network(
            seed=seed * 1009 + parent,
            parent_id=pid,
            nodes_per_axis=nodes_per_axis,
            radius=float(7.0e-8 * np.exp(rng.uniform(-0.16, 0.16))),
            anisotropy=axis_scales,
            diagonal_probability=float(rng.uniform(0.04, 0.22)),
        )
        history = np.ones(len(network.edges), dtype=float)
        n_loss = max(1, int(round(0.08 * len(history))))
        history[rng.choice(len(history), size=n_loss, replace=False)] = 0.35
        damaged_network = replace(network, history_factor=history)
        for state_index, (state_name, D) in enumerate(diagonal_states):
            current_network = network
            if state_index >= 2:
                # The damaged graph persists when F returns to I, making the
                # irreversible-versus-affine-reversible distinction explicit.
                current_network = damaged_network
            Q = random_rotation(rng)
            F = Q @ D
            reference = current_network.deform(np.eye(3))
            current = current_network.deform(F)
            K = effective_permeability(current)
            examples.append(Example(
                sample_id=f"{pid}-{state_name}", parent_id=pid, state_name=state_name,
                F=F, reference=reference, current=current, permeability=K,
            ))
    return examples


def grouped_split(examples: list[Example], *, seed: int = 1502,
                  train_fraction: float = 2/3, validation_fraction: float = 1/6) -> dict[str, list[str]]:
    """Split whole parent networks; all deformations of a parent stay together."""
    if train_fraction <= 0.0 or validation_fraction <= 0.0 or train_fraction + validation_fraction >= 1.0:
        raise ValueError("split fractions must be positive and sum to less than one")
    parents = sorted({e.parent_id for e in examples})
    rng = np.random.default_rng(seed)
    rng.shuffle(parents)
    n_train = int(np.floor(train_fraction * len(parents)))
    n_val = int(np.floor(validation_fraction * len(parents)))
    groups = {
        "train": sorted(parents[:n_train]),
        "validation": sorted(parents[n_train:n_train + n_val]),
        "test": sorted(parents[n_train + n_val:]),
    }
    if any(not values for values in groups.values()):
        raise ValueError("each split must contain at least one parent graph")
    flat = [p for v in groups.values() for p in v]
    if len(flat) != len(set(flat)) or set(flat) != set(parents):
        raise RuntimeError("parent graph leakage or loss detected")
    return groups


def examples_for_split(examples: list[Example], split: dict[str, list[str]], name: str) -> list[Example]:
    allowed = set(split[name])
    return [e for e in examples if e.parent_id in allowed]


def save_dataset(examples: list[Example], split: dict[str, list[str]], output_dir: Path,
                 *, seed: int, nodes_per_axis: int) -> None:
    """Save compact arrays and provenance; no pickle or hidden external data."""
    output_dir.mkdir(parents=True, exist_ok=True)
    node_ptr, edge_ptr = [0], [0]
    fractional, edges, radii, history = [], [], [], []
    for example in examples:
        net = example.current.network
        fractional.append(net.fractional_positions)
        edges.append(net.edges + node_ptr[-1])
        radii.append(net.throat_radii)
        history.append(net.history_factor)
        node_ptr.append(node_ptr[-1] + len(net.fractional_positions))
        edge_ptr.append(edge_ptr[-1] + len(net.edges))
    np.savez_compressed(
        output_dir / "synthetic_pore_benchmark.npz",
        sample_id=np.asarray([e.sample_id for e in examples]),
        parent_id=np.asarray([e.parent_id for e in examples]),
        state_name=np.asarray([e.state_name for e in examples]),
        F=np.asarray([e.F for e in examples]),
        permeability_m2=np.asarray([e.permeability for e in examples]),
        node_ptr=np.asarray(node_ptr), edge_ptr=np.asarray(edge_ptr),
        fractional_positions=np.concatenate(fractional),
        edges=np.concatenate(edges),
        throat_radii_m=np.concatenate(radii),
        history_factor=np.concatenate(history),
    )
    manifest = {
        "dataset": "M15 synthetic pore-network benchmark",
        "classification": "synthetic; not experimental NF/RO morphology or validation",
        "seed": seed,
        "nodes_per_axis": nodes_per_axis,
        "sample_count": len(examples),
        "parent_graph_count": len(split["train"]) + len(split["validation"]) + len(split["test"]),
        "split_parent_ids": split,
        "split_sample_counts": {
            key: sum(e.parent_id in set(ids) for e in examples) for key, ids in split.items()
        },
        "ground_truth": "independent Kirchhoff pore-network solve with cylindrical Poiseuille edge conductances",
        "water_like_viscosity_Pa_s": 1e-3,
        "nominal_cell_side_m": 1e-6,
        "nominal_throat_radius_m": 7e-8,
        "edge_geometry_deformation": "length |F dX|; equal-area circular throat radius from J ||F^-T n0||",
        "synthetic_history": "state transverse_compaction applies a seeded 0.35 conductance multiplier to a random 8% of throats",
        "aqueous_experimental_data_used": False,
    }
    with (output_dir / "dataset_manifest.json").open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(manifest, indent=2) + "\n")
