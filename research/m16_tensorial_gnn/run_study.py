"""Run M16 synthetic shift, sensitivity, deformation and coupling benchmarks."""
from __future__ import annotations

import json
import platform
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

from membrane.layered import Layer, Stack
from core.visco_compaction import FullParams
from research.m15_tensorial_gnn.data import generate_examples, grouped_split, examples_for_split
from research.m15_tensorial_gnn.models import (ScalarMPNN, EquivariantMPNN, TensorialMPNN,
    PERMEABILITY_SCALE_M2, batch_graphs)
from research.m15_tensorial_gnn.train_benchmark import train_one, _predict
from research.m15_tensorial_gnn.pore_network import cubic_network, effective_permeability
from .deformation import affine_graph, nonaffine_graph, damage
from .transport import spatial_to_reference, reference_to_spatial, darcy_flux, piola_flux, reference_flux

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "m16"
SEED = 1601


def metric_rows(pred: np.ndarray, truth: np.ndarray) -> dict[str, object]:
    e = pred - truth
    rmse = float(np.sqrt(np.mean(e * e)))
    rel = rmse / max(float(np.sqrt(np.mean(truth * truth))), 1e-30)
    pe, te = np.linalg.eigvalsh(0.5 * (pred + np.swapaxes(pred, -1, -2))), np.linalg.eigvalsh(truth)
    ev_rel = np.abs(pe - te) / np.maximum(np.abs(te), 1e-30)
    angles = []
    for a, b in zip(pred, truth):
        val, vec = np.linalg.eigh(a); tv, tvec = np.linalg.eigh(b)
        if tv[-1] > 1.05 * tv[-2] and val[-1] > 0:
            c = np.clip(abs(float(vec[:, -1] @ tvec[:, -1])), 0.0, 1.0)
            angles.append(float(np.degrees(np.arccos(c))))
    return {"samples": int(len(truth)), "absolute_tensor_rmse_m2": rmse,
            "relative_tensor_rmse": float(rel), "eigenvalue_relative_abs_mean": float(np.mean(ev_rel)),
            "principal_direction_error_deg_mean_non_degenerate": float(np.mean(angles)) if angles else None,
            "direction_samples_non_degenerate": len(angles),
            "predicted_min_eigenvalue_m2": float(pe.min()),
            "uncertainty": "ensemble standard deviation across the three tensorial members; zero for single models"}


