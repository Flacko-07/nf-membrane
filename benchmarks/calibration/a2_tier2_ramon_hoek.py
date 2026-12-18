#!/usr/bin/env python3
"""Reproduce A2 effective thickness using Ramon, Wong & Hoek (2012), Eq. 7.

Inputs are mean values transcribed from Davenport et al. (2020), Table 1.
No fitted coefficient is used. No A1/SW30 commercial Fig. 1 data are used.
The calculation is a plug-in estimate from reported means, not a sample-level
reconstruction. Uncertainty propagation is first-order and assumes independent
porosity and modal-radius errors; their covariance is not reported.
"""
from __future__ import annotations
import csv, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "a2_table1_source.csv"
OUTPUT = ROOT / "a2_ramonhoek_reproduction.csv"


def calc_deff(dx_nm: float, eps: float, r_nm: float) -> float:
    """Ramon et al. Eq. (7), simplified; eps is a fraction, r is nm."""
    if not (0.0 < eps < 1.0):
        raise ValueError(f"surface porosity must be between 0 and 1; got {eps}")
    if dx_nm <= 0 or r_nm <= 0:
        raise ValueError("thickness and pore radius must be positive")
    return dx_nm + (1.0 - eps) * r_nm * (math.sqrt(math.pi/(2.0*eps)) - 1.0)


def sigma_deff_independent(dx_nm: float, eps: float, sigma_eps: float,
                           r_nm: float, sigma_r_nm: float) -> float:
    """First-order delta-method SD; assumes Cov(eps,r)=0; dx treated exact."""
    q = math.sqrt(math.pi/(2.0*eps))
    d_deps = r_nm * (-(q - 1.0) - (1.0-eps)*q/(2.0*eps))
    d_dr = (1.0-eps) * (q - 1.0)
    return math.sqrt((d_deps*sigma_eps)**2 + (d_dr*sigma_r_nm)**2)


def fnum(row, key):
    val = row.get(key, "").strip()
    return float(val) if val else None

with SOURCE.open(newline="", encoding="utf-8") as f:
    source_rows = list(csv.DictReader(f))

out_rows = []
for row in source_rows:
    pressure = fnum(row, "compaction_pressure_bar")
    eps_pct = fnum(row, "surface_porosity_mean_pct")
    eps_sd_pct = fnum(row, "surface_porosity_sd_pct")
    r_nm = fnum(row, "modal_pore_radius_mean_nm")
    r_sd_nm = fnum(row, "modal_pore_radius_sd_nm")
    dx_nm = fnum(row, "selective_layer_thickness_nm")
    deff_reported = fnum(row, "reported_effective_thickness_nm")
    deff_reported_sd = fnum(row, "reported_effective_thickness_sd_nm")
    aobs = fnum(row, "observed_TFC_permeance_LMH_bar")
    aobs_sd = fnum(row, "observed_TFC_permeance_sd_LMH_bar")
    aint_reported = fnum(row, "reported_intrinsic_TFC_permeance_LMH_bar")
    aint_reported_sd = fnum(row, "reported_intrinsic_TFC_permeance_sd_LMH_bar")

    eps = eps_pct / 100.0
    sigma_eps = eps_sd_pct / 100.0
    deff_rh = calc_deff(dx_nm, eps, r_nm)
    deff_rh_sd = sigma_deff_independent(dx_nm, eps, sigma_eps, r_nm, r_sd_nm)
    h = dx_nm / r_nm

    aint_rh = (aobs * deff_rh / dx_nm) if aobs is not None else None
    deff_diff = deff_rh - deff_reported
    deff_diff_pct = 100.0 * deff_diff / deff_reported
    deff_diff_sd_units = deff_diff / deff_reported_sd if deff_reported_sd else None
    aint_diff = (aint_rh - aint_reported) if aint_rh is not None else None
    aint_diff_sd_units = (aint_diff / aint_reported_sd
                          if aint_diff is not None and aint_reported_sd else None)

    out_rows.append({
        "state": row["state"],
        "compaction_pressure_bar": "" if pressure is None else pressure,
        "surface_porosity_mean_fraction": eps,
        "surface_porosity_sd_fraction": sigma_eps,
        "modal_pore_radius_mean_nm_R1": r_nm,
        "modal_pore_radius_sd_nm": r_sd_nm,
        "selective_layer_thickness_nm_d": dx_nm,
        "film_to_pore_ratio_H_d_over_R1": h,
        "reported_Davenport_dx_eff_nm": deff_reported,
        "reported_Davenport_dx_eff_sd_nm": deff_reported_sd,
        "RamonHoek_Eq7_dx_eff_nm": deff_rh,
        "RamonHoek_Eq7_dx_eff_sd_delta_method_independent_nm": deff_rh_sd,
        "dx_eff_difference_RH_minus_Davenport_nm": deff_diff,
        "dx_eff_difference_pct_of_Davenport": deff_diff_pct,
        "dx_eff_difference_in_Davenport_SD": deff_diff_sd_units,
        "observed_A_obs_LMH_bar": "" if aobs is None else aobs,
        "observed_A_obs_sd_LMH_bar": "" if aobs_sd is None else aobs_sd,
        "RamonHoek_Eq4_A_int_from_predicted_dx_eff_LMH_bar": "" if aint_rh is None else aint_rh,
        "Davenport_reported_A_int_LMH_bar": "" if aint_reported is None else aint_reported,
        "Davenport_reported_A_int_sd_LMH_bar": "" if aint_reported_sd is None else aint_reported_sd,
        "A_int_difference_RH_minus_Davenport_LMH_bar": "" if aint_diff is None else aint_diff,
        "A_int_difference_in_Davenport_SD": "" if aint_diff_sd_units is None else aint_diff_sd_units,
        "porosity_mean_change_vs_pristine_percentage_points": "",
        "provenance": "Davenport et al. (2020) Table 1 inputs; Ramon et al. (2012) Eq. 7 and Eq. 4 derived outputs"
    })

