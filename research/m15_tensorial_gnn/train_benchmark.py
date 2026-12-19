"""Train deterministic synthetic graph baselines and write held-out results."""
from __future__ import annotations

import csv
import ctypes
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

from .data import Example, examples_for_split, generate_examples, grouped_split, save_dataset
from .mechanics import is_rotation
from .models import (
    PERMEABILITY_SCALE_M2,
    EquivariantMPNN,
    ScalarMPNN,
    TensorialMPNN,
    batch_graphs,
)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "results" / "m15"
SEED = 1515


def metric_rows(predictions: np.ndarray, truth: np.ndarray) -> dict[str, float]:
    error = predictions - truth
    norm = float(np.sqrt(np.mean(truth**2)))
    return {
        "tensor_rmse_normalized": float(np.sqrt(np.mean(error**2))),
        "tensor_relative_rmse": float(np.sqrt(np.mean(error**2)) / max(norm, 1e-15)),
        "trace_mean_relative_rmse": float(
            np.sqrt(np.mean((np.trace(predictions, axis1=1, axis2=2) - np.trace(truth, axis1=1, axis2=2))**2))
            / max(float(np.sqrt(np.mean(np.trace(truth, axis1=1, axis2=2)**2))), 1e-15)
        ),
    }


def parent_bootstrap_ci(examples: list[Example], predictions: np.ndarray, truth: np.ndarray,
                        *, seed: int, replicates: int = 1000) -> dict[str, float]:
    """Cluster bootstrap by parent network; deformation variants stay grouped."""
    parent_ids = sorted({e.parent_id for e in examples})
    by_parent = {pid: np.asarray([i for i, e in enumerate(examples) if e.parent_id == pid], dtype=int)
                 for pid in parent_ids}
    rng = np.random.default_rng(seed)
    scores = np.empty(replicates)
    for b in range(replicates):
        drawn = rng.choice(parent_ids, size=len(parent_ids), replace=True)
        idx = np.concatenate([by_parent[pid] for pid in drawn])
        scores[b] = metric_rows(predictions[idx], truth[idx])["tensor_relative_rmse"]
    return {"replicates": replicates, "parent_clusters": len(parent_ids),
            "relative_tensor_rmse_p2_5": float(np.quantile(scores, 0.025)),
            "relative_tensor_rmse_median": float(np.quantile(scores, 0.5)),
            "relative_tensor_rmse_p97_5": float(np.quantile(scores, 0.975)),
            "uncertainty_type": "cluster bootstrap over held-out synthetic parent graphs"}


def peak_resident_bytes() -> int | None:
    """Return process peak RSS using the host API, without an extra dependency."""
    if os.name == "nt":
        from ctypes import wintypes
        class MemoryCounters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        counters = MemoryCounters()
        counters.cb = ctypes.sizeof(counters)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        kernel.GetCurrentProcess.argtypes = []
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(MemoryCounters), wintypes.DWORD]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        process = kernel.GetCurrentProcess()
        ok = psapi.GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb)
        return int(counters.PeakWorkingSetSize) if ok else None
    try:
        import resource
        rss = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        return rss if sys.platform == "darwin" else rss * 1024
    except (ImportError, AttributeError):
        return None


def train_one(name: str, model: torch.nn.Module, train_graph, val_graph,
              y_train: torch.Tensor, y_val: torch.Tensor, *, epochs: int = 120) -> dict[str, object]:
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-5)
    best_loss = float("inf")
    best_epoch = 0
    best_state = None
    patience, stale = 18, 0
    started = time.perf_counter()
    history = []
    for epoch in range(1, epochs + 1):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        pred = model.permeability_tensor(train_graph) / PERMEABILITY_SCALE_M2
        if pred.ndim == 1:
            pred = pred[:, None, None] * torch.eye(3, dtype=pred.dtype, device=pred.device)[None]
        loss = torch.mean((pred - y_train) ** 2)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=10.0)
        optimizer.step()

        model.eval()
        with torch.no_grad():
            val_pred = model.permeability_tensor(val_graph) / PERMEABILITY_SCALE_M2
            if val_pred.ndim == 1:
                val_pred = val_pred[:, None, None] * torch.eye(3, dtype=val_pred.dtype, device=val_pred.device)[None]
            val_loss = float(torch.mean((val_pred - y_val) ** 2).cpu())
        history.append({"epoch": epoch, "train_mse": float(loss.detach().cpu()), "validation_mse": val_loss})
        if val_loss < best_loss - 1e-8:
            best_loss, best_epoch, stale = val_loss, epoch, 0
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
        else:
            stale += 1
        if stale >= patience:
            break
    if best_state is None:
        raise RuntimeError(f"{name} did not produce a finite validation checkpoint")
    model.load_state_dict(best_state)
    return {
        "name": name, "best_epoch": best_epoch, "epochs_run": len(history),
        "best_validation_mse_normalized": best_loss,
        "training_seconds": time.perf_counter() - started,
        "history": history,
    }


