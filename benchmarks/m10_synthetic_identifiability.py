"""Synthetic recovery experiment for reversible relaxation vs permanent set.

The reduced equations below are designed observation signatures, not the NF model and
not Davenport data. They show what pressure-only residual measurements can and cannot
identify and how adding recovery-time observations changes rank and prediction.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "m10"
OUT.mkdir(parents=True, exist_ok=True)
PRESSURES = np.array([30.0, 70.0, 110.0, 150.0])
TAU_TRUE = 1800.0
CINF_TRUE = 0.12
PSCALE_TRUE = 70.0
A_TRUE = np.array([0.025, 0.045, 0.065, 0.080])
NOISE_SD = 0.003


def m2_response(theta_log, pressure, time_s):
    n_pressure = len(pressure)
    amps = np.exp(theta_log[:n_pressure])
    tau, c_inf, p_scale = np.exp(theta_log[n_pressure:])
    return amps[:, None] * np.exp(-time_s[None, :] / tau) + \
        c_inf * (1.0 - np.exp(-pressure[:, None] / p_scale))


def jacobian_log(theta_log, pressure, times):
    h = 1e-5
    columns = []
    for j in range(len(theta_log)):
        plus, minus = theta_log.copy(), theta_log.copy()
        plus[j] += h
        minus[j] -= h
        columns.append(((m2_response(plus, pressure, times) -
                         m2_response(minus, pressure, times)) / (2.0 * h)).ravel())
    return np.column_stack(columns)


def fisher_identifiability(jacobian, parameter_names=None, rank_rtol=1e-8):
    """Describe estimable combinations; never turn a pseudoinverse into CRLBs."""
    J = np.asarray(jacobian, dtype=float)
    if J.ndim != 2 or not np.all(np.isfinite(J)):
        raise ValueError("Jacobian must be a finite two-dimensional array")
    n_parameters = J.shape[1]
    names = parameter_names or [f"theta_{i}" for i in range(n_parameters)]
    if len(names) != n_parameters:
        raise ValueError("parameter_names length must match the Jacobian width")
    _, singular_values, Vt = np.linalg.svd(J, full_matrices=True)
    cutoff = (singular_values[0] * rank_rtol) if singular_values.size else 0.0
    rank = int(np.count_nonzero(singular_values > cutoff))
    identifiable = Vt[:rank]
    nullspace = Vt[rank:]
    null_loading = (np.linalg.norm(nullspace, axis=0) if nullspace.size
                    else np.zeros(n_parameters))
    estimable = null_loading <= 1e-8
    fisher = J.T @ J
    summary = {
        "parameter_count": n_parameters,
        "jacobian_rank": rank,
        "rank_tolerance_relative_to_largest_singular_value": rank_rtol,
        "singular_values": [float(x) for x in singular_values],
        "identifiable_parameter_combinations": [
            {"right_singular_value": float(singular_values[i]),
             "weights_by_parameter": {names[j]: float(identifiable[i, j])
                                       for j in range(n_parameters)}}
            for i in range(rank)],
        "nullspace_directions": [
            {names[j]: float(direction[j]) for j in range(n_parameters)}
            for direction in nullspace],
        "parameter_identifiability": {
            names[j]: {"status": "locally_estimable" if estimable[j] else "unbounded",
                       "nullspace_loading_norm": float(null_loading[j]),
                       "local_crlb_sd": None}
            for j in range(n_parameters)},
        "fisher_information": fisher.tolist(),
        "fisher_rank": rank,
        "full_rank_log_parameter_covariance": None,
    }
    if rank == n_parameters:
        # Only a full-rank Fisher matrix has finite coordinate CRLBs here.
        covariance = np.linalg.solve(fisher, np.eye(n_parameters))
        summary["full_rank_log_parameter_covariance"] = covariance.tolist()
        for j, name in enumerate(names):
            summary["parameter_identifiability"][name]["local_crlb_sd"] = float(
                np.sqrt(max(0.0, covariance[j, j])))
    return summary


def rank_summary(pressure, times, noise_sd):
    theta = np.log(np.r_[A_TRUE[:len(pressure)], TAU_TRUE, CINF_TRUE, PSCALE_TRUE])
    J = jacobian_log(theta, pressure, np.asarray(times, dtype=float)) / noise_sd
    names = [*(f"log_amplitude_P{p:g}bar" for p in pressure),
             "log_tau_s", "log_Cinf", "log_Pscale_bar"]
    info = fisher_identifiability(J, names)
    positive = [x for x in info["singular_values"] if x > 0.0]
    cond = (positive[0] / positive[info["jacobian_rank"] - 1]
            if info["jacobian_rank"] else float("inf"))
    return {"pressure_levels": len(pressure), "rest_time_count": len(times),
            "observation_count": len(pressure) * len(times),
            **info,
            "condition_number_nonzero_subspace": cond,
            "synthetic_noise_sd": noise_sd}


def fit_m1(pressure, times, observations):
    # M1: one reversible relaxation time; pressure-specific amplitudes are nuisance
    # parameters. Profile the common tau and solve each amplitude by linear LS.
    best = None
    for tau in np.geomspace(100.0, 100000.0, 2400):
        e = np.exp(-times / tau)
        amps = np.sum(observations * e[None, :], axis=1) / np.sum(e * e)
        pred = amps[:, None] * e[None, :]
        rss = float(np.sum(np.square(observations - pred)))
        if best is None or rss < best[0]:
            best = (rss, tau, amps, pred)
    return best


def fit_m2(pressure, times, observations):
    # M2: M1 plus a saturating permanent-set offset c_inf*(1-exp(-P/Pc)).
    best = None
    taus = np.geomspace(100.0, 100000.0, 70)
    c_values = np.linspace(0.0, 0.22, 56)
    pc_values = np.geomspace(15.0, 400.0, 65)
    e_by_tau = [np.exp(-times / tau) for tau in taus]
    f_by_pc = [1.0 - np.exp(-pressure / pc) for pc in pc_values]
    for tau, e in zip(taus, e_by_tau):
        denom = float(np.dot(e, e))
        for pc, f in zip(pc_values, f_by_pc):
            for c_inf in c_values:
                baseline = c_inf * f[:, None]
                amps = np.sum((observations - baseline) * e[None, :], axis=1) / denom
                amps = np.maximum(amps, 0.0)
                pred = baseline + amps[:, None] * e[None, :]
                rss = float(np.sum(np.square(observations - pred)))
                if best is None or rss < best[0]:
                    best = (rss, tau, c_inf, pc, amps, pred)
    return best


def main():
    train_times = np.array([0.0, 300.0, 1800.0, 3600.0])
    test_times = np.array([7200.0, 28800.0, 86400.0])
    rng = np.random.default_rng(20261219)
    clean_train = A_TRUE[:, None] * np.exp(-train_times[None, :] / TAU_TRUE) + \
        CINF_TRUE * (1.0 - np.exp(-PRESSURES[:, None] / PSCALE_TRUE))
    clean_test = A_TRUE[:, None] * np.exp(-test_times[None, :] / TAU_TRUE) + \
        CINF_TRUE * (1.0 - np.exp(-PRESSURES[:, None] / PSCALE_TRUE))
    train = clean_train + rng.normal(0.0, NOISE_SD, clean_train.shape)
    test = clean_test + rng.normal(0.0, NOISE_SD, clean_test.shape)
    m1 = fit_m1(PRESSURES, train_times, train)
    m2 = fit_m2(PRESSURES, train_times, train)

    # Extrapolate to deliberately held-out recovery windows; this is synthetic.
    m1_test = m1[2][:, None] * np.exp(-test_times[None, :] / m1[1])
    m2_test = m2[4][:, None] * np.exp(-test_times[None, :] / m2[1]) + \
        m2[2] * (1.0 - np.exp(-PRESSURES[:, None] / m2[3]))
    rmse1 = float(np.sqrt(np.mean(np.square(m1_test - test))))
    rmse2 = float(np.sqrt(np.mean(np.square(m2_test - test))))

    designs = []
    for np_levels in (2, 4):
        pressures = PRESSURES[:np_levels]
        for times in ([3600.0], [0.0, 300.0, 1800.0, 7200.0, 28800.0]):
            for noise in (0.003, 0.01, 0.03):
                designs.append(rank_summary(pressures, times, noise))

    result = {
        "label": "synthetic only; not fitted to or mixed with Davenport data",
        "model_definitions": {
            "M1": "r(P,t)=A(P)*exp(-t/tau), reversible single relaxation",
            "M2": "r(P,t)=A(P)*exp(-t/tau)+Cinf*(1-exp(-P/Pc)), irreversible plateau plus relaxation",
        },
        "synthetic_truth": {"amplitudes_by_pressure": A_TRUE.tolist(), "tau_s": TAU_TRUE,
                            "Cinf": CINF_TRUE, "Pscale_bar": PSCALE_TRUE,
                            "independent_noise_sd": NOISE_SD},
        "fit_on_0_300_1800_3600_s": {
            "M1_RSS": m1[0], "M1_tau_s": m1[1], "M1_amplitudes": m1[2].tolist(),
            "M2_RSS": m2[0], "M2_tau_s": m2[1], "M2_Cinf": m2[2],
            "M2_Pscale_bar": m2[3], "M2_amplitudes": m2[4].tolist(),
        },
        "held_out_rest_times_s": test_times.tolist(),
        "held_out_RMSE": {"M1_reversible": rmse1, "M2_plateau_plus_relaxation": rmse2},
        "local_design_rank_study": designs,
        "interpretation": "One residual observation per pressure cannot identify tau, plateau and saturation scale together; recovery-time sampling adds independent signatures. Synthetic reduced models do not identify parameters of core.visco_compaction.",
    }
    (OUT / "synthetic_identifiability.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    with (OUT / "synthetic_design_rank.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["pressure_levels", "rest_time_count",
                                               "observation_count", "parameter_count",
                                               "jacobian_rank", "condition_number_nonzero_subspace",
                                               "synthetic_noise_sd"])
        writer.writeheader()
        for row in designs:
            writer.writerow({k: row[k] for k in writer.fieldnames})
    print("SYNTHETIC ONLY: no Davenport row or core-engine parameter was fitted")
    print(f"M1 fitted tau={m1[1]:.1f}s, holdout RMSE={rmse1:.5f}")
    print(f"M2 fitted tau={m2[1]:.1f}s, Cinf={m2[2]:.4f}, Pscale={m2[3]:.1f}bar, "
          f"holdout RMSE={rmse2:.5f}")
    for d in designs:
        print(f"{d['pressure_levels']} pressures x {d['rest_time_count']} rest times, "
              f"noise={d['synthetic_noise_sd']:.3f}: rank {d['jacobian_rank']}/"
              f"{d['parameter_count']}, cond={d['condition_number_nonzero_subspace']:.3g}")


if __name__ == "__main__":
    main()