def rotate(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q @ np.diag(np.sign(np.diag(r)))
    if np.linalg.det(q) < 0: q[:, -1] *= -1
    return q


def make_shift(name: str, seed: int, n: int, radius: float, diagonal: float,
               anisotropy: tuple[float, float, float], side: float = 1e-6,
               bimodal: bool = False, orientation_rotate: bool = False):
    rows = []
    for i in range(6):
        net = cubic_network(seed=seed + i, parent_id=f"{name}-parent-{i:02d}",
            nodes_per_axis=n, side_length=side, radius=radius,
            diagonal_probability=diagonal, anisotropy=anisotropy)
        if bimodal:
            h = net.throat_radii.copy()
            h[::2] *= 0.45; h[1::2] *= 1.8
            net = replace(net, throat_radii=h)
        F = rotate(np.random.default_rng(seed + 8000 + i)) if orientation_rotate else np.eye(3)
        rows.append((net, net.deform(F)))
    return rows


def train_models():
    examples = generate_examples(parents=48, seed=1515, nodes_per_axis=4)
    split = grouped_split(examples, seed=1516)
    parts = {s: examples_for_split(examples, split, s) for s in split}
    batches = {s: batch_graphs([e.current for e in rows]) for s, rows in parts.items()}
    ys = {s: torch.as_tensor(np.asarray([e.permeability for e in rows]) / PERMEABILITY_SCALE_M2,
                             dtype=torch.float32) for s, rows in parts.items()}
    models = {}
    records = {}
    for i, (name, ctor, reps) in enumerate([
            ("scalar_mpnn", ScalarMPNN, 1), ("equivariant_mpnn", EquivariantMPNN, 1),
            ("tensorial_gnn", TensorialMPNN, 3)]):
        members = []
        recs = []
        for j in range(reps):
            torch.manual_seed(SEED + i * 10 + j)
            model = ctor(hidden=48, layers=3)
            rec = train_one(name, model, batches["train"], batches["validation"], ys["train"], ys["validation"])
            recs.append({k: rec[k] for k in ("best_epoch", "epochs_run", "best_validation_mse_normalized", "training_seconds")})
            members.append(model)
        models[name] = members
        records[name] = {"members": recs, "training_parent_count": len(split["train"]),
                         "validation_parent_count": len(split["validation"]),
                         "test_parent_count": len(split["test"]), "parent_group_split": split}
    return models, records


def eval_models(models, states):
    batch = batch_graphs(states)
    out = {}
    for name, members in models.items():
        pred = np.stack([_predict(model, batch) * PERMEABILITY_SCALE_M2 for model in members])
        out[name] = (pred.mean(axis=0), pred.std(axis=0, ddof=1) if len(members) > 1 else np.zeros_like(pred[0]))
    return out


def parent_cluster_bootstrap(pred: np.ndarray, truth: np.ndarray, *, seed: int, replicates: int = 1000):
    """Resample independent parent graphs; each shift has one sample per parent."""
    rng=np.random.default_rng(seed); n=len(truth); values=np.empty(replicates)
    denom=max(float(np.sqrt(np.mean(truth*truth))),1e-30)
    for b in range(replicates):
        idx=rng.integers(0,n,size=n)
        values[b]=np.sqrt(np.mean((pred[idx]-truth[idx])**2))/denom
    return {"replicates":replicates,"parent_clusters":n,"relative_tensor_rmse_p2_5":float(np.quantile(values,.025)),
            "relative_tensor_rmse_median":float(np.quantile(values,.5)),"relative_tensor_rmse_p97_5":float(np.quantile(values,.975)),
            "uncertainty_type":"cluster bootstrap over synthetic parent graphs"}


def physical_checks():
    rng = np.random.default_rng(SEED)
    network = cubic_network(seed=SEED, parent_id="physical", anisotropy=(1.7, 0.8, 1.1))
    state = network.deform(np.diag([0.82, 1.05, 0.93]))
    K = effective_permeability(state)
    checks = {"solver_tensor_symmetric": bool(np.allclose(K, K.T, atol=1e-30)),
              "solver_tensor_positive_definite": bool(np.linalg.eigvalsh(K)[0] > 0),
              "solver_eigenvalues_m2": np.linalg.eigvalsh(K).tolist()}
    qrot = rotate(rng)
    kr = effective_permeability(network.deform(qrot @ state.F))
    checks["direct_solver_rotation_relative_error"] = float(np.linalg.norm(kr-qrot@K@qrot.T)/np.linalg.norm(K))
    F = np.array([[1.08, .12, 0.02], [0.0, .91, .05], [0.0, 0.0, 1.03]])
    K0 = spatial_to_reference(F, K)
    back = reference_to_spatial(F, K0)
    gradx = np.array([2.0, -1.0, 0.5]) * 1e5
    gradX = F.T @ gradx
    qx = darcy_flux(K, network.viscosity, gradx)
    Q = piola_flux(F, qx)
    Q0 = reference_flux(K0, network.viscosity, gradX)
    checks.update({"reference_spatial_roundtrip_relative_error": float(np.linalg.norm(back-K)/np.linalg.norm(K)),
        "darcy_flux_mapping_relative_error": float(np.linalg.norm(Q-Q0)/max(np.linalg.norm(Q),1e-30)),
        "darcy_sign_opposes_gradient": bool(float(qx @ gradx) < 0),
        "spatial_dissipation_positive": float(-qx @ gradx) > 0,
        "reference_tensor_min_eigenvalue_m2": float(np.linalg.eigvalsh(K0)[0])})
    # Numerical continuity under one-percent throat-radius perturbation.
    pert = replace(network, throat_radii=network.throat_radii * (1.0 + 1e-6))
    kp = effective_permeability(pert.deform(np.eye(3)))
    checks["one_ppm_geometry_relative_delta"] = float(np.linalg.norm(kp-effective_permeability(network.deform(np.eye(3))))/np.linalg.norm(K))
    checks["status"] = "PASS" if checks["direct_solver_rotation_relative_error"] < 2e-10 and checks["reference_spatial_roundtrip_relative_error"] < 1e-12 and checks["darcy_flux_mapping_relative_error"] < 1e-12 else "FAIL"
    return checks


def sensitivity_study(models):
    net = cubic_network(seed=SEED+1, parent_id="sensitivity", anisotropy=(1.3,.9,1.0), diagonal_probability=.12)
    base = effective_permeability(net.deform(np.eye(3)))
    results = {"controlled_interventions": [], "classification": "causal for this synthetic solver intervention only"}
    base_model = eval_models(models, [net.deform(np.eye(3))])
    frac = net.fractional_positions
    dfrac = np.abs(frac[net.edges[:, 1]] - frac[net.edges[:, 0]])
    axial_mask = np.sum(dfrac > 1e-10, axis=1) == 1
    axial_edges = net.edges[axial_mask]
    axial_radii = net.throat_radii[axial_mask]
    axial_history = net.history_factor[axial_mask]
    for label, changed in [
        ("all_throat_radii_plus_10pct", replace(net, throat_radii=net.throat_radii*1.1)),
        ("all_throat_radii_minus_10pct", replace(net, throat_radii=net.throat_radii*.9)),
        ("history_conductance_multiplier_0.5", replace(net, history_factor=net.history_factor*.5)),
        ("remove_all_diagonal_edges", replace(net, edges=axial_edges, throat_radii=axial_radii, history_factor=axial_history))]:
        K = effective_permeability(changed.deform(np.eye(3)))
        learned = eval_models(models, [changed.deform(np.eye(3))])
        learned_delta = {model:float(np.linalg.norm(learned[model][0][0]-base_model[model][0][0])/max(np.linalg.norm(base_model[model][0][0]),1e-30)) for model in learned}
        results["controlled_interventions"].append({"intervention":label,"solver_relative_frobenius_delta":float(np.linalg.norm(K-base)/np.linalg.norm(base)),"learned_relative_frobenius_delta":learned_delta,"baseline_eigenvalues_m2":np.linalg.eigvalsh(base).tolist(),"intervention_eigenvalues_m2":np.linalg.eigvalsh(K).tolist()})
    results["poiseuille_radius_scaling_check"] = "isolated edge conductance scales exactly as r^4; whole-network effective K can respond nonlinearly due to rerouting"
    return results


def continuum_coupling(models):
    p = FullParams(mu_eq=2e6, lam_eq=2e6, mu_neq=1e6, lam_neq=1e6,
        eta_D=1e8, H_c=1e6, eta_k=1e8, kmax=.8)
    stack = Stack([Layer("support", H=1e-6, N=2, params=p, phi0=.35, k0=8e-16)], mu_w=1e-3)
    states = stack.initial(); m2_state, diag = stack.step(1e5, 1.0, states)
    _, phi, k = stack.geometry(m2_state["lam"])
    m2_scalar = float(np.sum(stack.dX) / np.sum(stack.dX/k))
    net = cubic_network(seed=SEED+2, parent_id="coupled", anisotropy=(1.6,.85,1.0))
    graph_state = net.deform(np.diag([float(m2_state["lam"].mean()),1.0,1.0]))
    Kdirect = effective_permeability(graph_state)
    pred = eval_models(models, [graph_state])
    Kgnn = pred["tensorial_gnn"][0][0]
    # M2 supplies a scalar magnitude, M16 supplies dimensionless tensor shape.
    # This is an interface experiment only; no independent improvement claim.
    Kcoupled = m2_scalar * Kgnn / max(float(np.trace(Kgnn)/3), 1e-30)
    return {"M2_scalar_closure_m2":m2_scalar,"M2_flux_m_s_for_1e5_Pa_over_1e-6m":float(m2_scalar*1e5/(1e-3*1e-6)),
      "M2_step_relative_flux_closure_residual":float(diag["closure"] / 1e5),"M2_layer_lam":m2_state["lam"].tolist(),"M2_porosity":phi.tolist(),
      "direct_graph_tensor_eigenvalues_m2":np.linalg.eigvalsh(Kdirect).tolist(),
      "graph_only_tensor_relative_rmse":float(np.linalg.norm(Kgnn-Kdirect)/np.linalg.norm(Kdirect)),
      "coupled_tensor_relative_rmse_vs_graph_truth":float(np.linalg.norm(Kcoupled-Kdirect)/np.linalg.norm(Kdirect)),
      "coupling_definition":"K_coupled = k_M2 * K_GNN / (trace(K_GNN)/3)",
      "interpretation":"M2 scalar and graph shape arise from separate synthetic closures; any difference is not predictive-value evidence and is not independently calibrated"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(SEED); np.random.seed(SEED); torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
    models, training = train_models()
    shifts = {
      "smaller_graph_3x3x3": make_shift("size_small", SEED+100,3,7e-8,.12,(1,1,1)),
      "larger_graph_5x5x5": make_shift("size_large", SEED+200,5,7e-8,.12,(1,1,1)),
      "sparse_connectivity": make_shift("connect_sparse", SEED+300,4,7e-8,0.0,(1,1,1)),
      "dense_connectivity": make_shift("connect_dense", SEED+400,4,7e-8,.75,(1,1,1)),
      "small_throats": make_shift("throat_small", SEED+500,4,3.5e-8,.12,(1,1,1)),
      "large_throats": make_shift("throat_large", SEED+600,4,1.35e-7,.12,(1,1,1)),
      "strong_anisotropy_axis_x": make_shift("anis_x", SEED+700,4,7e-8,.12,(2.0,.55,.8)),
      "strong_anisotropy_rotated": make_shift("anis_rot", SEED+800,4,7e-8,.12,(2.0,.55,.8),orientation_rotate=True),
      "bimodal_throat_distribution": make_shift("bimodal", SEED+900,4,7e-8,.12,(1,1,1),bimodal=True),
      "high_throat_volume_fraction_proxy": make_shift("porosity_proxy_high", SEED+1000,4,1.4e-7,.12,(1,1,1)),
      "low_throat_volume_fraction_proxy": make_shift("porosity_proxy_low", SEED+1100,4,3.5e-8,.12,(1,1,1)),
    }
    general = {"synthetic_only":True,"parent_graphs_per_shift":6,"shift_groups_independent":True,"test_groups":{},"model_training":training,
      "feature_limit":"M15 input graph has throat radii and degree but no pore-body radii, pore-volume field, measured tortuosity, or explicit porosity. Pore-size distribution and porosity shifts are not directly represented; reported radius/fraction shifts are throat and throat-volume proxies.","uncertainty":"three-member tensorial ensemble spread; synthetic parent cluster count=6 per shift; no experimental measurement uncertainty"}
    for shift_index,(name, rows) in enumerate(shifts.items()):
        states=[s for _,s in rows]; truth=np.asarray([effective_permeability(s) for s in states]); preds=eval_models(models,states)
        general["test_groups"][name]={"parent_ids":[n.parent_id for n,_ in rows],"metrics":{}}
        for model,(pred,std) in preds.items():
            rec=metric_rows(pred,truth)
            rec["mean_ensemble_std_over_truth_rms"] = float(np.sqrt(np.mean(std**2))/max(float(np.sqrt(np.mean(truth**2))),1e-30))
            rec["parent_cluster_bootstrap_95pct"] = parent_cluster_bootstrap(pred,truth,seed=SEED+shift_index)
            general["test_groups"][name]["metrics"][model]=rec
    # Compare rotated and unrotated orientation group labels using the same eigenvalue spectrum.
    general["orientation_note"]="Rotated anisotropy is imposed by a seeded proper rotation F=Q; separate parent groups are used."
    physical=physical_checks(); sensitivity=sensitivity_study(models); coupling=continuum_coupling(models)
    trajectories={}
    base=cubic_network(seed=SEED+4,parent_id="trajectory",anisotropy=(1.4,.85,1.0))
    paths={"uniaxial_compression":[np.diag([1,1,1-z]) for z in (0,.1,.25,.4)],"biaxial_deformation":[np.diag([1-z,1-z,1]) for z in (0,.08,.18)],"simple_shear":[np.array([[1,g,0],[0,1,0],[0,0,1]]) for g in (0,.1,.25,.4)],"large_reversible_load_unload":[np.diag([1,1,1-z]) for z in (0,.2,.4,.2,0)]}
    for name,path in paths.items():
        trajectories[name]=[{"F":F.tolist(),"K_eigenvalues_m2":np.linalg.eigvalsh(effective_permeability(base.deform(F))).tolist()} for F in path]
    damaged=damage(base,np.arange(0,len(base.edges),5),.35)
    trajectories["irreversible_history_same_F"]={"undamaged_K_eigenvalues_m2":np.linalg.eigvalsh(effective_permeability(base.deform(np.eye(3)))).tolist(),"damaged_K_eigenvalues_m2":np.linalg.eigvalsh(effective_permeability(damaged.deform(np.eye(3)))).tolist(),"connectivity_changed":False}
    trajectories["nonaffine_probe"]={"amplitudes":[0,.02,.04],"K_eigenvalues_m2":[np.linalg.eigvalsh(effective_permeability(nonaffine_graph(base,np.diag([.9,.95,.85]),a))).tolist() for a in (0,.02,.04)],"equilibrium_model":"none; kinematic sensitivity probe only"}
    result={"study":"M16 synthetic tensorial GNN generalisation and coupling","seed":SEED,"python":sys.version,"platform":platform.platform(),"numpy":np.__version__,"torch":torch.__version__,"physical_consistency":physical,"generalisation":general,"sensitivity":sensitivity,"continuum_coupling":coupling,"deformation_trajectories":trajectories}
    torch.save({name:[member.state_dict() for member in members] for name,members in models.items()},OUT/"m16_model_states.pt")
    (OUT/"m16_results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(OUT/"m16_results.json"),"physical":physical,"shift_names":list(shifts),"coupling":coupling},indent=2))

if __name__=="__main__": main()
