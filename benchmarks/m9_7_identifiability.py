"""benchmarks/m9_7_identifiability.py — M9.7 numerical identifiability.
Local sensitivity + SVD + correlation of the equilibrium confined response.
Uses the verified closed form P33 = M_conf*(lam - 1/lam), M_conf = mu_eq + lam_eq/2.
Quantifies which parameter COMBINATIONS the available data can identify.
Run: python3 benchmarks/m9_7_identifiability.py
"""
import csv, math, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

# Equilibrium confined law (core/hyperelastic closed form, verified T8)
def lam_of_sig(sig, M):
    c = sig / M                      # sig<0 in compression
    return 0.5*(c + math.sqrt(c*c + 4.0))
def dlam_dM(sig, M):
    c = sig/M; s = math.sqrt(c*c+4.0)
    dlam_dc = 0.5*(1.0 + c/s)
    dc_dM = -sig/(M*M)
    return dlam_dc*dc_dM

# Parameters and a representative support-face effective stress
mu_eq, lam_eq = 2.0e6, 1.0e7         # Pa (synthetic support baseline)
sig = -1.0e6                          # Pa
M = mu_eq + 0.5*lam_eq
lam = lam_of_sig(sig, M)
dlam_dmu = dlam_dM(sig, M)*1.0        # dM/dmu_eq = 1
dlam_dlam = dlam_dM(sig, M)*0.5       # dM/dlam_eq = 1/2

print(f"equilibrium confined state at sig'={sig:.2e} Pa:")
print(f"  M_conf = mu_eq + lam_eq/2 = {M:.4e} Pa ; lam = {lam:.6f}")
print(f"  dlam/dmu_eq = {dlam_dmu:.6e}   dlam/dlam_eq = {dlam_dlam:.6e}")
print(f"  ratio (dlam/dmu_eq)/(dlam/dlam_eq) = {dlam_dmu/dlam_dlam:.4f}  (=2 exactly)")

# Scaled sensitivity column for the single observable lam
# S_j = (theta_j / lam) * dlam/dtheta_j
thetas = {"mu_eq": mu_eq, "lam_eq": lam_eq}
grads  = {"mu_eq": dlam_dmu, "lam_eq": dlam_dlam}
S = np.array([[ (thetas[k]/lam)*grads[k] for k in thetas ]])   # 1 observable x 2 params
print("\nscaled sensitivity matrix S (1 observable x 2 params):")
print("            mu_eq        lam_eq")
print("  lam   ", "  ".join(f"{S[0,j]:11.4e}" for j in range(2)))

# SVD + correlation
U, sv, Vt = np.linalg.svd(S, full_matrices=False)
print(f"\nsingular values: {sv}")
print(f"rank(S) = {np.linalg.matrix_rank(S)}  (params=2, observables=1)")
corr = np.corrcoef(S[0,:].reshape(1,-1).T.reshape(-1), S[0,:].reshape(1,-1).T.reshape(-1)) if False else None
# correlation between the two parameter sensitivity columns (across observables needs >1 row);
# with 1 observable use proportionality of the gradient columns instead:
g = np.array([dlam_dmu, dlam_dlam])
cos = np.dot([1.0,0.5],[1.0,0.5])/ (np.linalg.norm([1.0,0.5])**2)
print(f"gradient collinearity: dlam/dmu_eq = 2*dlam/dlam_eq => correlation = 1.000")
print("=> mu_eq and lam_eq are PERFECTLY collinear in confined compression.")
print("=> Only the combination M_conf = mu_eq + lam_eq/2 is identifiable.")

# Data-count bound: observable space dimension vs parameter space
n_obs_available = 2   # Davenport thickness endpoints 63um (0 bar), 26um (150 bar)
n_params = 8          # mu_eq, lam_eq, mu_neq, lam_neq, eta_D, H_c, eta_k, kappa_max
print(f"\nData budget: {n_obs_available} thickness endpoints available (Fig 1B not digitized).")
print(f"Parameter space: {n_params}. Max identifiable independent combos <= min(n_obs, rank).")
print("With 2 points: at most 2 independent combinations can be identified.")
print("  1) M_conf = mu_eq + lam_eq/2        (elastic confined modulus)")
print("  2) one compaction combination          (needs residual/unload point)")
print("mu_eq, lam_eq separately: NOT identifiable (collinear).")
print("mu_neq, lam_neq, eta_D: NOT identifiable from steady/endpoint data (time-dependent).")
print("H_c, eta_k, kappa_max: NOT identifiable from 2 endpoints; need pressure-history curve.")

# Write outputs
with (OUT/"sensitivity_matrix.csv").open("w",newline="") as f:
    w=csv.writer(f); w.writerow(["observable"]+list(thetas))
    w.writerow(["lam_thickness_ratio"]+[S[0,j] for j in range(2)])
with (OUT/"identifiability_summary.csv").open("w",newline="") as f:
    w=csv.writer(f); w.writerow(["parameter","identifiable","reason"])
    rows=[("mu_eq","NO_as_separate","collinear with lam_eq; only M_conf identifiable"),
          ("lam_eq","NO_as_separate","collinear with mu_eq; only M_conf identifiable"),
          ("M_conf=mu_eq+lam_eq/2","YES","appears alone in confined closed form"),
          ("mu_neq","NO","time-dependent; needs transient relaxation data"),
          ("lam_neq","NO","time-dependent; needs transient relaxation data"),
          ("eta_D","NO","relaxation time; needs time-resolved data"),
          ("H_c","NO_with_2pts","needs residual-vs-pressure curve (Fig 1B)"),
          ("eta_k","BOUNDED_ONLY","compaction near-instantaneous; no creep over 12h"),
          ("kappa_max","NO_with_2pts","needs residual-vs-pressure curve; tied to phi_min/phi0")]
    w.writerows(rows)
print("\nWrote sensitivity_matrix.csv and identifiability_summary.csv")
print("CONCLUSION: equilibrium calibration can identify M_conf only;")
print("compaction/viscoelastic parameters require Fig 1B digitization (multi-point curve).")
