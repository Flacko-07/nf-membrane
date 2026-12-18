"""benchmarks/m9_9_calibrate_phase1.py — M9.9 Phase 1 Calibration (Pure Python).
No external dependencies (no pandas, numpy, scipy). Uses Nelder-Mead for optimization.
Reads digitized Davenport Fig 1B support thickness data, fits the 3 mechanical
parameters (M_conf, kappa_max, H_c) using non-linear least squares.
Run: python3 benchmarks/m9_9_calibrate_phase1.py
"""
import csv
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "research_data" / "processed" / "davenport_fig1b_thickness_wpd.csv"
OUT = ROOT / "results" / "calibration"
OUT.mkdir(parents=True, exist_ok=True)

# --- Forward Model ---
def lam_elastic(P, M_conf):
    c = -P / M_conf
    return 0.5 * (c + math.sqrt(c**2 + 4.0))

def lam_total(P, M_conf, kappa_max, H_c):
    f = P / (P + H_c)  # saturating irreversible-compaction fraction
    return lam_elastic(P, M_conf) * math.exp(-kappa_max * f)

def thickness_model(P, L0, M_conf, kappa_max, H_c):
    return L0 * lam_total(P, M_conf, kappa_max, H_c)

# --- Objective Function ---
def cost(params, P, L_meas, L0):
    M_conf, kappa_max, H_c = params
    if M_conf <= 0 or kappa_max <= 0 or H_c <= 0:
        return 1e6
    try:
        res_sq_sum = 0.0
        for i in range(len(P)):
            L_pred = thickness_model(P[i], L0, M_conf, kappa_max, H_c)
            res = (L_pred - L_meas[i]) / L0
            res_sq_sum += res * res
        return res_sq_sum
    except (ValueError, ZeroDivisionError, OverflowError):
        return 1e6

# --- Nelder-Mead Optimization ---
def clamp(x, bounds):
    return [min(max(val, bounds[0][i]), bounds[1][i]) for i, val in enumerate(x)]

def nelder_mead(f, x0, bounds, max_iter=2000, tol=1e-10):
    n = len(x0)
    # Create initial simplex
    simplex = [list(x0)]
    for i in range(n):
        point = list(x0)
        step = (bounds[1][i] - bounds[0][i]) * 0.1
        if step == 0: step = 0.001 * abs(x0[i]) if x0[i] != 0 else 0.001
        point[i] += step
        point = clamp(point, bounds)
        simplex.append(point)
    
    for _ in range(max_iter):
        # Evaluate
        f_values = [f(p) for p in simplex]
        # Sort
        order = sorted(range(n+1), key=lambda k: f_values[k])
        simplex = [simplex[k] for k in order]
        f_values = [f_values[k] for k in order]
        
        if abs(f_values[-1] - f_values[0]) < tol:
            break
            
        # Centroid (excluding worst)
        centroid = [sum(p[i] for p in simplex[:-1])/n for i in range(n)]
        
        # Reflection
        p_r = [2*centroid[i] - simplex[-1][i] for i in range(n)]
        p_r = clamp(p_r, bounds)
        f_r = f(p_r)
        
        if f_values[0] <= f_r < f_values[-2]:
            simplex[-1] = p_r
        elif f_r < f_values[0]:
            # Expansion
            p_e = [centroid[i] + 2*(p_r[i]-centroid[i]) for i in range(n)]
            p_e = clamp(p_e, bounds)
            f_e = f(p_e)
            if f_e < f_r:
                simplex[-1] = p_e
            else:
                simplex[-1] = p_r
        else:
            # Contraction
            p_c = [centroid[i] + 0.5*(simplex[-1][i]-centroid[i]) for i in range(n)]
            p_c = clamp(p_c, bounds)
            f_c = f(p_c)
            if f_c < f_values[-1]:
                simplex[-1] = p_c
            else:
                # Shrink
                for i in range(1, n+1):
                    simplex[i] = [simplex[0][j] + 0.5*(simplex[i][j]-simplex[0][j]) for j in range(n)]
                    simplex[i] = clamp(simplex[i], bounds)
                    
    return simplex[0], f_values[0]

# --- Main Execution ---
if not DATA.exists():
    print(f"DATA NOT FOUND: {DATA}")
    print("Please digitize Davenport Fig 1B (blue series) and save the CSV to the path above.")
    sys.exit(1)

# Load data using csv module
P_data = []
L_data = []
with open(DATA, 'r') as f:
    reader = csv.reader(f)
    header = next(reader, None)
    for row in reader:
        if len(row) >= 2:
            try:
                p = float(row[0])
                l = float(row[1])
                if p > 0: # Filter pristine
                    P_data.append(p)
                    L_data.append(l)
            except ValueError:
                continue

L0 = 63.0 # um
P_Pa = [p * 1e5 for p in P_data] # bar to Pa
L_m = [l * 1e-6 for l in L_data] # um to m
L0_m = L0 * 1e-6

print(f"Loaded {len(P_data)} data points: {P_data} bar")
if len(P_data) < 3:
    print("WARNING: Fewer than 3 data points. Calibration will be underdetermined.")

# Bounds
x0 = [10e6, 0.5, 10e6] # M_conf, kappa_max, H_c
bounds = ([1e6, 0.1, 1e5], [1e9, 0.9, 1e8])

# Optimize
best_params, best_cost = nelder_mead(
    lambda params: cost(params, P_Pa, L_m, L0_m),
    x0, bounds
)

M_conf_fit, kappa_max_fit, H_c_fit = best_params
print("\n=== M9.9 Phase 1 Calibration Results (Pure Python) ===")
print(f"M_conf    = {M_conf_fit/1e6:.2f} MPa")
print(f"kappa_max = {kappa_max_fit:.3f}")
print(f"H_c       = {H_c_fit/1e6:.2f} MPa")
print(f"Cost (sum of squared normalized residuals) = {best_cost:.4e}")

# Save results
with open(OUT / "phase1_calibration_results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["parameter", "value", "unit"])
    w.writerow(["M_conf", M_conf_fit, "Pa"])
    w.writerow(["kappa_max", kappa_max_fit, "-"])
    w.writerow(["H_c", H_c_fit, "Pa"])

print(f"\nSaved to {OUT / 'phase1_calibration_results.csv'}")
print("NOTE: Confidence intervals skipped (pure Python, no Jacobian from scipy).")
print("For rigorous CI, use the full model with more data.")
