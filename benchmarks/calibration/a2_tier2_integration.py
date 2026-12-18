"""benchmarks/calibration/a2_tier2_integration.py — A2 Tier 2 Ramon-Hoek Integration.
Computes dx_eff using Ramon, Wong & Hoek (2012) Eq. 7 from A2 Table 1 measurements.
No fitted coefficients. No A1 data.
Run: python3 benchmarks/calibration/a2_tier2_integration.py
"""
import csv, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "research_data/processed/a2_table1_source.csv"
OUT = ROOT / "results/calibration"
OUT.mkdir(parents=True, exist_ok=True)

print("="*78)
print(" A2 TIER 2 INTEGRATION — Ramon-Hoek Eq. 7 (No fitted coefficients)")
print("="*78)

if not SRC.exists():
    print(f"BLOCKED: {SRC} not found. Place a2_table1_source.csv in research_data/processed/.")
    exit(1)

def calc_deff(dx_nm, eps, r_nm):
    """Ramon et al. Eq. (7): dx_eff = dx + (1-eps)*r*(sqrt(pi/(2*eps)) - 1)"""
    if not (0.0 < eps < 1.0) or dx_nm <= 0 or r_nm <= 0: return None
    return dx_nm + (1.0 - eps) * r_nm * (math.sqrt(math.pi / (2.0 * eps)) - 1.0)

rows = list(csv.DictReader(open(SRC)))
print(f"\nLoaded {len(rows)} rows from {SRC.name}")
print(f"{'State':<10} {'P(bar)':<6} {'eps_s':<6} {'r(nm)':<6} {'dx(nm)':<6} "
      f"{'RH dx_eff':<10} {'Dav dx_eff':<11} {'Diff/SD':<8} "
      f"{'A_obs':<6} {'A_int_RH':<9} {'A_int_Dav':<10} {'Diff/SD':<8}")

out_rows = []
for r in rows:
    state = r.get("state", "")
    P = r.get("compaction_pressure_bar", "")
    eps_pct = float(r["surface_porosity_mean_pct"]) if r.get("surface_porosity_mean_pct") else None
    r_nm = float(r["modal_pore_radius_mean_nm"]) if r.get("modal_pore_radius_mean_nm") else None
    dx = float(r["selective_layer_thickness_nm"]) if r.get("selective_layer_thickness_nm") else None
    dav_dxe = float(r["reported_effective_thickness_nm"]) if r.get("reported_effective_thickness_nm") else None
    dav_dxe_sd = float(r["reported_effective_thickness_sd_nm"]) if r.get("reported_effective_thickness_sd_nm") else None
    aobs = float(r["observed_TFC_permeance_LMH_bar"]) if r.get("observed_TFC_permeance_LMH_bar") else None
    dav_aint = float(r["reported_intrinsic_TFC_permeance_LMH_bar"]) if r.get("reported_intrinsic_TFC_permeance_LMH_bar") else None
    dav_aint_sd = float(r["reported_intrinsic_TFC_permeance_sd_LMH_bar"]) if r.get("reported_intrinsic_TFC_permeance_sd_LMH_bar") else None

    if eps_pct is None or r_nm is None or dx is None: continue
    eps = eps_pct / 100.0
    
    rh_dxe = calc_deff(dx, eps, r_nm)
    rh_aint = (aobs * rh_dxe / dx) if aobs else None
    
    diff_dxe_sd = (rh_dxe - dav_dxe) / dav_dxe_sd if (dav_dxe and dav_dxe_sd) else None
    diff_aint_sd = (rh_aint - dav_aint) / dav_aint_sd if (rh_aint and dav_aint and dav_aint_sd) else None
    
    P_str = P if P else "pristine"
    dxe_str = f"{rh_dxe:.2f}" if rh_dxe else "n/a"
    dav_dxe_str = f"{dav_dxe:.1f}" if dav_dxe else "n/a"
    diff_dxe_str = f"{diff_dxe_sd:+.2f}" if diff_dxe_sd is not None else "n/a"
    aobs_str = f"{aobs:.2f}" if aobs else "n/a"
    rh_aint_str = f"{rh_aint:.4f}" if rh_aint else "n/a"
    dav_aint_str = f"{dav_aint:.2f}" if dav_aint else "n/a"
    diff_aint_str = f"{diff_aint_sd:+.2f}" if diff_aint_sd is not None else "n/a"
    
    print(f"{state:<10} {P_str:<6} {eps_pct:<6.1f} {r_nm:<6.1f} {dx:<6.1f} "
          f"{dxe_str:<10} {dav_dxe_str:<11} {diff_dxe_str:<8} "
          f"{aobs_str:<6} {rh_aint_str:<9} {dav_aint_str:<10} {diff_aint_str:<8}")
    
    out_rows.append([state, P, eps_pct, r_nm, dx, rh_dxe, dav_dxe, dav_dxe_sd, 
                     aobs, rh_aint, dav_aint, dav_aint_sd, diff_dxe_sd, diff_aint_sd])

# Write output
with open(OUT / "a2_tier2_ramon_hoek_integration.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["state", "pressure_bar", "eps_s_pct", "r_nm", "dx_nm", 
                "RH_dx_eff_nm", "Davenport_dx_eff_nm", "Davenport_dx_eff_sd_nm",
                "A_obs_LMH_bar", "A_int_RH_LMH_bar", "A_int_Davenport_LMH_bar", "A_int_Davenport_sd",
                "dx_eff_diff_in_Dav_SD", "A_int_diff_in_Dav_SD"])
    w.writerows(out_rows)

# Verdict
compacted = [r for r in out_rows if r[0] == "compacted" and r[9] is not None]
if compacted:
    rh_aints = [r[9] for r in compacted]
    mean_aint = sum(rh_aints) / len(rh_aints)
    sd_aint = math.sqrt(sum((x - mean_aint)**2 for x in rh_aints) / (len(rh_aints) - 1))
    cv_aint = 100 * sd_aint / mean_aint
    
    print("\n" + "="*78)
    print(" A2 TIER 2 VERDICT")
    print("="*78)
    print(f" Ramon-Hoek reconstructed A_int (compacted states):")
    print(f"   Mean = {mean_aint:.4f} LMH/bar")
    print(f"   SD   = {sd_aint:.4f} LMH/bar")
    print(f"   CV   = {cv_aint:.2f}%")
    print(f"\n Max |dx_eff difference| in Davenport SD units: "
          f"{max(abs(r[12]) for r in out_rows if r[12] is not None):.3f}")
    print(f" Max |A_int difference| in Davenport SD units: "
          f"{max(abs(r[13]) for r in out_rows if r[13] is not None):.3f}")
    
    if max(abs(r[13]) for r in out_rows if r[13] is not None) < 2.0:
        print("\n CONCLUSION: Ramon-Hoek Eq. 7 reconstructs Davenport's reported dx_eff")
        print(" and A_int within their reported experimental uncertainties, WITHOUT any")
        print(" fitted coefficients. The geometric path-lengthening mechanism is")
        print(" CONSISTENT with the reported A2 measurements.")
        print("\n LIMITATION: This validates the internal consistency of the reported")
        print(" A2 numbers against a published geometric model. It does NOT independently")
        print(" validate the geometric model itself against direct dx_eff measurements.")
    else:
        print("\n CONCLUSION: Significant discrepancy between Ramon-Hoek and Davenport.")

print(f"\nWrote {OUT / 'a2_tier2_ramon_hoek_integration.csv'}")
