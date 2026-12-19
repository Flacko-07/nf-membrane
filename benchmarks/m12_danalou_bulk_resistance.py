"""Held-out resistance-in-series check against Danalou et al. (2026) Table S3.

Only the 0-bar TFC and support permeances determine a constant PA permeance.
The 55/80/100-bar composite measurements are then predictions. No interfacial
parameter is fitted. This tests whether bulk-support resistance alone can explain
the measured TFC permeance trend for the Veolia AD membrane.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research_data" / "processed" / "danalou2026.csv"
OUT = ROOT / "results" / "m12"


def main() -> None:
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    support: dict[float, float] = {}
    tfc: dict[float, float] = {}
    for row in rows:
        if not row["pressure_hydraulic_bar"] or row["unit"] != "LMH/bar":
            continue
        pressure = float(row["pressure_hydraulic_bar"])
        value = float(row["value"])
        if row["quantity"] == "support_permeability_strain_corrected":
            support[pressure] = value
        elif row["quantity"] == "TFC_water_permeance_measured":
            tfc[pressure] = value

    if 0.0 not in support or 0.0 not in tfc:
        raise ValueError("Danalou Table S3 must contain 0-bar support and TFC values")
    held_out = sorted(p for p in support.keys() & tfc.keys() if p > 0.0)
    if held_out != [55.0, 80.0, 100.0]:
        raise ValueError(f"unexpected held-out pressure grid: {held_out}")

    # Series resistances: 1/A_TFC = 1/A_PA + 1/A_support.
    r_pa = 1.0 / tfc[0.0] - 1.0 / support[0.0]
    if r_pa <= 0.0:
        raise ValueError("baseline TFC permeance must be below support permeance")
    a_pa = 1.0 / r_pa
    records = []
    for pressure in [0.0, *held_out]:
        prediction = 1.0 / (r_pa + 1.0 / support[pressure])
        observed = tfc[pressure]
        base_tfc_resistance = 1.0 / tfc[0.0]
        total_resistance_increase = 1.0 / observed - base_tfc_resistance
        support_resistance_increase = 1.0 / support[pressure] - 1.0 / support[0.0]
        observed_decline = tfc[0.0] - observed
        predicted_decline = tfc[0.0] - prediction
        records.append({
            "source_doi": "10.1021/acs.est.6c02708",
            "source_location": "Supporting Information, Table S3 (p. S19)",
            "membrane": "Veolia AD seawater TFC",
            "pressure_hydraulic_bar": pressure,
            "support_permeability_strain_corrected_LMH_bar": support[pressure],
            "observed_TFC_permeance_LMH_bar": observed,
            "bulk_support_only_predicted_TFC_permeance_LMH_bar": prediction,
            "prediction_error_LMH_bar": prediction - observed,
            "prediction_error_percent_of_observed": 100.0 * (prediction / observed - 1.0),
            "fraction_of_observed_permeance_decline_explained": (
                predicted_decline / observed_decline if observed_decline else 0.0
            ),
            "fraction_of_incremental_total_resistance_from_support": (
                support_resistance_increase / total_resistance_increase
                if total_resistance_increase else 0.0
            ),
            "status": "baseline calibrated at 0 bar; pressure point held out",
        })

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "danalou_bulk_only_predictions.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

    summary = {
        "analysis": "constant selective-layer plus measured bulk-support resistance in series",
        "source_doi": "10.1021/acs.est.6c02708",
        "source_location": "Supporting Information, Table S3 (p. S19)",
        "baseline_calibration_pressure_bar": 0,
        "held_out_pressures_bar": held_out,
        "fitted_baseline_PA_permeance_LMH_bar": a_pa,
        "support_permeability_drop_0_to_100_bar_fraction": 1.0 - support[100.0] / support[0.0],
        "TFC_permeance_drop_0_to_100_bar_fraction": 1.0 - tfc[100.0] / tfc[0.0],
        "bulk_only_fraction_of_observed_permeance_decline_explained_at_100_bar": records[-1][
            "fraction_of_observed_permeance_decline_explained"
        ],
        "bulk_only_fraction_of_incremental_total_resistance_at_100_bar": records[-1][
            "fraction_of_incremental_total_resistance_from_support"
        ],
        "interpretation": (
            "Bulk-support resistance alone overpredicts held-out TFC permeance. "
            "This rejects the constant-PA, bulk-support-only resistance baseline "
            "for this membrane; it does not identify an interfacial mechanism or "
            "validate transfer to SW30-XLE/A1."
        ),
        "excluded_from_fit": "55, 80 and 100 bar composite TFC measurements",
    }
    (OUT / "danalou_bulk_only_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Fitted 0-bar PA permeance: {a_pa:.6f} LMH/bar")
    for row in records[1:]:
        print(
            f"{row['pressure_hydraulic_bar']:g} bar: predicted "
            f"{row['bulk_support_only_predicted_TFC_permeance_LMH_bar']:.4f}, "
            f"observed {row['observed_TFC_permeance_LMH_bar']:.4f} LMH/bar; "
            f"error {row['prediction_error_percent_of_observed']:.1f}%"
        )
    print(f"Wrote results/m12/danalou_bulk_only_predictions.csv and summary JSON")


if __name__ == "__main__":
    main()
