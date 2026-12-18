"""benchmarks/verify_davenport_table1.py — verify A_int = A_obs*(dx_eff/dx) from
Table 1 alone (SI derivation not required), and build the transport-path test
dataset (eps_s, r, dx_eff/dx) for M9.6 model comparison.
Values transcribed from Davenport 2020 Table 1 (10167258.pdf, sha256 f6473b8a...).
Run: python3 benchmarks/verify_davenport_table1.py
"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; P.mkdir(parents=True, exist_ok=True)
# (bar, eps_s, r_nm, dx_nm, dx_eff_nm, A_obs, A_obs_sd, A_int, A_int_sd) — Table 1
T = [(30,0.660,6.2,50.0,51.4,1.26,0.10,1.30,0.03),
     (70,0.116,6.1,50.0,64.7,0.99,0.03,1.28,0.05),
     (110,0.046,5.6,50.0,78.9,0.87,0.05,1.37,0.17),
     (150,0.022,5.8,50.0,93.5,0.72,0.02,1.35,0.12)]
rows = []
print("bar  ratio   A_int_calc  A_int_rep  |diff|  within_SD")
ok = True
for pb,eps,r,dx,dxe,ao,aos,ai,ais in T:
    ratio = dxe/dx; calc = ao*ratio; diff = abs(calc-ai); within = diff <= ais
    ok &= within
    print(f"{pb:4d} {ratio:6.3f} {calc:10.4f} {ai:10.2f} {diff:7.4f}  {within}")
    rows.append([pb,eps,r*1e-9,dx*1e-9,dxe*1e-9,ratio,ao,calc,ai,
                 "verified_from_Table1","10.1016/j.memsci.2020.118268"])
# pristine + 30-bar anomaly kept in path dataset (ratios without A_int)
for pb,eps,r,dxe in [(0,0.609,6.5,51.5),(30,0.660,6.2,51.4)]:
    rows.append([pb,eps,r*1e-9,50e-9,dxe*1e-9,dxe/50.0,"","","",
                 "path_ratio_only","10.1016/j.memsci.2020.118268"])
with (P/"davenport2020_transport_path.csv").open("w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["pressure_bar","surface_porosity","pore_radius_m","dx_m","dx_eff_m",
                "dx_eff_over_dx","A_obs_LMH_bar","A_int_calc","A_int_reported",
                "classification","source_doi"])
    w.writerows(rows)
assert ok, "relation failed — investigate before proceeding"
print("PASS: A_int = A_obs*(dx_eff/dx) verified at all 4 pressures (printed precision).")
print("Wrote davenport2020_transport_path.csv — M9.6 path-model test dataset.")
print("NOTE: dx_eff geometric METHOD (Davenport SI) still unavailable; any path model")
print("we build is ours, tested against these values, never claimed as their method.")
