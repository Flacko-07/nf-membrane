"""benchmarks/visco_relaxation.py
Step-strain relaxation + full recovery, reversible viscoelastic model (Milestone 3).
SYNTHETIC parameters - not experimental. SI units. numpy only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import core.viscoelastic as ve

P = ve.Params(2e6, 1e7, 1e6, 5e6, 2e8)   # SYNTHETIC; tau_D = 200 s
TAU = P.eta_D/P.mu_neq
DT = 1.0
M_inf = P.lam_eq + 2*P.mu_eq + P.lam_neq + 2*P.mu_neq/3
print(f"tau_D = {TAU:.1f} s, dt = {DT} s, M_inf = {M_inf:.4e} Pa")

for lam0 in (0.9999, 0.99, 0.95):
    ev = 0.0; t = 0.0; E_diss = 0.0; ev_max = 0.0
    P_inst = ve.confined_pk1(lam0, 0.0, P)
    snaps = {}
    while t < 1000.0 - 1e-12:                      # hold 5 tau
        ev_new, _, _ = ve.confined_update(lam0, ev, DT, P)
        _, M33, M11 = ve._confined(lam0, ev_new, P)
        E_diss += (M33 - M11)*(ev_new - ev)        # D*dt, J/m^3
        ev = ev_new; t += DT
        ev_max = max(ev_max, abs(ev))
        if any(abs(t - s) < 1e-9 for s in (200.0, 400.0, 1000.0)):
            snaps[t] = ve.confined_pk1(lam0, ev, P)
    while t < 4000.0 - 1e-12:                      # unload to lam=1, rest 15 tau
        ev_new, _, _ = ve.confined_update(1.0, ev, DT, P)
        _, M33, M11 = ve._confined(1.0, ev_new, P)
        E_diss += (M33 - M11)*(ev_new - ev)
        ev = ev_new; t += DT
    P_res = ve.confined_pk1(1.0, ev, P)
    print(f"lam0={lam0}: P33(0+)={P_inst:.4e}, P33(tau)={snaps[200.0]:.4e}, "
          f"P33(2tau)={snaps[400.0]:.4e}, P33(5tau)={snaps[1000.0]:.4e} Pa")
    print(f"   max|ev|={ev_max:.4e}, ev_res={ev:.2e}, P33_res={P_res:.3e} Pa, "
          f"E_diss={E_diss:.4e} J/m^3")
    if lam0 == 0.9999:
        eps0 = lam0 - 1.0
        errs = []
        for s in (200.0, 400.0, 1000.0):
            exact = M_inf*eps0 + (4*P.mu_neq/3)*eps0*np.exp(-s/TAU)
            errs.append(abs(snaps[s]-exact)/abs(exact))
        print("   small-strain analytic rel err at tau/2tau/5tau: "
              + ", ".join(f"{x:.2e}" for x in errs))
