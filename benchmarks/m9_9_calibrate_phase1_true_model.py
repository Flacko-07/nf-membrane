"""benchmarks/m9_9_calibrate_phase1_true_model.py — M9.9 Phase 1 (CORRECTED).
Equilibrium-branch-only calibration. Fixes: (1) M_conf->(mu,lam) mapping factor,
(2) stiff single-step jump replaced by time-marching to steady state.
Run: python3 benchmarks/m9_9_calibrate_phase1_true_model.py
"""
import csv, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import core.visco_compaction as vc

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "research_data" / "processed" / "davenport_fig1b_thickness_wpd.csv"
OUT = ROOT / "results" / "calibration"; OUT.mkdir(parents=True, exist_ok=True)

def thickness_ratio(P_bar, M_conf, kappa_max, H_c):
    """Equilibrium confined thickness ratio via time-marching to steady state."""
    if M_conf <= 0 or kappa_max <= 0 or H_c <= 0:
        return None
    nu = 0.30
    mu_eq  = M_conf * (1.0 - 2.0*nu) / (1.0 - nu)     # CORRECT mapping
    lam_eq = 2.0 * M_conf * nu / (1.0 - nu)
    # Equilibrium branch only (mu_neq=0); moderate eta_k; small dt.
    p = vc.FullParams(mu_eq=mu_eq, lam_eq=lam_eq, mu_neq=0.0, lam_neq=0.0,
                      eta_D=1.0, H_c=H_c, eta_k=1.0e5, kmax=kappa_max)
    sig = -abs(P_bar) * 1.0e5
    lam, ev, k = 1.0, 0.0, 0.0
    dt = 0.01
    for step in range(4000):
        try:
            lam_new, ev_new, k_new, _, _ = vc.update_stress(sig, lam, ev, k, dt, p)
        except Exception:
            return None
        if step > 30 and abs(lam_new - lam) < 1e-10 and abs(k_new - k) < 1e-11:
            return lam_new if lam_new > 0.05 else None
        lam, ev, k = lam_new, ev_new, k_new
    return lam if lam > 0.05 else None

def cost(params, P_data, L_data, L0):
    M_conf, kappa_max, H_c = params
    sse = 0.0
    for p_bar, l_um in zip(P_data, L_data):
        if p_bar == 0:
            pred = L0
        else:
            r = thickness_ratio(p_bar, M_conf, kappa_max, H_c)
            if r is None:
                return 1e9
            pred = L0 * r
        sse += ((pred - l_um) / L0) ** 2
    return sse

def clamp(x, bounds):
    return [min(max(v, bounds[0][i]), bounds[1][i]) for i, v in enumerate(x)]

def nelder_mead(f, x0, bounds, max_iter=400, tol=1e-10):
    n = len(x0)
    simplex = [list(x0)]
    for i in range(n):
        pt = list(x0); pt[i] += (bounds[1][i]-bounds[0][i])*0.2
        simplex.append(clamp(pt, bounds))
    for _ in range(max_iter):
        fv = [f(p) for p in simplex]
        order = sorted(range(n+1), key=lambda k: fv[k])
        simplex = [simplex[k] for k in order]; fv = [fv[k] for k in order]
        if abs(fv[-1]-fv[0]) < tol: break
        centroid = [sum(p[i] for p in simplex[:-1])/n for i in range(n)]
        p_r = clamp([2*centroid[i]-simplex[-1][i] for i in range(n)], bounds)
        f_r = f(p_r)
        if fv[0] <= f_r < fv[-2]: simplex[-1] = p_r
        elif f_r < fv[0]:
            p_e = clamp([centroid[i]+2*(p_r[i]-centroid[i]) for i in range(n)], bounds)
            simplex[-1] = p_e if f(p_e) < f_r else p_r
        else:
            p_c = clamp([centroid[i]+0.5*(simplex[-1][i]-centroid[i]) for i in range(n)], bounds)
            if f(p_c) < fv[-1]: simplex[-1] = p_c
            else:
                for i in range(1, n+1):
                    simplex[i] = clamp([simplex[0][j]+0.5*(simplex[i][j]-simplex[0][j]) for j in range(n)], bounds)
    return simplex[0], fv[0] if False else f(simplex[0])

# --- Load data ---
P_data, L_data = [], []
with open(DATA) as f:
    for row in csv.DictReader(f):
        try:
            p = float(row['compaction_pressure_bar']); l = float(row['thickness_mean_digitized_um'])
            P_data.append(p); L_data.append(l)
        except (ValueError, KeyError): continue
L0 = L_data[0]
print(f"Loaded {len(P_data)} points. L0 = {L0:.3f} um. Marching each evaluation to steady state...")

x0 = [30e6, 0.60, 20e5]
bounds = ([1e6, 0.10, 1e5], [300e6, 2.0, 5e7])
best, best_cost = nelder_mead(lambda q: cost(q, P_data, L_data, L0), x0, bounds)
M_conf_fit, kappa_max_fit, H_c_fit = best

print("\n" + "="*60)
print(" M9.9 PHASE 1 CALIBRATION (TRUE MODEL, CORRECTED)")
print("="*60)
print(f" Equilibrium Confined Modulus (M_conf) : {M_conf_fit/1e6:.3f} MPa")
print(f" Max Irreversible Compaction (kappa_max): {kappa_max_fit:.4f}")
print(f" Compaction Hardening (H_c)            : {H_c_fit/1e5:.2f} bar ({H_c_fit/1e6:.3f} MPa)")
print(f" Objective cost (SSE normalized)       : {best_cost:.6e}")
print("="*60)
print(f"\n {'P(bar)':<8} {'Digitized':<12} {'Predicted':<12} {'Error(um)':<10}")
print(" " + "-"*46)
for p_bar, l_um in zip(P_data, L_data):
    pred = L0 if p_bar == 0 else L0*thickness_ratio(p_bar, M_conf_fit, kappa_max_fit, H_c_fit)
    print(f" {p_bar:<8.1f} {l_um:<12.3f} {pred:<12.3f} {pred-l_um:+.3f}")

with open(OUT/"phase1_calibration_TRUE_MODEL.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["parameter","value","unit"])
    w.writerow(["M_conf",M_conf_fit,"Pa"]); w.writerow(["kappa_max",kappa_max_fit,"-"])
    w.writerow(["H_c",H_c_fit,"Pa"]); w.writerow(["nu_assumed",0.30,"-"])
print(f"\nSaved to {OUT/'phase1_calibration_TRUE_MODEL.csv'}")
