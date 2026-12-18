"""benchmarks/m9_9_calibration_readiness.py — M9.9 readiness / identifiability confirmation.
Demonstrates, with a labeled steady-state SURROGATE, that the current Phase-1 data
(1 informative point) underdetermines the 3 mechanical parameters. This is NOT the
calibration; it is the pre-fit identifiability proof. No scipy required.
Run: python3 benchmarks/m9_9_calibration_readiness.py
"""
import csv, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

# ---- Data (Davenport 2020, SW30-XLE support, prose endpoints) ----
L0 = 63e-6
data = [(0.0, 63e-6), (150e5, 26e-6)]          # (pressure Pa, thickness m)
lam_data = [(P, L/L0) for (P, L) in data]
print("Phase-1 mechanical data (Davenport 2020 SW30 support):")
for P, lam in lam_data:
    tag = "  <- reference (lambda=1 by construction, ZERO information)" if P==0 else ""
    print(f"  P={P/1e5:6.1f} bar   lambda={lam:.4f}{tag}")
n_informative = sum(1 for P,_ in lam_data if P > 0)
print(f"Informative points: {n_informative}.  Unknowns: 3 (M_conf, kappa_max, H_c).")

# ---- Steady-state SURROGATE (labeled; consistent limits, NOT the fitted model) ----
def lam_elastic(P, M_conf):
    # confined law sigma = M_conf (lam - 1/lam), sigma=-P  => closed form
    c = -P / M_conf
    return 0.5*(c + math.sqrt(c*c + 4.0))
def lam_total(P, M_conf, H_c, kappa_max):
    f = P/(P + H_c)                    # saturating irreversible-compaction fraction
    return lam_elastic(P, M_conf) * math.exp(-kappa_max * f)

# ---- Manifold: for a grid of (kappa_max, H_c), solve the M_conf that fits P=150 bar ----
P_target, lam_target = 150e5, 26e-6/L0
rows=[]; Mvals=[]
print("\nSolution manifold: M_conf required to hit lambda(150 bar)=%.4f"%lam_target)
print(f"{'kappa_max':>10} {'H_c(MPa)':>9} {'M_conf(MPa)':>12}  valid")
for kappa_max in [0.3, 0.5, 0.7, 0.9]:
    for H_c_MPa in [1.0, 5.0, 20.0]:
        H_c = H_c_MPa*1e6
        f = P_target/(P_target + H_c)
        need_lam_e = lam_target / math.exp(-kappa_max*f)   # = lam_target*exp(kappa_max*f)
        if need_lam_e >= 1.0:
            rows.append([kappa_max,H_c_MPa,"",False]); print(f"{kappa_max:10.2f} {H_c_MPa:9.1f} {'--':>12}  no (elastic would need tension)")
            continue
        c = need_lam_e - 1.0/need_lam_e
        M_conf = -P_target/c
        Mvals.append(M_conf)
        rows.append([kappa_max,H_c_MPa,M_conf/1e6,True])
        print(f"{kappa_max:10.2f} {H_c_MPa:9.1f} {M_conf/1e6:12.3f}  yes")

with (OUT/"m9_9_solution_manifold.csv").open("w",newline="") as f:
    w=csv.writer(f); w.writerow(["kappa_max","H_c_MPa","M_conf_MPa_to_fit_150bar","valid"]); w.writerows(rows)

if len(Mvals)>=2:
    print(f"\nM_conf consistent with the SINGLE data point spans "
          f"{min(Mvals)/1e6:.2f} .. {max(Mvals)/1e6:.2f} MPa "
          f"(factor {max(Mvals)/min(Mvals):.1f}x) across the valid (kappa_max, H_c) grid.")
print("\nVERDICT: UNDERDETERMINED.")
print("  1 informative point < 3 unknowns => 2-D solution manifold, no unique fit.")
print("  Fitting now would select an arbitrary point on a flat objective valley.")
print("\nREQUIRED to complete Phase 1 calibration (any ONE suffices):")
print("  (a) Digitize Davenport Fig 1B support-thickness curve (30/70/110/150 bar)")
print("      -> 4 points. Use research_data/metadata/digitization/fig1b_thickness.*")
print("  (b) Digitize Danalou Fig S12 thickness decline -> multi-point curve.")
print("  With >=4 points and 3 unknowns, the fit becomes over-determined and")
print("  M_conf, kappa_max, H_c separate via the CURVE SHAPE, not a single endpoint.")