def _predict(model, graph) -> np.ndarray:
    model.eval()
    with torch.no_grad():
        pred = model.permeability_tensor(graph) / PERMEABILITY_SCALE_M2
        if pred.ndim == 1:
            pred = pred[:, None, None] * torch.eye(3, dtype=pred.dtype, device=pred.device)[None]
    return pred.cpu().numpy()


def check_rotation_laws(model, example: Example, *, tolerance: float = 2e-5) -> dict[str, float]:
    rng = np.random.default_rng(SEED + 7)
    raw = rng.normal(size=(3, 3))
    Q, _ = np.linalg.qr(raw)
    Q = Q @ np.diag(np.sign(np.diag(np.linalg.qr(raw)[1])))
    if np.linalg.det(Q) < 0:
        Q[:, -1] *= -1
    if not is_rotation(Q):
        raise AssertionError("rotation construction failed")
    rotated_state = example.current.network.deform(Q @ example.F)
    before = _predict(model, batch_graphs([example.current]))[0]
    after = _predict(model, batch_graphs([rotated_state]))[0]
    expected = Q @ before @ Q.T
    abs_error = float(np.max(np.abs(after - expected)))
    scale = max(float(np.max(np.abs(expected))), 1e-10)
    rel_error = abs_error / scale
    if rel_error > tolerance:
        raise AssertionError(f"rotation equivariance error {rel_error:.3e} exceeds {tolerance:.3e}")
    return {"max_abs_error_normalized": abs_error, "max_relative_error": rel_error}


