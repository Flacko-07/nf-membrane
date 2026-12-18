"""Forward observation operators built on the verified NF membrane solvers.

All scenarios are synthetic and parameter choices are design assumptions. The
same layered Stack.step implementation and tolerances are used for M0/M1/M2.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np

import core.visco_compaction as vc
from membrane.compaction import kappa_max
from membrane.layered import Layer, Stack
from membrane.transport_models import to_lmh

OUT = ROOT / "results" / "m11"
MU_W = 8.9e-4
MAX_INNER = 500  # keep Stack.step's closure tolerance; allow the same solver to converge


@dataclass(frozen=True)
class Experiment:
    pressure_bar: float = 70.0
    ramp_s: float = 300.0
    hold_s: float = 1800.0
    unload_s: float = 300.0
    recovery_times_s: tuple[float, ...] = (60.0, 300.0, 1800.0, 7200.0)
    dt_s: float = 10.0
    initial_state: str = "fresh"


def make_stack(model: str, cells_per_layer: int = 1, scenario: dict | None = None) -> Stack:
    """Create controlled M0/M1/M2 scenarios, without fitting Davenport data."""
    if model not in {"M0", "M1", "M2"}:
        raise ValueError("model must be M0, M1 or M2")
    scenario = scenario or {}
    stiffness = float(scenario.get("support_stiffness_scale", 5.0))
    eta_d_scale = float(scenario.get("eta_D_scale", 1.0))
    eta_k_scale = float(scenario.get("eta_k_scale", 1.0))
    k0_scale = float(scenario.get("support_k0_scale", 1.0))
    if min(stiffness, eta_d_scale, eta_k_scale, k0_scale) <= 0.0:
        raise ValueError("scenario scale factors must be positive")

    visco = model in {"M1", "M2"}
    compaction = model == "M2"
    selective = vc.FullParams(
        1e8, 5e8, 5e7 if visco else 0.0, 2.5e8 if visco else 0.0,
        5e9 if visco else 2e8, 2e7,
        1e11 * eta_k_scale if compaction else float("inf"),
        kappa_max(0.10, 0.05))
    support = vc.FullParams(
        2e6 * stiffness, 1e7 * stiffness,
        1e6 * stiffness if visco else 0.0,
        5e6 * stiffness if visco else 0.0,
        2e8 * eta_d_scale, 5e5 * stiffness,
        2e10 * eta_k_scale if compaction else float("inf"),
        kappa_max(0.60, 0.30))
    return Stack([
        Layer("selective", 2e-7, cells_per_layer, selective, 0.10, 1e-18),
        Layer("support", 1e-4, cells_per_layer, support, 0.60,
              5e-16 * k0_scale),
    ], mu_w=MU_W)


def loaded_total_support_thickness(stack: Stack, state: dict) -> float:
    """Loaded support thickness [m], from current cell stretches and reference dX."""
    delta, _, _ = stack.geometry(state["lam"])
    support_slice = next(layer_slice for layer, layer_slice in zip(stack.layers, stack.slices)
                         if layer.name.lower() == "support")
    return float(np.sum(delta[support_slice]))


def loaded_local_axial_deformation(state: dict) -> np.ndarray:
    """Cell-wise loaded axial stretch lambda_z [-] from the mechanical solver."""
    return np.asarray(state["lam"], dtype=float).copy()


def loaded_water_permeance(stack: Stack, state: dict, pressure_pa: float) -> float:
    """Loaded hydraulic permeance q/dP [m/(s Pa)] from the layered flow solution."""
    if pressure_pa <= 0.0:
        raise ValueError("loaded permeance requires positive transmembrane pressure")
    return float(state["q"] / pressure_pa)


def pressure_hold_deformation_evolution(stack: Stack, states: list[dict]) -> list[float]:
    """Return support-thickness observations along a pressure hold."""
    return [loaded_total_support_thickness(stack, state) for state in states]


def unloaded_residual_thickness(stack: Stack, state: dict) -> float:
    """Residual post-unloading support thickness [m] in the current state."""
    return loaded_total_support_thickness(stack, state)


def unloaded_residual_permeance(stack: Stack, state: dict) -> float:
    """Frozen-geometry, infinitesimal-gradient Darcy permeance in residual state.

    This is the dP->0 transport limit from the current scalar Darcy resistance.
    The architecture cannot predict deformation caused by a finite probe itself.
    """
    return 1.0 / (stack.mu_w * stack.resistance(state))


def recovery_time_observations(stack: Stack, state: dict, times_s: tuple[float, ...],
                               dt_s: float) -> tuple[dict, list[dict]]:
    """Advance the committed internal state at zero pressure and sample recovery."""
    t_previous = 0.0
    observations, samples = {}, []
    for target in times_s:
        if target <= t_previous:
            raise ValueError("recovery times must be positive and strictly increasing")
        duration = target - t_previous
        n_steps = max(1, int(math.ceil(duration / dt_s)))
        dt = duration / n_steps
        for _ in range(n_steps):
            state, _ = _stack_step(stack, 0.0, dt, state)
        t_previous = float(target)
        sample = observe(stack, state, 0.0, "recovery", target)
        observations[float(target)] = sample
        samples.append(sample)
    return state, samples


def observe(stack: Stack, state: dict, pressure_pa: float, phase: str, time_s: float) -> dict:
    delta, _, permeability = stack.geometry(state["lam"])
    support_slice = next(sl for layer, sl in zip(stack.layers, stack.slices)
                         if layer.name.lower() == "support")
    support_hydraulic_resistance = float(np.sum(delta[support_slice] /
                                                permeability[support_slice]))
    layer_thickness = {layer.name: float(np.sum(delta[sl]))
                       for layer, sl in zip(stack.layers, stack.slices)}
    row = {
        "phase": phase,
        "time_s": float(time_s),
        "pressure_bar": float(pressure_pa / 1e5),
        "support_thickness_m": unloaded_residual_thickness(stack, state),
        "support_thickness_ratio": layer_thickness["support"] /
                                   next(x.H for x in stack.layers if x.name == "support"),
        "selective_thickness_m": layer_thickness["selective"],
        "local_axial_stretches": loaded_local_axial_deformation(state).tolist(),
        "kappa_support_mean": float(np.mean(state["kap"][next(
            sl for x, sl in zip(stack.layers, stack.slices) if x.name == "support")])),
        "loaded_permeance_lmh_bar": (to_lmh(loaded_water_permeance(stack, state, pressure_pa))
                                       if pressure_pa > 0.0 else None),
        "frozen_geometry_permeance_lmh_bar": to_lmh(unloaded_residual_permeance(stack, state)),
        "support_darcy_permeance_lmh_bar": to_lmh(
            1.0 / (stack.mu_w * support_hydraulic_resistance)),
    }
    return row


def _stack_step(stack: Stack, pressure_pa: float, dt_s: float, state: dict):
    return stack.step(pressure_pa, dt_s, state, max_inner=MAX_INNER)


def _advance_ramp(stack: Stack, state: dict, start_pa: float, end_pa: float,
                  duration_s: float, dt_s: float, phase: str, elapsed: float,
                  trajectory: list[dict]) -> tuple[dict, float]:
    if duration_s <= 0.0:
        state, _ = _stack_step(stack, end_pa, max(dt_s, 1e-9), state)
        elapsed += max(dt_s, 1e-9)
        trajectory.append(observe(stack, state, end_pa, phase, elapsed))
        return state, elapsed
    n_steps = max(1, int(math.ceil(duration_s / dt_s)))
    step_dt = duration_s / n_steps
    for i in range(1, n_steps + 1):
        pressure = start_pa + (end_pa - start_pa) * i / n_steps
        state, _ = _stack_step(stack, float(pressure), step_dt, state)
        elapsed += step_dt
        trajectory.append(observe(stack, state, pressure, phase, elapsed))
    return state, elapsed


def _run_once(stack: Stack, experiment: Experiment, state: dict) -> tuple[dict, dict]:
    if experiment.pressure_bar <= 0 or min(experiment.ramp_s, experiment.hold_s,
                                           experiment.unload_s) < 0 or experiment.dt_s <= 0:
        raise ValueError("pressure and dt must be positive; phase durations nonnegative")
    if tuple(sorted(set(experiment.recovery_times_s))) != experiment.recovery_times_s or \
            any(t <= 0 for t in experiment.recovery_times_s):
        raise ValueError("recovery times must be positive, unique and increasing")
    trajectory: list[dict] = []
    elapsed = 0.0
    pressure = experiment.pressure_bar * 1e5
    state, elapsed = _advance_ramp(stack, state, 0.0, pressure, experiment.ramp_s,
                                   experiment.dt_s, "loading", elapsed, trajectory)
    loaded = observe(stack, state, pressure, "loaded", elapsed)
    trajectory.append(loaded)
    hold_samples = [loaded]
    if experiment.hold_s > 0:
        targets = sorted(set([experiment.hold_s / 2.0, experiment.hold_s]))
        t_hold = 0.0
        for target in targets:
            duration = target - t_hold
            n_steps = max(1, int(math.ceil(duration / experiment.dt_s)))
            step_dt = duration / n_steps
            for _ in range(n_steps):
                state, _ = _stack_step(stack, pressure, step_dt, state)
                elapsed += step_dt
            t_hold = target
            row = observe(stack, state, pressure, "pressure_hold", elapsed)
            hold_samples.append(row)
            trajectory.append(row)
    state, elapsed = _advance_ramp(stack, state, pressure, 0.0, experiment.unload_s,
                                   experiment.dt_s, "unloading", elapsed, trajectory)
    unloaded = observe(stack, state, 0.0, "unloaded_residual", elapsed)
    trajectory.append(unloaded)
    state, recovery = recovery_time_observations(
        stack, state, experiment.recovery_times_s, experiment.dt_s)
    trajectory.extend(recovery)
    output = {"loaded": loaded, "pressure_hold": hold_samples,
              "unloaded_residual": unloaded, "recovery": recovery,
              "final_state": {k: np.asarray(v).tolist() if isinstance(v, np.ndarray) else v
                              for k, v in state.items()}}
    return state, {"observations": output, "trajectory": trajectory}


def simulate_experiment(model: str, experiment: Experiment, scenario: dict | None = None,
                        cells_per_layer: int = 1) -> dict:
    """Run load/hold/unload/recovery, passing each committed state forward."""
    stack = make_stack(model, cells_per_layer, scenario)
    state = stack.initial()
    if experiment.initial_state == "preconditioned":
        conditioning = Experiment(
            experiment.pressure_bar, experiment.ramp_s, experiment.hold_s,
            experiment.unload_s, (max(experiment.recovery_times_s),),
            experiment.dt_s, "fresh")
        state, _ = _run_once(stack, conditioning, state)
    elif experiment.initial_state != "fresh":
        raise ValueError("initial_state must be 'fresh' or 'preconditioned'")
    _, result = _run_once(stack, experiment, state)
    result.update({"model": model, "scenario": scenario or {},
                   "experiment": asdict(experiment)})
    return result


def feature_vector(result: dict, channels: tuple[str, ...] = (
        "loaded_support_ratio", "loaded_mean_axial_strain", "loaded_permeance",
        "hold_support_ratio", "unloaded_support_ratio", "unloaded_permeance",
        "recovery_support_ratio", "recovery_permeance")) -> tuple[list[str], np.ndarray]:
    """Select dimensionless design outputs for model and sensitivity comparisons."""
    obs = result["observations"]
    values: list[float] = []
    names: list[str] = []
    loaded = obs["loaded"]
    initial_ratio = 1.0
    if "loaded_support_ratio" in channels:
        names.append("loaded_support_ratio"); values.append(loaded["support_thickness_ratio"])
    if "loaded_mean_axial_strain" in channels:
        names.append("loaded_mean_axial_strain")
        values.append(float(np.mean(loaded["local_axial_stretches"]) - 1.0))
    if "loaded_permeance" in channels:
        names.append("loaded_permeance_LMH_bar"); values.append(float(loaded["loaded_permeance_lmh_bar"]))
    if "hold_support_ratio" in channels:
        sample = obs["pressure_hold"][-1]
        names.append("hold_end_support_ratio"); values.append(sample["support_thickness_ratio"])
    if "unloaded_support_ratio" in channels:
        sample = obs["unloaded_residual"]
        names.append("unloaded_support_ratio"); values.append(sample["support_thickness_ratio"])
    if "unloaded_permeance" in channels:
        sample = obs["unloaded_residual"]
        names.append("unloaded_frozen_geometry_permeance_LMH_bar")
        values.append(sample["frozen_geometry_permeance_lmh_bar"])
    if "recovery_support_ratio" in channels or "recovery_permeance" in channels:
        for sample in obs["recovery"]:
            suffix = f"t{sample['time_s']:g}s"
            if "recovery_support_ratio" in channels:
                names.append(f"recovery_support_ratio_{suffix}")
                values.append(sample["support_thickness_ratio"])
            if "recovery_permeance" in channels:
                names.append(f"recovery_frozen_geometry_permeance_LMH_bar_{suffix}")
                values.append(sample["frozen_geometry_permeance_lmh_bar"])
    del initial_ratio
    return names, np.asarray(values, dtype=float)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pressure-bar", type=float, default=110.0)
    parser.add_argument("--hold-s", type=float, default=3600.0)
    parser.add_argument("--dt-s", type=float, default=10.0)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    experiment = Experiment(args.pressure_bar, 300.0, args.hold_s, 300.0,
                            (60.0, 300.0, 1800.0, 7200.0), args.dt_s)
    scenario = {"support_stiffness_scale": 5.0, "eta_D_scale": 1.0,
                "eta_k_scale": 1.0, "support_k0_scale": 1.0}
    model_results = []
    for model in ("M0", "M1", "M2"):
        result = simulate_experiment(model, experiment, scenario)
        model_results.append(result)
        names, values = feature_vector(result)
        print(model, json.dumps(dict(zip(names, values.tolist())), sort_keys=True))
    with (OUT / "forward_model_trajectories.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["model", "phase", "time_s", "pressure_bar", "support_thickness_m",
                  "support_thickness_ratio", "selective_thickness_m", "local_axial_stretches",
                  "kappa_support_mean", "loaded_permeance_lmh_bar",
                  "frozen_geometry_permeance_lmh_bar", "support_darcy_permeance_lmh_bar"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for model, result in zip(("M0", "M1", "M2"), model_results):
            for row in result["trajectory"]:
                writer.writerow({**row, "model": model,
                                 "local_axial_stretches": json.dumps(row["local_axial_stretches"])})
    print(f"Saved synthetic trajectories to {OUT / 'forward_model_trajectories.csv'}")


if __name__ == "__main__":
    main()
