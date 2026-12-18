"""A2-only leave-one-pressure-out comparison plus covariance sensitivity.

Inputs are only the four directly observed A2 permeances and paired reported A2
morphology means/SDs. Calculated effective thickness/intrinsic permeance columns are
not used as outcomes. Monte Carlo propagates reported SD-scale variability and is a
sensitivity scenario, not a confidence interval (replicate counts/covariances are
incomplete).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research_data" / "processed" / "davenport2020_table1_sepro_tfc.csv"
OUT = ROOT / "results" / "m10"
OUT.mkdir(parents=True, exist_ok=True)
LMH_BAR_PER_SI = 3.6e11


def load_rows():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    by_pressure: dict[float, dict] = {}
    for row in raw:
        if row["dataset_id"] != "A2" or not row["pressure_hydraulic_bar"]:
            continue
        p = float(row["pressure_hydraulic_bar"])
        q = row["quantity"]
        if q not in {"surface_porosity", "pore_radius_most_abundant",
                     "selective_layer_thickness_nodular_base",
                     "observed_TFC_water_permeance"}:
            continue
        item = by_pressure.setdefault(p, {"pressure_bar": p})
        item[q] = float(row["value"])
        item[q + "_sd"] = float(row["uncertainty_SD"]) if row["uncertainty_SD"] else 0.0
        item[q + "_classification"] = row["classification"]
    rows = []
    for p, r in sorted(by_pressure.items()):
        if "observed_TFC_water_permeance" not in r:
            continue
        if r["observed_TFC_water_permeance_classification"] != "direct_measurement":
            raise ValueError("A2 target must be a direct observed permeance")
        if r.get("effective_selective_thickness") is not None:
            raise ValueError("calculated effective thickness must not enter this comparison")
        r["y"] = r["observed_TFC_water_permeance"] * LMH_BAR_PER_SI
        r["sy"] = r["observed_TFC_water_permeance_sd"] * LMH_BAR_PER_SI
        rows.append(r)
    if len(rows) != 4:
        raise ValueError(f"expected four directly measured A2 pressure rows, found {len(rows)}")
    return rows


def deff(dx, eps, radius):
    return dx + (1.0 - eps) * radius * (np.sqrt(np.pi / (2.0 * eps)) - 1.0)


def weighted_mean(y, sigma):
    w = 1.0 / np.square(sigma)
    return np.sum(w * y) / np.sum(w)


def weighted_amplitude(x, y, sigma):
    w = 1.0 / np.square(sigma)
    return np.sum(w * x * y) / np.sum(w * x * x)


def loo(rows):
    errors = {"T0_constant_total_resistance": [], "T2_Ramon_Hoek_path": []}
    output = []
    x = np.array([r["selective_layer_thickness_nodular_base"] /
                  deff(r["selective_layer_thickness_nodular_base"], r["surface_porosity"],
                       r["pore_radius_most_abundant"]) for r in rows])
    y = np.array([r["y"] for r in rows])
    sy = np.array([r["sy"] for r in rows])
    for i, row in enumerate(rows):
        train = np.arange(len(rows)) != i
        p0 = weighted_mean(y[train], sy[train])
        aint = weighted_amplitude(x[train], y[train], sy[train])
        pred2 = aint * x[i]
        pred0 = p0
        e0, e2 = pred0 - y[i], pred2 - y[i]
        errors["T0_constant_total_resistance"].append(e0)
        errors["T2_Ramon_Hoek_path"].append(e2)
        output.append({"heldout_pressure_bar": row["pressure_bar"], "observed_LMH_bar": y[i],
                       "T0_predicted_LMH_bar": pred0,
                       "T2_predicted_LMH_bar": pred2,
                       "T0_error_LMH_bar": e0,
                       "T2_error_LMH_bar": e2,
                       "T2_Aint_fit_LMH_bar": aint})
    rmse = {name: float(np.sqrt(np.mean(np.square(err))))
            for name, err in errors.items()}
    return output, rmse


def correlated_normal(rng, mean, sd, rho, n):
    z1 = rng.standard_normal(n)
    z2 = rho * z1 + math.sqrt(1.0 - rho * rho) * rng.standard_normal(n)
    x = mean[0] + sd[0] * z1
    y = mean[1] + sd[1] * z2
    # These are support-porosity fractions and positive pore radii.
    keep = (x > 0.0) & (x < 1.0) & (y > 0.0)
    if keep.sum() < n:
        # Rejection is negligible for the reported ranges; refill the rejected draws.
        needed = n - int(keep.sum())
        extra_x, extra_y = correlated_normal(rng, mean, sd, rho, needed * 2)
        x = np.concatenate((x[keep], extra_x[:needed]))
        y = np.concatenate((y[keep], extra_y[:needed]))
    else:
        x, y = x[keep], y[keep]
    return x, y


def covariance_sensitivity(rows, n_draws=50000):
    records = []
    summaries = []
    for rho in (-0.9, 0.0, 0.9):
        rng = np.random.default_rng(1000 + int((rho + 1.0) * 100))
        eps_draw, radius_draw, y_draw, x_draw = [], [], [], []
        errors0, errors2 = [], []
        for r in rows:
            eps, radius = correlated_normal(
                rng,
                np.array([r["surface_porosity"], r["pore_radius_most_abundant"]]),
                np.array([r["surface_porosity_sd"], r["pore_radius_most_abundant_sd"]]),
                rho, n_draws)
            y = rng.normal(r["y"], r["sy"], n_draws)
            y = np.maximum(y, np.finfo(float).tiny)
            dx = r["selective_layer_thickness_nodular_base"]
            geom_x = dx / deff(dx, eps, radius)
            eps_draw.append(eps); radius_draw.append(radius); y_draw.append(y); x_draw.append(geom_x)
        eps_draw = np.asarray(eps_draw); radius_draw = np.asarray(radius_draw)
        y_draw = np.asarray(y_draw); x_draw = np.asarray(x_draw)
        for i, r in enumerate(rows):
            train = np.arange(len(rows)) != i
            w = 1.0 / np.square(np.array([x["sy"] for x in rows])[train])
            aint = np.sum(w[:, None] * x_draw[train] * y_draw[train], axis=0) / \
                   np.sum(w[:, None] * np.square(x_draw[train]), axis=0)
            pred_t2 = aint * x_draw[i]
            w0 = 1.0 / np.square(np.array([x["sy"] for x in rows])[train])
            pred_t0 = np.sum(w0[:, None] * y_draw[train], axis=0) / np.sum(w0)
            errors0.append(pred_t0 - y_draw[i])
            errors2.append(pred_t2 - y_draw[i])
            for model, pred in (("T0_constant_total_resistance", pred_t0),
                                ("T2_Ramon_Hoek_path", pred_t2)):
                records.append({
                    "within_pressure_eps_radius_rho": rho,
                    "cross_pressure_covariance": "assumed zero for this sensitivity scenario",
                    "heldout_pressure_bar": r["pressure_bar"], "model": model,
                    "draws": n_draws,
                    "pred_mean_LMH_bar": float(np.mean(pred)),
                    "pred_sd_LMH_bar": float(np.std(pred, ddof=1)),
                    "pred_q025_LMH_bar": float(np.quantile(pred, 0.025)),
                    "pred_q975_LMH_bar": float(np.quantile(pred, 0.975)),
                    "meaning": "SD-scale Monte Carlo scenario; not a confidence interval",
                })
        rmse0 = np.sqrt(np.mean(np.square(errors0), axis=0))
        rmse2 = np.sqrt(np.mean(np.square(errors2), axis=0))
        summaries.append({
            "within_pressure_eps_radius_rho": rho,
            "cross_pressure_covariance": "assumed zero for this sensitivity scenario",
            "draws": n_draws,
            "T0_LOO_RMSE_median_LMH_bar": float(np.median(rmse0)),
            "T0_LOO_RMSE_q025_LMH_bar": float(np.quantile(rmse0, 0.025)),
            "T0_LOO_RMSE_q975_LMH_bar": float(np.quantile(rmse0, 0.975)),
            "T2_LOO_RMSE_median_LMH_bar": float(np.median(rmse2)),
            "T2_LOO_RMSE_q025_LMH_bar": float(np.quantile(rmse2, 0.025)),
            "T2_LOO_RMSE_q975_LMH_bar": float(np.quantile(rmse2, 0.975)),
            "fraction_draws_T2_lower_RMSE": float(np.mean(rmse2 < rmse0)),
            "meaning": "paired SD-scale Monte Carlo sensitivity; not a posterior probability",
        })
    return records, summaries


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    rows = load_rows()
    loo_rows, rmse = loo(rows)
    covariance_rows, covariance_summary = covariance_sensitivity(rows)
    write_csv(OUT / "a2_leave_one_pressure_out.csv", loo_rows)
    write_csv(OUT / "a2_covariance_sensitivity.csv", covariance_rows)
    write_csv(OUT / "a2_covariance_loo_summary.csv", covariance_summary)
    print("A2-only LOO; direct observed permeance target; calculated thickness excluded")
    for r in loo_rows:
        print(f"{r['heldout_pressure_bar']:g} bar: observed={r['observed_LMH_bar']:.4f}, "
              f"T0={r['T0_predicted_LMH_bar']:.4f}, T2={r['T2_predicted_LMH_bar']:.4f} LMH/bar")
    print(f"LOO RMSE: T0={rmse['T0_constant_total_resistance']:.6f}; "
          f"T2={rmse['T2_Ramon_Hoek_path']:.6f} LMH/bar")
    print("Covariance sensitivity: rho(epsilon,r)=-0.9,0,+0.9; cross-pressure covariance=0 scenario.")
    print(f"Wrote {OUT.relative_to(ROOT)}/*.csv")


if __name__ == "__main__":
    main()
