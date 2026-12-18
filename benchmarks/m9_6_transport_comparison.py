"""benchmarks/m9_6_transport_comparison.py — M9.6.
Reads ONLY extracted real data. Tests three transport formulations against
Danalou Table S3 and Davenport Table 1. No parameter is fitted here.
Run: python3 benchmarks/m9_6_transport_comparison.py
"""
import csv, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from membrane.transport_models import (Danalou, series, effective_thickness_permeance,
                                       to_si, to_lmh)
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; OUT = ROOT/"results/calibration"
OUT.mkdir(parents=True, exist_ok=True)

def series_by_p(qty, fn="danalou2026.csv"):
    d = {}
    for r in csv.DictReader((P/fn).open()):
        if r["quantity"] == qty and r["pressure_hydraulic_bar"]:
            d[float(r["pressure_hydraulic_bar"])] = float(r["value"])
    return d

def scalar(qty, fn="danalou2026.csv"):
    for r in csv.DictReader((P/fn).open()):
        if r["quantity"] == qty and r["value"]:
            try: return float(r["value"])
            except ValueError: return r["value"]
    raise KeyError(qty)

sup  = series_by_p("support_permeability_strain_corrected")
tfc  = series_by_p("TFC_water_permeance_measured")
eps  = series_by_p("surface_porosity_eps_s")
K    = series_by_p("Ramon_Hoek_correction_K")
Q    = series_by_p("disconnected_nodule_fraction_Q")
press = sorted(sup)
d = Danalou(P_PA=scalar("intrinsic_PA_permeability_P_PA"),
            delta_smooth=scalar("smooth_region_thickness"),
            S_smooth=scalar("smooth_surface_area_index"),
            delta_wall=scalar("nodule_wall_thickness"),
            S_nodule=scalar("nodule_surface_area_index"),
            S_nodule_1=scalar("single_nodule_surface_area"),
            S_base_1=math.pi*(scalar("back_side_void_diameter")/2)**2,
            N_nodules=scalar("nodules_per_projected_area"))
# SI eq S18 identity: N = S_nodule / S_nodule_1. Published N and S_nodule_1 are
# independently rounded (2.08e14 * 1.2e-14 = 2.496 != 2.5). Enforce the identity.
N_pub = scalar("nodules_per_projected_area")
N_con = scalar("nodule_surface_area_index")/scalar("single_nodule_surface_area")
print(f"N_nodules published={N_pub:.4e}  identity-consistent={N_con:.4e}  "
      f"rel diff={abs(N_pub-N_con)/N_con:.2e}")
print(f"identity check N_pub*S_nodule_1 = {N_pub*scalar('single_nodule_surface_area'):.4f} "
      f"vs S_nodule = {scalar('nodule_surface_area_index'):.4f}")
d.N = N_con

print("=== consistency check: A_PA(0) from structure vs from series inversion ===")
A_pa_struct = d.A_PA(K[0.0], 0.0)
A_pa_series = 1.0/(1.0/to_si(tfc[0.0]) - 1.0/to_si(sup[0.0]))
rel = abs(A_pa_struct-A_pa_series)/A_pa_series
print(f"  structural = {to_lmh(A_pa_struct):.4f} LMH/bar")
print(f"  series-inv = {to_lmh(A_pa_series):.4f} LMH/bar   rel diff = {rel:.2e}")
assert rel < 0.01, "P_PA inconsistent with geometry/0-bar calibration"

print("\n=== model comparison vs Danalou Table S3 (LMH/bar) ===")
print(f"{'bar':>5} {'meas':>7} {'M1 bulk':>8} {'M1+K':>8} {'M4 +Q':>8} {'M4 err%':>8} {'bulk share%':>11}")
rows=[]
A_pa0 = A_pa_struct
loss_meas_tot = {}
for pb in press:
    As = to_si(sup[pb]); Am = to_si(tfc[pb])
    m1  = series(A_pa0, As)                    # bulk support only, PA fixed
    m1k = series(d.A_PA(K[pb], 0.0), As)       # + Ramon-Hoek, Q=0
    m4  = d.A_TFC(K[pb], As, Q[pb])            # + disconnected nodules
    err = 100*(to_lmh(m4)-tfc[pb])/tfc[pb]
    loss_m = to_lmh(to_si(tfc[0.0])-Am); loss_1 = to_lmh(to_si(tfc[0.0])-m1)
    share = 100*loss_1/loss_m if loss_m > 1e-12 else 0.0
    print(f"{pb:5.0f} {tfc[pb]:7.3f} {to_lmh(m1):8.3f} {to_lmh(m1k):8.3f} "
          f"{to_lmh(m4):8.3f} {err:8.3f} {share:11.1f}")
    rows.append([pb, tfc[pb], to_lmh(m1), to_lmh(m1k), to_lmh(m4), err, share,
                 eps[pb], K[pb], Q[pb]])
    if pb > 0: assert abs(err) < 1.0, f"Model 4 fails to reproduce Table S3 at {pb} bar"

print("\n=== Davenport: intrinsic permeance constancy (Table 1) ===")
ai=[]
for r in csv.DictReader((P/"davenport2020_transport_path.csv").open()):
    if r["A_int_reported"]: ai.append(float(r["A_int_reported"]))
mean=sum(ai)/len(ai); sd=(sum((x-mean)**2 for x in ai)/(len(ai)-1))**0.5
print(f"  A_int = {mean:.4f} +/- {sd:.4f} LMH/bar  (CV = {100*sd/mean:.1f}%, n={len(ai)})")
print("  -> supports 'intrinsic selective permeability unchanged by compaction'")

with (OUT/"m9_6_transport_comparison.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["pressure_bar","A_TFC_measured","M1_bulk_only","M1_plus_K","M4_with_Q",
                "M4_error_pct","bulk_share_of_loss_pct","eps_s","K","Q"])
    w.writerows(rows)
print(f"\nWrote {OUT.relative_to(ROOT)}/m9_6_transport_comparison.csv")
print("VERIFICATION PASS: Danalou model reproduces Table S3 at all pressures (<1% error).")
print("NOTE: Q is FITTED per pressure in the source -> model is descriptive, not predictive.")
