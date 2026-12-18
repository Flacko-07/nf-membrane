"""benchmarks/calibration/m9_11_phase2_calibrate_residual.py — M9.11 Phase 2.
Calibrates M_conf and H_c against the POST-UNLOADING residual thickness (SEM data).
Fixes the M9.10 failure by ensuring kappa grows large enough to match the ~60% thickness loss.
Run: python3 benchmarks/calibration/m9_11_phase2_calibrate_residual.py
"""
import csv, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import core.visco_compaction as vc
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)
DATA = ROOT/"research_data/processed/davenport_fig1b_thickness_wpd.csv"

# --- Load SEM Residual Data ---
sem_data = {}
with open(DATA) as f:
    for row in csv.DictReader(f):
        try:
            p = float(row['compaction_pressure_bar'])
            if p > 0: sem_data[p] = float(row['thickness_mean_digitized_um'])
        except (ValueError, KeyError): pass

L0 = 63.241
target_pressures = sorted(sem_data.keys())
target_thicknesses = [sem_data[p] for p in target_pressures]
print(f"Target SEM residual thicknesses: {dict(zip(target_pressures, target_thicknesses))}")

# --- Forward Model (Load -> Unload -> Recover) ---
def get_residual_thickness(P_bar, M_conf, H_c, kappa_max=0.90):
    nu = 0.30
    mu_eq  = M_conf * (1.0 - 2.0*nu) / (1.0 - nu)
    lam_eq = 2.0 * M_conf * nu / (1.0 - nu)
    p = vc.FullParams(mu_eq=mu_eq, lam_eq=lam_eq, mu_neq=0.0, lam_neq=0.0,
                      eta_D=1.0, H_c=H_c, eta_k=1.0e5, kmax=kappa_max)
    
    # 1. Load to steady state
    sig = -abs(P_bar) * 1.0e5
    lam, ev, k = 1.0, 0.0, 0.0
    dt = 0.05
    for step in range(8000):
        try:
            lam_n, ev_n, k_n, _, _ = vc.update_stress(sig, lam, ev, k, dt, p)
        except Exception: return None, None
        if step > 50 and abs(lam_n - lam) < 1e-10 and abs(k_n - k) < 1e-11:
            break
        lam, ev, k = lam_n, ev_n, k_n
        
    # 2. Unload and recover (instantaneous elastic recovery since mu_neq=0)
    sig = 0.0
    for _ in range(200):
        try:
            lam_r, ev_r, k_r, _, _ = vc.update_stress(sig, lam, ev, k, 0.1, p)
        except Exception: break
        if abs(lam_r - lam) < 1e-10: break
        lam, ev, k = lam_r, ev_r, k_r
        
    return L0 * lam, k

# --- Grid Search Optimization ---
print("\nRunning grid search for M_conf and H_c...")
best_err = float('inf')
best_params = None

# Search space: M_conf (1 to 20 MPa), H_c (0.1 to 8 MPa)
M_confs = [x * 1e6 for x in np.linspace(1.0, 30.0, 10)]
H_cs = [x * 1e6 for x in np.linspace(0.1, 10.0, 12)]


for Mc in M_confs:
    for Hc in H_cs:
        err_sum = 0.0
        valid = True
        for p_bar, target_thk in zip(target_pressures, target_thicknesses):
            res_thk, k_val = get_residual_thickness(p_bar, Mc, Hc)
            if res_thk is None: 
                valid = False; break
            err_sum += ((res_thk - target_thk) / L0)**2
        
        if valid and err_sum < best_err:
            best_err = err_sum
            best_params = (Mc, Hc)

if best_params is None:
    print('ERROR: No valid fit found in the search space. Widen the bounds.');
    sys.exit(1)
Mc_best, Hc_best = best_params
print("\n" + "="*60)
print(" M9.11 PHASE 2 CALIBRATION RESULTS (RESIDUAL THICKNESS)")
print("="*60)
print(f" Equilibrium Confined Modulus (M_conf) : {Mc_best/1e6:.2f} MPa")
print(f" Compaction Hardening (H_c)            : {Hc_best/1e6:.2f} MPa")
print(f" Max Compaction (kappa_max)            : 0.90 (fixed upper bound)")
print(f" Normalized RMSE                       : {math.sqrt(best_err/len(target_pressures)):.4f}")
print("="*60)

print(f"\n {'P(bar)':<8} {'Target(um)':<12} {'Predicted(um)':<14} {'Error(um)':<10} {'Final Kappa'}")
print(" " + "-"*55)
for p_bar, target_thk in zip(target_pressures, target_thicknesses):
    res_thk, k_val = get_residual_thickness(p_bar, Mc_best, Hc_best)
    print(f" {p_bar:<8.0f} {target_thk:<12.2f} {res_thk:<14.2f} {res_thk-target_thk:+.2f}      {k_val:.4f}")

# Save results
with open(OUT/"phase2_residual_calibration.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["parameter", "value", "unit"])
    w.writerow(["M_conf", Mc_best, "Pa"])
    w.writerow(["H_c", Hc_best, "Pa"])
    w.writerow(["kappa_max", 0.90, "-"])
print(f"\nSaved to {OUT/'phase2_residual_calibration.csv'}")
print("\nNEXT STEP: Re-run M9.10 Coupled Validation with these new parameters!")
