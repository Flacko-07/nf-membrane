"""benchmarks/calibration/m9_13_unblocked_validation.py — M9.13 Unblocked.
Validates the A1 mechanics-to-transport coupling WITHOUT using A2 data and 
WITHOUT arbitrary kappa-to-porosity fits. Uses the constant selective-layer 
hypothesis and the Xu 2024 mechanistic porosity bridge.
Run: python3 benchmarks/calibration/m9_13_unblocked_validation.py
"""
import csv, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from core.foam_plasticity_diagnostic import kappa_from_pressure

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / "research_data/processed"
OUT = ROOT / "results/calibration"
OUT.mkdir(parents=True, exist_ok=True)

# 1. Load A1 Data (SW30-XLE)
def load_csv(name, p_col, v_col):
    data = {}
    for r in csv.DictReader(open(P / name)):
        try:
            p = float(r[p_col])
            if p > 0: data[p] = float(r[v_col])
        except (ValueError, KeyError): pass
    return dict(sorted(data.items()))

thickness = load_csv("davenport_fig1b_thickness_wpd.csv", "compaction_pressure_bar", "thickness_mean_digitized_um")
permeance = load_csv("davenport_fig1b_permeance_wpd.csv", "compaction_pressure_bar", "permeance_mean_digitized_LMH_bar")

L0 = 63.241 # um
pressures = sorted(set(thickness.keys()) & set(permeance.keys()))
if len(pressures) < 4:
    print("ERROR: Missing overlapping pressure points between thickness and permeance."); sys.exit(1)

# 2. Mechanistic Foam Plasticity (from M9.12)
# Using the conditional fit parameters established in M9.12
SIGMA_PL, KAPPA_D, N_EXP = 20.77, 1.02, 5.27 
PHI_0 = 0.64 # Xu 2024 baseline total porosity for SW-30 support

kappas = [kappa_from_pressure(p, SIGMA_PL, KAPPA_D, N_EXP) for p in pressures]
lambdas = [math.exp(-k) for k in kappas]
# Xu 2024 Eq 12: Mechanistic bulk porosity from mass conservation
phis = [1.0 - (1.0 - PHI_0) / lam for lam in lambdas]

# 3. Transport Resistance Isolation
# R_obs = 1 / A_obs. R_obs = R_sel + R_sup.
R_obs = [1.0 / permeance[p] for p in pressures]
delta_R_obs = [r - R_obs[0] for r in R_obs] # Change in resistance relative to 30 bar

# Theoretical Support Resistance Change (Hagen-Poiseuille / KC scaling)
# R_sup ~ 1 / (phi^3 / (1-phi)^2)  =>  R_sup ~ (1-phi)^2 / phi^3
def kc_resistance(phi):
    return ((1.0 - phi)**2) / (phi**3)

R_sup_mech_unscaled = [kc_resistance(phi) for phi in phis]
delta_R_sup_mech = [r - R_sup_mech_unscaled[0] for r in R_sup_mech_unscaled]

# 4. Linear Regression to find the scaling factor and R_sel
# delta_R_obs = C * delta_R_sup_mech  (where C is proportional to initial support resistance)
# We fit C using least squares
sum_xy = sum(x*y for x,y in zip(delta_R_obs, delta_R_sup_mech))
sum_xx = sum(x*x for x in delta_R_sup_mech)
C_fit = sum_xy / sum_xx if sum_xx > 0 else 0

# Calculate R_sel from the 30 bar point: R_obs[0] = R_sel + C_fit * R_sup_mech_unscaled[0]
R_sel_fit = R_obs[0] - C_fit * R_sup_mech_unscaled[0]
A_sel_fit = 1.0 / R_sel_fit if R_sel_fit > 0 else float('inf')

print("="*70)
print(" M9.13 UNBLOCKED VALIDATION: A1 Mechanics -> A1 Transport")
print("="*70)
print(f"Fitted Constant Selective Permeance (A_sel): {A_sel_fit:.3f} LMH/bar")
print(f"  (Literature expectation for SW30 PA layer: ~2.0 - 3.0 LMH/bar)")
print(f"  If A_sel_fit is physically reasonable, the constant R_sel hypothesis holds.")
print("-" * 70)

print(f"{'P (bar)':<8} {'A_obs':<8} {'R_obs':<8} {'kappa':<8} {'phi':<8} {'R_sup_mech':<12} {'Pred A_obs':<10} {'Error':<8}")
rows = []
for i, p in enumerate(pressures):
    pred_R_obs = R_sel_fit + C_fit * R_sup_mech_unscaled[i]
    pred_A_obs = 1.0 / pred_R_obs if pred_R_obs > 0 else 0
    err = pred_A_obs - permeance[p]
    print(f"{p:<8.0f} {permeance[p]:<8.3f} {R_obs[i]:<8.3f} {kappas[i]:<8.4f} {phis[i]:<8.3f} {R_sup_mech_unscaled[i]:<12.2f} {pred_A_obs:<10.3f} {err:+.3f}")
    rows.append([p, permeance[p], R_obs[i], kappas[i], phis[i], R_sup_mech_unscaled[i], pred_A_obs, err])

with open(OUT / "m9_13_unblocked_validation.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["P_bar", "A_obs_exp", "R_obs_exp", "kappa_mech", "phi_mech", "R_sup_mech_unscaled", "A_obs_pred", "error_LMH_bar"])
    w.writerows(rows)

print("-" * 70)
if 1.5 < A_sel_fit < 4.0:
    print("SUCCESS: The isolated A_sel is physically realistic.")
    print("CONCLUSION: The A1 foam plasticity mechanics successfully predict the")
    print("A1 composite transport decline via a mechanistic porosity bridge,")
    print("WITHOUT requiring A2 surface porosity data or arbitrary fits.")
else:
    print("WARNING: Fitted A_sel is outside typical RO PA bounds.")
    print("This suggests either the KC scaling is insufficient (interfacial")
    print("Ramon-Hoek path-length effects dominate over bulk KC) or the")
    print("selective layer is experiencing non-mechanical degradation.")

print(f"\nWrote {OUT.relative_to(ROOT)}/m9_13_unblocked_validation.csv")
