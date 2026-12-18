"""benchmarks/compare_path_models.py — M9.6 diagnostic.
Compare Davenport dx_eff/dx (Table 1) with Danalou Ramon-Hoek 1/K (Table S3).
Both are path-length penalties, but at DIFFERENT aspect ratios H and DIFFERENT
surface-porosity measurement methods. Reads only real extracted data.
Run: python3 benchmarks/compare_path_models.py
"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"
# Davenport: pressure -> (eps_s, r_nm, ratio)
dav = {}
for r in csv.DictReader((P/"davenport2020_transport_path.csv").open()):
    pb = float(r["pressure_bar"]); eps = float(r["surface_porosity"])
    rnm = float(r["pore_radius_m"])*1e9; ratio = float(r["dx_eff_over_dx"])
    dav[pb] = (eps, rnm, ratio)
# Danalou: pressure -> eps, K
dan_eps, dan_K = {}, {}
for r in csv.DictReader((P/"danalou2026.csv").open()):
    if not r["pressure_hydraulic_bar"]: continue
    pb = float(r["pressure_hydraulic_bar"])
    if r["quantity"] == "surface_porosity_eps_s": dan_eps[pb] = float(r["value"])
    if r["quantity"] == "Ramon_Hoek_correction_K": dan_K[pb] = float(r["value"])
print("== Davenport (dx=50 nm, r=most-abundant PSD, eps from LLDP) ==")
print(" bar   eps_s   r_nm    H=dx/r   dx_eff/dx")
for pb in sorted(dav):
    eps, rnm, ratio = dav[pb]; H = 50.0/rnm
    print(f"{pb:5.0f} {eps:7.3f} {rnm:6.2f} {H:8.2f} {ratio:10.3f}")
print("== Danalou (delta_smooth=50 nm, r_p=10.4 nm mean, eps from SEM; H~5) ==")
print(" bar   eps_s    K      1/K")
for pb in sorted(dan_K):
    eps = dan_eps.get(pb, float('nan')); K = dan_K[pb]
    print(f"{pb:5.0f} {eps:7.3f} {K:6.3f} {1/K:8.3f}")
# nearest-eps cross-comparison
print("== nearest-eps cross-comparison (Davenport ratio vs Danalou 1/K) ==")
for pb in sorted(dav):
    eps, rnm, ratio = dav[pb]
    if pb == 0: continue
    nearest = min(dan_K, key=lambda q: abs(dan_eps.get(q, 9)-eps))
    e2 = dan_eps.get(nearest, float('nan')); invK = 1/dan_K[nearest]
    print(f"Dav {pb:3.0f}bar eps={eps:.3f} H={50/rnm:.1f} ratio={ratio:.3f}  |  "
          f"Dan {nearest:3.0f}bar eps={e2:.3f} H=5 1/K={invK:.3f}")
rows = []
for pb in sorted(dav):
    eps, rnm, ratio = dav[pb]
    rows.append(["Davenport2020", pb, eps, 50.0/rnm, ratio, "LLDP_most_abundant_r"])
for pb in sorted(dan_K):
    rows.append(["Danalou2026", pb, dan_eps.get(pb,""), 5.0, 1/dan_K[pb], "SEM_mean_r"])
with (P/"path_model_comparison.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["source","pressure_bar","eps_s","H_aspect","path_penalty","eps_method"])
    w.writerows(rows)
print("\nWrote path_model_comparison.csv")
print("FINDING: penalties are NOT directly transferable -- Davenport H~8 vs Danalou H~5,")
print("and eps_s measured by different methods (LLDP vs SEM). At similar eps~0.11,")
print("Davenport ratio~1.29 (H~8) < Danalou 1/K~1.49 (H=5), despite larger H.")
print("=> Davenport dx_eff method is NOT a pure Ramon-Hoek K; do not equate them.")
print("Ramon-Hoek(2012) K(eps,H) function itself is NOT in hand (only Danalou's 4 read-offs).")
