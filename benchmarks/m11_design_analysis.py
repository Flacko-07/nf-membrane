"""Forward-model sensitivity, noise and model-discrimination analysis for M11.

All parameter ranges are deterministic scenario assumptions, not priors or
distributions. The finite-difference observations come from the existing NF Stack.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmarks.m10_synthetic_identifiability import fisher_identifiability
from benchmarks.m11_forward_observation_model import Experiment, feature_vector, simulate_experiment

OUT = ROOT / "results" / "m11"
NOISE_CASES = {"optimistic_half": 0.5, "nominal": 1.0, "conservative_double": 2.0}
PARAMETER_NAMES = ["log_support_stiffness_scale", "log_eta_D_scale",
                   "log_eta_k_scale", "log_support_k0_scale"]
BASE_SCENARIO = {"support_stiffness_scale": 5.0, "eta_D_scale": 1.0,
                 "eta_k_scale": 1.0, "support_k0_scale": 1.0}

# Scenario values bracket a central synthetic design case; none is an estimated
# probability distribution. Timescales span one decade either side of M9's numbers.
SCENARIO_ENSEMBLE = [
    {"name": "stiffer_fast_visco_fast_compaction",
     "support_stiffness_scale": 8.0, "eta_D_scale": 0.1, "eta_k_scale": 0.1,
     "support_k0_scale": 1.0},
    {"name": "central_synthetic_case", **BASE_SCENARIO},
    {"name": "lower_stiffness_slow_visco_slow_compaction",
     "support_stiffness_scale": 5.0, "eta_D_scale": 10.0, "eta_k_scale": 10.0,
     "support_k0_scale": 1.0},
]

CHANNELS = {
    "permeance_only": ("loaded_permeance",),
    "residual_only": ("unloaded_support_ratio", "unloaded_permeance"),
    "single_full_state": ("loaded_support_ratio", "loaded_mean_axial_strain",
                          "loaded_permeance", "hold_support_ratio",
                          "unloaded_support_ratio", "unloaded_permeance",
                          "recovery_support_ratio", "recovery_permeance"),
}


def design_catalog():
    def exp(p, hold, recovery=(60.0, 300.0, 1800.0, 7200.0)):
        return Experiment(float(p), 300.0, float(hold), 300.0,
                          tuple(recovery), 10.0, "fresh")

    return {
        "pressure_only_4_levels": {
            "experiments": [exp(p, 600.0, (7200.0,)) for p in (30, 70, 110, 150)],
            "channels": CHANNELS["permeance_only"], "coupon_count": 4,
            "comment": "Independent coupons; loaded permeance only."},
        "single_pressure_residual": {
            "experiments": [exp(150, 600.0, (7200.0,))],
            "channels": CHANNELS["residual_only"], "coupon_count": 1,
            "comment": "One high-pressure coupon; residual thickness and frozen-geometry permeance."},
        "single_pressure_full_state": {
            "experiments": [exp(150, 3600.0)],
            "channels": CHANNELS["single_full_state"], "coupon_count": 1,
            "comment": "One high-pressure coupon with simultaneous loaded, dwell, residual and recovery observations."},
        "two_pressure_full_state": {
            "experiments": [exp(70, 1800.0), exp(150, 3600.0)],
            "channels": CHANNELS["single_full_state"], "coupon_count": 2,
            "comment": "Two fresh coupons bracket pressure dependence and include all observation states."},
    }


def _run_design(model, design, scenario):
    names, values = [], []
    for index, experiment in enumerate(design["experiments"], start=1):
        result = simulate_experiment(model, experiment, scenario)
        row_names, row_values = feature_vector(result, design["channels"])
        prefix = f"coupon{index}_P{experiment.pressure_bar:g}bar_"
        names.extend(prefix + name for name in row_names)
        values.extend(row_values.tolist())
    return names, np.asarray(values, dtype=float)


def measurement_sd(names, values, noise_scale=1.0):
    """Explicit assumed instrument resolutions; not sourced from Davenport."""
    sd = []
    for name, value in zip(names, values):
        if "permeance" in name:
            sd.append(max(1.0, 0.03 * abs(value)))
        elif "mean_axial_strain" in name:
            sd.append(0.001)
        else:
            sd.append(0.002)
    return np.asarray(sd) * noise_scale


def scenario_model_separation(design):
    output = []
    for scenario in SCENARIO_ENSEMBLE:
        predictions = {}
        for model in ("M0", "M1", "M2"):
            names, values = _run_design(model, design, scenario)
            predictions[model] = values
        for noise_case, noise_factor in NOISE_CASES.items():
            sigma = measurement_sd(names, predictions["M1"], noise_factor)
            for first, second in (("M0", "M1"), ("M0", "M2"), ("M1", "M2")):
                distance = float(np.sqrt(np.sum(np.square(
                    (predictions[first] - predictions[second]) / sigma))))
                output.append({"scenario": scenario["name"], "noise_case": noise_case,
                               "model_pair": f"{first}-{second}",
                               "noise_scaled_distance": distance})
    return output


def _scenario_at_log_delta(delta):
    return {"support_stiffness_scale": BASE_SCENARIO["support_stiffness_scale"] * np.exp(delta[0]),
            "eta_D_scale": BASE_SCENARIO["eta_D_scale"] * np.exp(delta[1]),
            "eta_k_scale": BASE_SCENARIO["eta_k_scale"] * np.exp(delta[2]),
            "support_k0_scale": BASE_SCENARIO["support_k0_scale"] * np.exp(delta[3])}


def m2_sensitivity(design):
    """Central finite differences of actual M2 Stack observations in log parameters."""
    base_names, base_values = _run_design("M2", design, BASE_SCENARIO)
    step = 0.01
    columns = []
    for j in range(len(PARAMETER_NAMES)):
        delta = np.zeros(len(PARAMETER_NAMES)); delta[j] = step
        plus_names, plus = _run_design("M2", design, _scenario_at_log_delta(delta))
        minus_names, minus = _run_design("M2", design, _scenario_at_log_delta(-delta))
        if base_names != plus_names or plus_names != minus_names:
            raise RuntimeError("forward observation vector changed under parameter perturbation")
        columns.append((plus - minus) / (2.0 * step))
    J = np.column_stack(columns)
    cases = {}
    for name, factor in NOISE_CASES.items():
        sigma = measurement_sd(base_names, base_values, factor)
        info = fisher_identifiability(J / sigma[:, None], PARAMETER_NAMES)
        covariance = info["full_rank_log_parameter_covariance"]
        correlations = None
        logdet = None
        if covariance is not None:
            covariance = np.asarray(covariance)
            scale = np.sqrt(np.diag(covariance))
            correlations = (covariance / np.outer(scale, scale)).tolist()
            sign, logdet = np.linalg.slogdet(np.linalg.inv(covariance))
            logdet = float(logdet) if sign > 0 else None
        cases[name] = {**info,
                       "condition_number_nonzero_subspace": float(
                           info["singular_values"][0] /
                           info["singular_values"][info["jacobian_rank"] - 1])
                           if info["jacobian_rank"] else None,
                       "parameter_correlation": correlations,
                       "logdet_fisher_if_full_rank": logdet,
                       "measurement_noise_scale": factor}
    return {"parameter_names": PARAMETER_NAMES, "finite_difference_log_step": step,
            "feature_names": base_names, "nominal_feature_values": base_values.tolist(),
            "assumed_base_measurement_sd": measurement_sd(base_names, base_values).tolist(),
            "noise_sensitivity": cases}


def protocol_sensitivity():
    """Check loading-rate, unloading-rate and initial-state effects with real histories."""
    rows = []
    reference = Experiment(70.0, 300.0, 1800.0, 300.0,
                          (60.0, 300.0, 1800.0, 7200.0), 10.0, "fresh")
    for phase, durations in (("loading_ramp_s", (60.0, 300.0, 1800.0)),
                             ("unloading_ramp_s", (60.0, 300.0, 1800.0))):
        for duration in durations:
            ramp_s = float(duration) if phase == "loading_ramp_s" else reference.ramp_s
            unload_s = float(duration) if phase == "unloading_ramp_s" else reference.unload_s
            experiment = Experiment(reference.pressure_bar, ramp_s,
                                    reference.hold_s, unload_s,
                                    reference.recovery_times_s, reference.dt_s, "fresh")
            result = simulate_experiment("M2", experiment, BASE_SCENARIO)
            names, values = feature_vector(result)
            rows.append({"variation": phase, "duration_s": duration,
                         "model": "M2", "initial_state": "fresh",
                         "feature_names": names, "feature_values": values.tolist()})

    short = Experiment(30.0, 300.0, 600.0, 300.0,
                       (60.0, 300.0, 1800.0, 7200.0), 10.0, "fresh")
    for model in ("M0", "M1", "M2"):
        for initial_state in ("fresh", "preconditioned"):
            experiment = Experiment(short.pressure_bar, short.ramp_s, short.hold_s,
                                    short.unload_s, short.recovery_times_s, short.dt_s,
                                    initial_state)
            try:
                result = simulate_experiment(model, experiment, BASE_SCENARIO)
                names, values = feature_vector(result)
                rows.append({"variation": "initial_state", "duration_s": None,
                             "model": model, "initial_state": initial_state,
                             "feature_names": names, "feature_values": values.tolist(),
                             "status": "PASS"})
            except Exception as exc:
                rows.append({"variation": "initial_state", "duration_s": None,
                             "model": model, "initial_state": initial_state,
                             "status": "FAIL", "error": f"{type(exc).__name__}: {exc}"})
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    catalog = design_catalog()
    records, sensitivity = [], {}
    for design_name, design in catalog.items():
        pair_rows = scenario_model_separation(design)
        grouped = {}
        for row in pair_rows:
            grouped.setdefault(row["model_pair"], []).append(row["noise_scaled_distance"])
        min_dist = {pair: float(min(values)) for pair, values in grouped.items()}
        robust = all(value >= 3.0 for value in min_dist.values())
        record = {"design": design_name, "coupon_count": design["coupon_count"],
                  "experiment_count": len(design["experiments"]),
                  "max_pressure_bar": max(e.pressure_bar for e in design["experiments"]),
                  "total_hold_s": sum(e.hold_s for e in design["experiments"]),
                  "min_noise_scaled_pairwise_separation": min_dist,
                  "all_pairs_at_least_3_sigma_in_selected_scenarios": robust,
                  "scenario_pairwise_distances": pair_rows}
        records.append(record)
        sensitivity[design_name] = m2_sensitivity(design)
        print(f"{design_name}: min pair separations=" +
              json.dumps(min_dist, sort_keys=True) + f"; scenario-robust={robust}")

    csv_path = OUT / "design_scores.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fields = ["design", "coupon_count", "experiment_count", "max_pressure_bar",
                  "total_hold_s", "min_noise_scaled_pairwise_separation",
                  "all_pairs_at_least_3_sigma_in_selected_scenarios"]
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        for row in records:
            writer.writerow({
                "design": row["design"],
                "coupon_count": row["coupon_count"],
                "experiment_count": row["experiment_count"],
                "max_pressure_bar": row["max_pressure_bar"],
                "total_hold_s": row["total_hold_s"],
                "min_noise_scaled_pairwise_separation": json.dumps(
                    row["min_noise_scaled_pairwise_separation"], sort_keys=True),
                "all_pairs_at_least_3_sigma_in_selected_scenarios":
                    row["all_pairs_at_least_3_sigma_in_selected_scenarios"],
            })

    min_qualifying = [x for x in records if x["all_pairs_at_least_3_sigma_in_selected_scenarios"]]
    selected = (min(min_qualifying, key=lambda x: (x["coupon_count"], x["total_hold_s"]))
                if min_qualifying else None)
    summary = {
        "label": "synthetic forward-model design; not fit to A1/A2",
        "forward_solver": "core.visco_compaction via membrane.layered.Stack.step",
        "baseline_scenario": BASE_SCENARIO,
        "scenario_ensemble": SCENARIO_ENSEMBLE,
        "scenario_interpretation": "Deterministic coverage points only; stiffness scale and rate multipliers are assumptions, not priors or identified parameter distributions.",
        "measurement_noise_assumptions": {
            "support_thickness_ratio_sd": 0.002,
            "local_axial_strain_sd": 0.001,
            "permeance_sd": "max(1 LMH/bar, 3% of prediction)",
            "sensitivity_factors": NOISE_CASES,
        },
        "designs": records,
        "m2_sensitivity": sensitivity,
        "protocol_and_initial_state_sensitivity": protocol_sensitivity(),
        "minimum_decisive_design_under_selected_scenarios": selected,
        "decision_rule": "Pairwise Mahalanobis separation >= 3 under diagonal assumed measurement covariance for each listed deterministic scenario; among qualifying designs choose the fewest coupons, then shortest combined hold.",
        "limitations": [
            "The criterion is conditional on the listed finite scenario set; it is not universal optimality or Bayesian expected information gain.",
            "Independent support transport and finite-probe-induced deformation are not resolved by the current layered architecture.",
            "No temperature factor exists in the current constitutive laws, so temperature is held fixed and not varied.",
        ],
    }
    (OUT / "design_analysis.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("Selected minimum decisive design:",
          json.dumps(selected, sort_keys=True) if selected else "none in this candidate set")
    print(f"Saved {csv_path} and {OUT / 'design_analysis.json'}")


if __name__ == "__main__":
    main()