def main() -> None:
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    device = torch.device("cpu")
    peak_rss_at_start = peak_resident_bytes()
    OUTPUT.mkdir(parents=True, exist_ok=True)

    examples = generate_examples(parents=48, seed=SEED, nodes_per_axis=4)
    split = grouped_split(examples, seed=SEED + 1)
    save_dataset(examples, split, OUTPUT, seed=SEED, nodes_per_axis=4)
    split_examples = {name: examples_for_split(examples, split, name)
                      for name in ("train", "validation", "test")}
    # The reference and current deformation states of each parent are kept in
    # one partition, so no variant of a test topology leaks into training.
    for left, ids_left in split.items():
        for right, ids_right in split.items():
            if left < right and set(ids_left) & set(ids_right):
                raise RuntimeError("parent graph leakage detected")

    batches = {name: batch_graphs([e.current for e in rows], device=str(device))
               for name, rows in split_examples.items()}
    targets = {name: torch.as_tensor(np.asarray([e.permeability for e in rows]) / PERMEABILITY_SCALE_M2,
                                     dtype=torch.float32, device=device)
               for name, rows in split_examples.items()}
    factories = {
        "conventional_scalar_mpnn": lambda: ScalarMPNN(hidden=48, layers=3),
        "equivariant_tensor_mpnn": lambda: EquivariantMPNN(hidden=48, layers=3),
        "tensorial_mpnn": lambda: TensorialMPNN(hidden=48, layers=3),
    }
    training = {}
    predictions = {}
    prediction_spread = {}
    model_members = {}
    for i, (name, factory) in enumerate(factories.items()):
        repeats = 3 if name == "tensorial_mpnn" else 1
        member_records, member_predictions, members = [], [], []
        for replicate in range(repeats):
            torch.manual_seed(SEED + 10 * i + replicate)
            model = factory().to(device)
            record = train_one(name, model, batches["train"], batches["validation"],
                               targets["train"], targets["validation"])
            record["ensemble_member_seed"] = SEED + 10 * i + replicate
            member_records.append(record)
            member_predictions.append(_predict(model, batches["test"]))
            members.append(model)
        model_members[name] = members
        stack = np.stack(member_predictions, axis=0)
        predictions[name] = np.mean(stack, axis=0)
        prediction_spread[name] = np.std(stack, axis=0, ddof=1) if repeats > 1 else np.zeros_like(stack[0])
        training[name] = {
            "ensemble_member_count": repeats,
            "members": [{k: v for k, v in record.items() if k != "history"} for record in member_records],
            "training_curves": {f"member_{j}": record["history"] for j, record in enumerate(member_records)},
        }
        if repeats > 1:
            selected = int(np.argmin([record["best_validation_mse_normalized"] for record in member_records]))
            selected_name = f"{name}_validation_selected"
            predictions[selected_name] = member_predictions[selected]
            prediction_spread[selected_name] = prediction_spread[name]
            training[name]["validation_selected_member_index"] = selected
            training[name]["validation_selection_rule"] = "lowest validation MSE; test set not used for selection"

    y_test = targets["test"].cpu().numpy()
    metrics = {name: metric_rows(pred, y_test) for name, pred in predictions.items()}
    bootstrap = {name: parent_bootstrap_ci(split_examples["test"], pred, y_test, seed=SEED + i)
                 for i, (name, pred) in enumerate(predictions.items())}
    scalar_oracle = np.trace(y_test, axis1=1, axis2=2)[:, None, None] / 3.0 * np.eye(3)[None]
    metrics["isotropic_projection_oracle_not_predictive"] = metric_rows(scalar_oracle, y_test)
    eigen_min = {name: float(np.min(np.linalg.eigvalsh(pred))) for name, pred in predictions.items()}
    equivariance = {
        name: [check_rotation_laws(member, split_examples["test"][0]) for member in model_members[name]]
        for name in ("equivariant_tensor_mpnn", "tensorial_mpnn")
    }

    # Synthetic distribution shift: new parent topologies, larger throats and
    # stronger transverse compaction than the training states.
    ood_examples = []
    rng = np.random.default_rng(SEED + 80)
    from .data import random_rotation
    from .pore_network import cubic_network, effective_permeability
    for i in range(8):
        network = cubic_network(seed=SEED + 900 + i, parent_id=f"ood-parent-{i:03d}",
                                radius=1.15e-7, anisotropy=tuple(np.exp(rng.uniform(-0.45, 0.45, 3))),
                                diagonal_probability=0.2)
        F_ood = random_rotation(rng) @ np.diag([1.0, 0.82, 0.64])
        state = network.deform(F_ood)
        ood_examples.append(Example(f"ood-{i:03d}", network.parent_id, "shifted_large_pore_compaction",
                                    F_ood, network.deform(np.eye(3)), state, effective_permeability(state)))
    ood_graph = batch_graphs([e.current for e in ood_examples], device=str(device))
    y_ood = np.asarray([e.permeability for e in ood_examples]) / PERMEABILITY_SCALE_M2
    ood_metrics = {}
    for name, members in model_members.items():
        member_preds = np.stack([_predict(member, ood_graph) for member in members], axis=0)
        ood_metrics[name] = {
            **metric_rows(np.mean(member_preds, axis=0), y_ood),
            "ensemble_mean_prediction_std_normalized": float(np.mean(np.std(member_preds, axis=0, ddof=1))) if len(members) > 1 else 0.0,
            "classification": "synthetic topology and deformation distribution shift; not experimental extrapolation",
        }
        if len(members) > 1:
            best = training[name]["validation_selected_member_index"]
            ood_metrics[f"{name}_validation_selected"] = {
                **metric_rows(member_preds[best], y_ood),
                "ensemble_mean_prediction_std_normalized": float(np.mean(np.std(member_preds, axis=0, ddof=1))),
                "classification": "synthetic topology and deformation distribution shift; member selected on validation only",
            }

    pred_path = OUTPUT / "test_predictions.csv"
    with pred_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["sample_id", "parent_id", "state", "model", "K00_m2", "K11_m2", "K22_m2",
                         "K01_m2", "K02_m2", "K12_m2", "truth_K00_m2", "truth_K11_m2", "truth_K22_m2",
                         "truth_K01_m2", "truth_K02_m2", "truth_K12_m2",
                         "ensemble_std_K00_m2", "ensemble_std_K11_m2", "ensemble_std_K22_m2",
                         "ensemble_std_K01_m2", "ensemble_std_K02_m2", "ensemble_std_K12_m2"])
        for idx, example in enumerate(split_examples["test"]):
            truth = example.permeability
            true_components = [truth[0, 0], truth[1, 1], truth[2, 2], truth[0, 1], truth[0, 2], truth[1, 2]]
            for name, pred in predictions.items():
                value = pred[idx] * PERMEABILITY_SCALE_M2
                spread = prediction_spread[name][idx] * PERMEABILITY_SCALE_M2
                writer.writerow([example.sample_id, example.parent_id, example.state_name, name,
                                 value[0, 0], value[1, 1], value[2, 2], value[0, 1], value[0, 2], value[1, 2],
                                 *true_components,
                                 spread[0, 0], spread[1, 1], spread[2, 2], spread[0, 1], spread[0, 2], spread[1, 2]])

    try:
        import scipy
        scipy_version = scipy.__version__
    except ImportError:
        scipy_version = None
    result = {
        "milestone": "M15 synthetic tensorial graph learning benchmark",
        "classification": "synthetic; not experimental membrane validation",
        "seed": SEED,
        "environment": {
            "python": platform.python_version(), "numpy": np.__version__,
            "torch": torch.__version__, "scipy": scipy_version,
            "device": str(device), "cuda_available": torch.cuda.is_available(),
            "torch_num_threads": torch.get_num_threads(),
            "platform": platform.platform(), "processor": platform.processor(),
            "process_peak_rss_bytes": peak_resident_bytes(),
            "peak_rss_before_dataset_bytes": peak_rss_at_start,
        },
        "dataset": {
            "parent_graphs": len(split["train"]) + len(split["validation"]) + len(split["test"]),
            "samples": len(examples), "test_parent_count": len(split["test"]),
            "topology_group_split": split,
            "test_parent_ids_disjoint_from_training": not bool(set(split["test"]) & set(split["train"])),
            "output_npz": "synthetic_pore_benchmark.npz",
        },
        "model_metrics_normalized_K": metrics,
        "parent_bootstrap_uncertainty": bootstrap,
        "synthetic_distribution_shift_metrics_normalized_K": ood_metrics,
        "ensemble_prediction_std_mean_normalized_K": {
            name: float(np.mean(value)) for name, value in prediction_spread.items()
        },
        "minimum_predicted_tensor_eigenvalue_normalized": eigen_min,
        "rotation_equivariance": equivariance,
        "training": training,
        "training_configuration": {
            "optimizer": "AdamW", "learning_rate": 0.002, "weight_decay": 1e-5,
            "maximum_epochs_per_member": 120, "early_stopping_patience": 18,
            "gradient_clip_norm": 10.0, "hidden_channels": 48, "message_passing_layers": 3,
            "training_batching": "full disjoint-graph batch; no minibatch sampling",
            "precision": "float32 neural network; float64 NumPy pore-network ground truth",
            "bootstrap_parent_replicates": 1000,
            "seed_ensemble_members": 3,
        },
        "model_comparison_limit": (
            "The conventional scalar MPNN is an isotropic transport baseline. The tensor models see affine-deformed "
            "synthetic graphs. M2 is not calibrated or invoked; the oracle isotropic projection only quantifies "
            "anisotropy lost by a scalar tensor and is not a predictive M2 result."
        ),
        "no_experimental_nf_ro_data_used": True,
        "prediction_csv": "test_predictions.csv",
    }
    with (OUTPUT / "benchmark_results.json").open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"metrics": metrics, "equivariance": equivariance, "test_samples": len(split_examples["test"])}, indent=2))


if __name__ == "__main__":
    main()
