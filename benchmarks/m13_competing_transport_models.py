"""Reproduce M13 T0/T1 pressure-held-out resistance comparisons.

T0 is constant composite permeance, calibrated at 0 bar. T1 adds the reported
Danalou support permeance in series with one constant selective-layer resistance,
also calibrated at 0 bar. No interface parameter is fit because independent
interfacial connectivity observations are unavailable.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research_data" / "processed" / "danalou2026.csv"
OUT = ROOT / "results" / "m13"
HELD_OUT = (55.0, 80.0, 100.0)


def load_danalou(path: Path = SOURCE) -> tuple[dict[float, float], dict[float, float]]:
    support: dict[float, float] = {}
    tfc: dict[float, float] = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            pressure_text = row.get("pressure_hydraulic_bar", "")
            if not pressure_text or row.get("unit") != "LMH/bar":
                continue
            pressure = float(pressure_text)
            value = float(row["value"])
            if row["quantity"] == "support_permeability_strain_corrected":
                support[pressure] = value
            elif row["quantity"] == "TFC_water_permeance_measured":
                tfc[pressure] = value
    return support, tfc


def compare_models(
    support: dict[float, float], tfc: dict[float, float]
) -> tuple[list[dict[str, float | str]], dict[str, object]]:
    if 0.0 not in support or 0.0 not in tfc:
        raise ValueError("Danalou Table S3 requires support and TFC values at 0 bar")
    if any(p not in support or p not in tfc for p in HELD_OUT):
        raise ValueError(f"required held-out pressure grid is {HELD_OUT}")
    if any(v <= 0.0 or not math.isfinite(v) for v in (*support.values(), *tfc.values())):
        raise ValueError("permeances must be finite and positive")

    # T0: a constant composite permeance, fit at 0 bar.
    a_t0 = tfc[0.0]
    # T1: R_TFC = R_PA + R_support, with R_PA determined at 0 bar.
    r_pa = 1.0 / tfc[0.0] - 1.0 / support[0.0]
    if r_pa <= 0.0:
        raise ValueError("baseline selective-layer resistance must be positive")
    a_pa = 1.0 / r_pa

    points: list[dict[str, float | str]] = []
    for pressure in (0.0, *HELD_OUT):
        a_t1 = 1.0 / (r_pa + 1.0 / support[pressure])
        observed = tfc[pressure]
        points.append({
            "doi": "10.1021/acs.est.6c02708",
            "source_location": "SI Table S3, p. S19",
            "pressure_bar": pressure,
            "support_permeance_lmh_bar": support[pressure],
            "observed_tfc_permeance_lmh_bar": observed,
            "T0_constant_composite_prediction_lmh_bar": a_t0,
            "T1_constant_PA_plus_measured_support_prediction_lmh_bar": a_t1,
            "T0_error_lmh_bar": a_t0 - observed,
            "T1_error_lmh_bar": a_t1 - observed,
            "evaluation": "calibration" if pressure == 0.0 else "held_out",
        })

    holdout = points[1:]
    metrics: dict[str, dict[str, float]] = {}
    for model, error_key, prediction_key in (
        ("T0", "T0_error_lmh_bar", "T0_constant_composite_prediction_lmh_bar"),
        ("T1", "T1_error_lmh_bar", "T1_constant_PA_plus_measured_support_prediction_lmh_bar"),
    ):
        errors = [float(p[error_key]) for p in holdout]
        observed = [float(p["observed_tfc_permeance_lmh_bar"]) for p in holdout]
        predictions = [float(p[prediction_key]) for p in holdout]
        metrics[model] = {
            "n_held_out": len(holdout),
            "mae_lmh_bar": sum(abs(e) for e in errors) / len(errors),
            "rmse_lmh_bar": math.sqrt(sum(e * e for e in errors) / len(errors)),
            "mape_percent": 100.0 * sum(abs(e) / y for e, y in zip(errors, observed)) / len(errors),
            "baseline_calibration_permeance_lmh_bar": a_t0 if model == "T0" else a_pa,
            "held_out_prediction_min_lmh_bar": min(predictions),
            "held_out_prediction_max_lmh_bar": max(predictions),
        }

    summary: dict[str, object] = {
        "source_doi": "10.1021/acs.est.6c02708",
        "source_location": "Supporting Information, Table S3 (p. S19)",
        "membrane": "Veolia AD seawater TFC",
        "calibration_pressure_bar": 0,
        "held_out_pressures_bar": list(HELD_OUT),
        "T0_definition": "A_TFC(p) = A_TFC(0)",
        "T1_definition": "1/A_TFC(p) = 1/A_PA + 1/A_support(p); A_PA fitted only at 0 bar",
        "T1_fitted_PA_permeance_lmh_bar": a_pa,
        "held_out_metrics": metrics,
        "T2_status": "not fit: independent interface-connectivity regressor and calibration data absent",
        "uncertainty": {
            "experimental_standard_errors": None,
            "sample_counts": None,
            "covariance": None,
            "note": "Source SI Table S3 provides point values without n or uncertainty; metrics are deterministic point comparisons, not confidence intervals.",
        },
        "identifiability": {
            "T0": "one baseline observation identifies its single constant permeance; no pressure dependence is predicted",
            "T1": "given measured support permeance, one baseline observation identifies one positive constant PA resistance; three pressure points are held out",
            "T2": "not structurally identifiable from available evidence: no independently measured, state-matched interface-connectivity variable; Danalou Q is fitted to TFC transport",
        },
        "limitations": [
            "The resistance model is a simple series baseline, not the full Danalou model.",
            "No inference transfers to Davenport A1/SW30-XLE.",
            "150-bar TFC permeance has no paired Table S3 support observation and is excluded.",
            "No uncertainty interval can be inferred from the reported point values.",
        ],
    }
    return points, summary


def write_outputs(out: Path = OUT) -> tuple[list[dict[str, float | str]], dict[str, object]]:
    support, tfc = load_danalou()
    points, summary = compare_models(support, tfc)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "transport_model_predictions.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(points[0]))
        writer.writeheader()
        writer.writerows(points)
    (out / "transport_model_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return points, summary


if __name__ == "__main__":
    points, summary = write_outputs()
    for model, values in summary["held_out_metrics"].items():
        print(f"{model}: held-out RMSE {values['rmse_lmh_bar']:.4f} LMH/bar; "
              f"MAPE {values['mape_percent']:.1f}%")
    print(f"Wrote {OUT / 'transport_model_predictions.csv'} and summary JSON")
