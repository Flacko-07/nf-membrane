"""benchmarks/m9_9_calibrate_phase1_real_data.py — M9.9 Phase 1 Calibration.
Uses the ACTUAL digitized Davenport Fig 1B data. Pure Python (no scipy/pandas).
Run: python3 benchmarks/m9_9_calibrate_phase1_real_data.py
"""
import csv
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "research_data" / "processed" / "davenport_fig1b_thickness_wpd.csv"
OUT = ROOT / "results" / "calibration"
OUT.mkdir(parents=True, exist_ok=True)

# --- Forward Model: Confined finite-strain compression + irreversible compaction ---
def lam_elastic(P, M_conf):
    c = -P / M_conf
    return 0.5 * (c + math.sqrt(c**2 + 4.0))

def lam_total(P, M_conf, kappa_max, H_c):
    f = P / (P + H_c)  # saturating irreversible-compaction fraction
    return lam_elastic(P, M_conf) * math.exp(-kappa_max * f)

def thickness_model(P, L0, M_conf, kappa_max, H_c):
    return L0 * lam_total(P, M_conf, kappa_max, H_c)

# --- Objective Function (Sum of Squared Errors normalized by L0) ---
def cost(params, P, L_meas, L0):
    M_conf, kappa_max, H_c = params
    if M_conf <= 0 or kappa_max <= 0 or H_c <= 0:
        return 1e9
    try:
        sse = 0.0
        for i in range(len(P)):
            L_pred = thickness_model(P[i], L0, M_conf, kappa_max, H_c)
            sse += ((L_pred - L_meas[i]) / L0) ** 2
        return sse
    except (ValueError, ZeroDivisionError, OverflowError):
        return 1e9

# --- Pure Python Nelder-Mead Optimizer ---
def clamp(x, bounds):
    return [min(max(val, bounds[0][i]), bounds[1][i]) for i, val in enumerate(x)]

def nelder_mead(f, x0, bounds, max_iter=5000, tol=1e-12):
    n = len(x0)
    simplex = [list(x0)]
    for i in range(n):
        point = list(x0)
        step = (bounds[1][i] - bounds[0][i]) * 0.15
        point[i] += step
        simplex.append(clamp(point, bounds))
    
    for iteration in range(max_iter):
        f_values = [f(p) for p in simplex]
        order = sorted(range(n+1), key=lambda k: f_values[k])
        simplex = [simplex[k] for k in order]
        f_values = [f_values[k] for k in order]
        
        if abs(f_values[-1] - f_values[0]) < tol:
            break
            
        centroid = [sum(p[i] for p in simplex[:-1])/n for i in range(n)]
        p_r = clamp([2*centroid[i] - simplex[-1][i] for i in range(n)], bounds)
        f_r = f(p_r)
        
        if f_values[0] <= f_r < f_values[-2]:
            simplex[-1] = p_r
        elif f_r < f_values[0]:
            p_e = clamp([centroid[i] + 2*(p_r[i]-centroid[i]) for i in range(n)], bounds)
            f_e = f(p_e)
            simplex[-1] = p_e if f_e < f_r else p_r
        else:
            p_c = clamp([centroid[i] + 0.5*(simplex[-1][i]-centroid[i]) for i in range(n)], bounds)
            if f(p_c) < f_values[-1]:
                simplex[-1] = p_c
            else:
                for i in range(1, n+1):
                    simplex[i] = clamp([simplex[0][j] + 0.5*(simplex[i][j]-simplex[0][j]) for j in range(n)], bounds)
                    
    return simplex[0], f_values[0]

# --- Main Execution ---
if not DATA.exists():
    print(f"FATAL: Data not found at {DATA}"); sys.exit(1)

P_data, L_data = [], []
with open(DATA, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        try:
            p = float(row['compaction_pressure_bar'])
            l = float(row['thickness_mean_digitized_um'])
            P_data.append(p)
            L_data.append(l)
        except (ValueError, KeyError):
            continue

L0 = L_data[0] # Pristine thickness (~63.24 um)
P_Pa = [p * 1e5 for p in P_data if p > 0] # Convert bar to Pa, exclude pristine
L_m = [l * 1e-6 for l, p in zip(L_data, P_data) if p > 0] # Convert um to m

print(f"Loaded {len(P_Pa)} informative data points from Davenport Fig 1B.")
print(f"Reference Thickness (L0): {L0:.3f} um\n")

# Initial guesses and physical bounds
# M_conf: 1 to 500 MPa. kappa_max: 0.1 to 0.9. H_c: 1 to 200 bar (converted to Pa)
x0 = [20e6, 0.60, 50e5] 
bounds = ([1e6, 0.1, 1e5], [500e6, 0.95, 300e5])

best_params, best_cost = nelder_mead(
    lambda params: cost(params, P_Pa, L_m, L0*1e-6), x0, bounds
)

M_conf_fit, kappa_max_fit, H_c_fit = best_params
print("="*50)
print(" M9.9 PHASE 1 CALIBRATION RESULTS (REAL DATA)")
print("="*50)
print(f" Equilibrium Confined Modulus (M_conf) : {M_conf_fit/1e6:.2f} MPa")
print(f" Max Irreversible Compaction (kappa_max): {kappa_max_fit:.4f} ({kappa_max_fit*100:.2f}%)")
print(f" Compaction Hardening (H_c)            : {H_c_fit/1e5:.2f} bar ({H_c_fit/1e6:.2f} MPa)")
print(f" Final Objective Cost (SSE normalized) : {best_cost:.6e}")
print("="*50)

# Goodness of Fit
print("\n Goodness of Fit (Predicted vs Digitized):")
print(f" {'Pressure (bar)':<15} {'Digitized (um)':<18} {'Predicted (um)':<18} {'Error (um)'}")
print("-" * 65)
for p_bar, l_um in zip(P_data, L_data):
    if p_bar == 0:
        pred = L0
    else:
        pred = thickness_model(p_bar * 1e5, L0*1e-6, M_conf_fit, kappa_max_fit, H_c_fit) * 1e6
    err = pred - l_um
    print(f" {p_bar:<15.1f} {l_um:<18.3f} {pred:<18.3f} {err:+.3f}")

# Save to CSV
with open(OUT / "phase1_calibration_results_real.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["parameter", "value", "unit"])
    w.writerow(["M_conf", M_conf_fit, "Pa"])
    w.writerow(["kappa_max", kappa_max_fit, "-"])
    w.writerow(["H_c", H_c_fit, "Pa"])
    w.writerow(["L0_pristine", L0, "um"])
print(f"\nSaved calibrated parameters to {OUT / 'phase1_calibration_results_real.csv'}")