# Add explicit mean-only pristine-to-30-bar comparison; do not call it a significance test.
pristine_eps = float(next(x["surface_porosity_mean_pct"] for x in source_rows if x["state"] == "pristine"))
for out in out_rows:
    if out["compaction_pressure_bar"] == 30:
        out["porosity_mean_change_vs_pristine_percentage_points"] = f"{float(out['surface_porosity_mean_fraction'])*100-pristine_eps:.6g}"

fields = list(out_rows[0].keys())
with OUTPUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(out_rows)

compacted = [r for r in out_rows if r["state"] == "compacted"]
aint_values = [float(r["RamonHoek_Eq4_A_int_from_predicted_dx_eff_LMH_bar"]) for r in compacted]
mean_aint = sum(aint_values)/len(aint_values)
sd_aint = math.sqrt(sum((x-mean_aint)**2 for x in aint_values)/(len(aint_values)-1))
cv_aint = 100*sd_aint/mean_aint
max_deff_sd_units = max(abs(float(r["dx_eff_difference_in_Davenport_SD"])) for r in out_rows)

print("A2 Ramon-Hoek Eq. 7 reproduction")
print("No fitted coefficient; only Davenport Table 1 mean inputs; A1 excluded.")
print("\nPressure | eps_s | r (nm) | dx_eff RH (nm) | Davenport dx_eff (nm) | diff / Davenport SD")
for r in out_rows:
    p = "pristine" if r["compaction_pressure_bar"] == "" else str(int(r["compaction_pressure_bar"]))
    print(f"{p:>8} | {100*float(r['surface_porosity_mean_fraction']):5.1f}% | "
          f"{float(r['modal_pore_radius_mean_nm_R1']):4.1f} | "
          f"{float(r['RamonHoek_Eq7_dx_eff_nm']):8.3f} | "
          f"{float(r['reported_Davenport_dx_eff_nm']):8.3f} | "
          f"{float(r['dx_eff_difference_in_Davenport_SD']):+7.3f}")
print(f"\nA_int reconstructed using A_int=A_obs*dx_eff/dx:")
for r in compacted:
    print(f"  {int(r['compaction_pressure_bar']):3d} bar: "
          f"{float(r['RamonHoek_Eq4_A_int_from_predicted_dx_eff_LMH_bar']):.4f} vs "
          f"Davenport {float(r['Davenport_reported_A_int_LMH_bar']):.2f} "
          f"+/- {float(r['Davenport_reported_A_int_sd_LMH_bar']):.2f} LMH/bar "
          f"({float(r['A_int_difference_in_Davenport_SD']):+.3f} SD)")
print(f"\nMean row-wise reconstructed A_int={mean_aint:.4f}; sample SD={sd_aint:.4f}; CV={cv_aint:.2f}%")
print(f"Largest |dx_eff difference| / Davenport reported SD = {max_deff_sd_units:.3f}")
print(f"Wrote {OUTPUT.name}")
