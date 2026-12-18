"""benchmarks/generate_parameter_bounds.py — M9.8
Generates the strict parameter bounds and identifiability registry for calibration.
Run: python3 benchmarks/generate_parameter_bounds.py
"""
import csv, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

hdr = ["parameter", "module", "identifiability", "action", "lower_bound", "upper_bound", 
       "initial_guess", "source/justification"]
rows = [
    # Phase 1: Mechanics
    ["M_conf", "hyperelastic", "IDENTIFIABLE (combined)", "CALIBRATE", "1e6", "5e7", "7e6", 
     "Davenport thickness 63->26um. mu_eq and lam_eq are collinear; fit M_conf = mu + lam/2"],
    ["kappa_max", "compaction", "IDENTIFIABLE (bounded)", "CALIBRATE", "0.4", "0.6", "0.5", 
     "Max thickness reduction lambda_min = 26/63 = 0.413. kappa_max = -ln(0.413) = 0.88 (bulk)"],
    ["H_c", "compaction", "IDENTIFIABLE (shape)", "CALIBRATE", "1e5", "1e7", "1e6", 
     "Controls hardening curve shape. Fit to intermediate pressures (30, 70, 110 bar)"],
    ["eta_k", "compaction", "WEAKLY IDENTIFIABLE", "FIX_SMALL", "1e8", "1e10", "1e9", 
     "Compaction is near-instantaneous (Davenport Fig S2). Set small to approximate rate-independence"],
    
    # Phase 2: Viscoelasticity
    ["mu_neq", "viscoelastic", "UNIDENTIFIABLE (steady-state)", "FIX_LITERATURE", "1e6", "1e8", "5e7", 
     "Fix from Xu 2024 SW-30/NF-90 fits. No time-resolved data in Davenport/Danalou"],
    ["eta_D", "viscoelastic", "UNIDENTIFIABLE (steady-state)", "FIX_LITERATURE", "1e8", "1e10", "2e8", 
     "Fix from Xu 2024. tau_D = eta_D/mu_neq ~ 200-1500s"],
    
    # Phase 3: Transport
    ["P_PA", "transport", "IDENTIFIABLE (0-bar intercept)", "FIX_DANALOU", "4.37e-20", "4.37e-20", "4.37e-20", 
     "Intrinsic PA permeability. Fixed to Danalou SI S4.3 calibrated value"],
    ["k0_support", "transport", "INVALIDATED (eps_s artifact)", "DO_NOT_FIT", "", "", "", 
     "M9.7 proved SEM eps_s over-reports pore loss. Do not use KC with eps_s. Use Danalou A_Support,SC"],
]

with (OUT/"parameter_bounds_registry.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(rows)

# Also write a JSON for scipy.optimize bounds
bounds_json = {}
for r in rows:
    if r[3] in ["CALIBRATE", "FIX_SMALL"]:
        bounds_json[r[0]] = {
            "bounds": [float(r[4]), float(r[5])],
            "x0": float(r[6]),
            "action": r[3]
        }
with (OUT/"calibration_bounds.json").open("w") as f:
    json.dump(bounds_json, f, indent=2)

print("Generated results/calibration/parameter_bounds_registry.csv")
print("Generated results/calibration/calibration_bounds.json")
print(f"Parameters to calibrate: {sum(1 for r in rows if r[3]=='CALIBRATE')}")
print(f"Parameters to fix/bound: {sum(1 for r in rows if r[3] in ['FIX_SMALL','FIX_LITERATURE','FIX_DANALOU'])}")
print(f"Parameters invalidated: {sum(1 for r in rows if r[3]=='DO_NOT_FIT')}")
