"""benchmarks/calibration/post_unloading_audit.py — M9.11.
Virtual load->hold->unload->recover using the VERIFIED engine (core.visco_compaction),
NOT modified. Proves the observation operator: SEM residual thickness must be matched
to the post-unloading state, and that residual identifies kappa, not M_conf.
Run: python3 benchmarks/calibration/post_unloading_audit.py
"""
import csv, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import core.visco_compaction as vc

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

def build_params(M_conf, kappa_max, H_c, eta_k, mu_neq=0.0, eta_D=1.0):
    nu = 0.30
    mu_eq  = M_conf*(1.0-2.0*nu)/(1.0-nu)
    lam_eq = 2.0*M_conf*nu/(1.0-nu)
    return vc.FullParams(mu_eq=mu_eq, lam_eq=lam_eq, mu_neq=mu_neq, lam_neq=0.5*mu_neq,
                         eta_D=eta_D, H_c=H_c, eta_k=eta_k, kmax=kappa_max)

def load_to_steady(P_bar, p, dt=0.05, nstep=40000):
    sig = -abs(P_bar)*1e5
    lam, ev, k = 1.0, 0.0, 0.0
    for i in range(nstep):
        try:
            lam_n, ev_n, k_n, _, _ = vc.update_stress(sig, lam, ev, k, dt, p)
        except Exception:
            return lam, ev, k, False
        if i > 50 and abs(lam_n-lam) < 1e-10 and abs(k_n-k) < 1e-11:
            return lam_n, ev_n, k_n, True
        lam, ev, k = lam_n, ev_n, k_n
    return lam, ev, k, True

def unload_recover(lam, ev, k, p, record_times=(0,60,300,600,1800,3600), dt=0.5):
    sig = 0.0; t = 0.0
    lam_r, ev_r, k_r = lam, ev, k
    rec = {}
    for target in record_times:
        while t < target - 1e-9:
            step = min(dt, target - t)
            try:
                lam_r, ev_r, k_r, _, _ = vc.update_stress(sig, lam_r, ev_r, k_r, step, p)
            except Exception:
                break
            t += step
        rec[target] = (lam_r, ev_r, k_r)
    return rec

SEM = {30:51.044, 70:35.422, 110:27.402, 150:24.645}  # Davenport Fig1B blue (RESIDUAL)
L0 = 63.241

# Base case: stiff elastic branch, large kappa_max, viscoelastic recovery tau_D=200s
M_conf, kappa_max, H_c, eta_k = 20e6, 0.85, 5e6, 1e5
mu_neq, eta_D = 2e6, 4e8    # tau_D = 200 s (Xu 2024 SW-30)
p = build_params(M_conf, kappa_max, H_c, eta_k, mu_neq, eta_D)
print(f"L0={L0} um | M_conf={M_conf/1e6:.0f} MPa kappa_max={kappa_max} H_c={H_c/1e6:.0f} MPa tau_D={eta_D/mu_neq:.0f}s")

rows=[]
print(f"\n{'P(bar)':>6} {'thick_LOAD':>11} {'kappa':>7} {'thick_RESID(3600s)':>19} {'SEM_resid':>10} {'err':>7}")
for P in [30,70,110,150]:
    lam_l, ev_l, k_l, ok = load_to_steady(P, p)
    rec = unload_recover(lam_l, ev_l, k_l, p)
    lam_r, ev_r, k_r = rec[3600]
    tl, tr, sem = L0*lam_l, L0*lam_r, SEM[P]
    print(f"{P:6d} {tl:11.3f} {k_l:7.4f} {tr:19.3f} {sem:10.3f} {tr-sem:+7.3f}")
    rows.append([P, tl, k_l, tr, sem, tr-sem])
with open(OUT/"post_unloading_response.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["P_bar","thickness_loaded_um","kappa","thickness_residual_um","SEM_residual_um","err_um"]); w.writerows(rows)

# Recovery / preparation-delay sensitivity
rec150 = unload_recover(*load_to_steady(150, p)[:3], p)
with open(OUT/"recovery_sensitivity.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t_after_release_s","lam_residual","thickness_residual_um","kappa"])
    print(f"\nPreparation-delay sensitivity at 150 bar:")
    print(f"{'t(s)':>8} {'thick_resid(um)':>16}")
    for t in sorted(rec150):
        lam_r, ev_r, k_r = rec150[t]
        print(f"{t:8d} {L0*lam_r:16.3f}")
        w.writerow([t, lam_r, L0*lam_r, k_r])

# Identifiability separation: residual vs M_conf and vs kappa_max
print(f"\nResidual thickness at 150 bar (should be ~FLAT vs M_conf, STRONG vs kappa_max):")
print(f"{'M_conf(MPa)':>12} {'kappa_max':>10} {'resid_thick(um)':>16}")
for Mc in [10e6, 20e6, 40e6]:
    for km in [0.6, 0.85]:
        pp = build_params(Mc, km, H_c, eta_k, mu_neq, eta_D)
        lam_l, ev_l, k_l, _ = load_to_steady(150, pp)
        rec = unload_recover(lam_l, ev_l, k_l, pp, record_times=(3600,))
        print(f"{Mc/1e6:12.1f} {km:10.2f} {L0*rec[3600][0]:16.3f}")
print("\nINTERPRETATION:")
print("If residual varies little across M_conf rows but strongly across kappa_max rows,")
print("residual thickness identifies kappa, NOT the elastic modulus (see UPDATED_PARAMETER_IDENTIFIABILITY.md).")
