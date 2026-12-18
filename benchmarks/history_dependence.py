"""benchmarks/history_dependence.py
THE research hypothesis at material-point level: identical maximum pressure,
different pressure histories -> different residual compaction and permeability.
Support-face material point: sigma'(t) = -p(t) (Terzaghi, alpha=1).
SYNTHETIC parameters - not experimental. SI units. numpy only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import core.visco_compaction as vc
from membrane.compaction import kappa_max, porosity, permeability
from membrane.protocols import protocol

PHI0, K0 = 0.60, 5e-16
KMAX = kappa_max(PHI0, 0.30)
DT = 5.0
T, REST, PROBE, DP = 7200.0, 3600.0, 60.0, 1.0e6
BASE = {
    "elastic":    vc.FullParams(2e6, 1e7, 0.0, 0.0, 2e8, 5e5, 1e30, KMAX),
    "reversible": vc.FullParams(2e6, 1e7, 1e6, 5e6, 2e8, 5e5, 1e30, KMAX),
    "full":       vc.FullParams(2e6, 1e7, 1e6, 5e6, 2e8, 5e5, 2e10, KMAX),
}
PROTOCOLS = ["A", "B", "C", "D1", "D2", "D3"]

def run(p, pname):
    pf = protocol(pname, T=T, dp_max=DP)
    lam, ev, k = 1.0, 0.0, 0.0
    t = 0.0
    while t < T - 1e-9:                      # loading protocol
        t += DT
        lam, ev, k, _, _ = vc.update_stress(-float(pf(t)), lam, ev, k, DT, p)
    k_T = k
    while t < T + REST - 1e-9:               # common terminal rest, sigma'=0
        t += DT
        lam, ev, k, _, _ = vc.update_stress(0.0, lam, ev, k, DT, p)
    lam_res = lam
    phi_res = porosity(lam_res, PHI0)
    kres = permeability(phi_res, PHI0, K0)/K0
    while t < T + REST + PROBE - 1e-9:       # common probe at -1e5 Pa
        t += DT
        lam, ev, k, _, _ = vc.update_stress(-1e5, lam, ev, k, DT, p)
    phi_pr = porosity(lam, PHI0)
    kpr = permeability(phi_pr, PHI0, K0)/K0
    return k_T, lam_res, phi_res, kres, kpr

print(f"dt={DT}s, dp_max={DP:.0e} Pa, T={T:.0f}s, common rest={REST:.0f}s, probe=1e5 Pa/{PROBE:.0f}s")
print(f"{'baseline':11s} {'proto':5s} {'kappa_T':>9s} {'lam_res':>9s} {'phi_res':>8s} {'k_res/k0':>9s} {'k_probe/k0':>10s}")
spread = {}
for bname, p in BASE.items():
    kprs = []
    for pn in PROTOCOLS:
        k_T, lam_res, phi_res, kres, kpr = run(p, pn)
        kprs.append(kpr)
        print(f"{bname:11s} {pn:5s} {k_T:9.5f} {lam_res:9.5f} {phi_res:8.4f} {kres:9.4f} {kpr:10.4f}")
    spread[bname] = (max(kprs)-min(kprs))
print("\nHistory-dependence spread H = (max k_probe - min k_probe)/k0 across protocols:")
for bname, H in spread.items():
    print(f"  {bname:11s}: H = {H:.6f}")
