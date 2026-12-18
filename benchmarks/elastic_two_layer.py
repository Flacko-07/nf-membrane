"""benchmarks/elastic_two_layer.py
Elastic-only two-layer confined benchmark with effective-stress (seepage-drag) loading.
SYNTHETIC parameters - not experimental. SI units. Requires: numpy only.

Model: P33(lambda_j) = p_j - p_f  (Terzaghi, alpha=1; total traction -p_f at feed face)
Flow : q = dp / (mu_w * sum(delta_j/k_j)), delta_j = lambda_j * dX_j (current thickness)
Solve: staggered q -> p -> lambda (Newton, analytic tangent) -> k, delta -> q, damped.
Check: each cell against the exact confined solution lambda = (c + sqrt(c^2+4))/2,
       c = sigma'/(mu + lam/2).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from core.hyperelastic import pk1, tangent
from membrane.compaction import porosity, permeability
from membrane.transport import solve_flux, pressure_profile

LAYERS = [  # synthetic, SI
    dict(name="selective", H=2e-7, mu=1e8, lam=5e8, phi0=0.10, k0=1e-18, N=8),
    dict(name="support",   H=1e-4, mu=2e6, lam=1e7, phi0=0.60, k0=5e-16, N=8),
]
MU_W, DP = 8.9e-4, 1.0e6   # Pa.s, Pa (10 bar)

dX   = np.concatenate([np.full(l["N"], l["H"]/l["N"]) for l in LAYERS])
mu_s = np.concatenate([np.full(l["N"], l["mu"])  for l in LAYERS])
la_s = np.concatenate([np.full(l["N"], l["lam"]) for l in LAYERS])
phi0 = np.concatenate([np.full(l["N"], l["phi0"]) for l in LAYERS])
k0   = np.concatenate([np.full(l["N"], l["k0"])  for l in LAYERS])
n = len(dX)

def mech_solve(lam, sig):
    for j in range(n):
        for _ in range(50):
            F = np.diag([1.0, 1.0, lam[j]])
            R = pk1(F, mu_s[j], la_s[j])[2, 2] - sig[j]
            if abs(R) < 1e-12*max(1.0, abs(sig[j])): break
            lam[j] -= R / tangent(F, mu_s[j], la_s[j])[2, 2, 2, 2]
    return lam

def update_geom(lam):
    delta = lam*dX
    phi = np.array([porosity(lam[j], phi0[j]) for j in range(n)])
    k = np.array([permeability(phi[j], phi0[j], k0[j]) for j in range(n)])
    return delta, phi, k

lam = np.ones(n)
delta, phi, k = update_geom(lam)
R0 = float(np.sum(dX/k0)); q0 = DP/(MU_W*R0)
q = q0
for it in range(500):
    p = pressure_profile(DP, MU_W, q, delta, k)
    lam = mech_solve(lam, p - DP)
    delta, phi, k = update_geom(lam)
    q_new = solve_flux(DP, MU_W, delta, k)
    dq = abs(q_new - q)/q_new
    q = q_new if dq < 1e-14 else 0.5*(q + q_new)
    if dq < 1e-14: break

# diagnostics at the converged fixed point (no extra passes)
p = pressure_profile(DP, MU_W, q, delta, k)
force_res = max(abs(pk1(np.diag([1.,1.,lam[j]]), mu_s[j], la_s[j])[2,2] - (p[j]-DP)) for j in range(n))
closure = abs(DP - MU_W*q*float(np.sum(delta/k)))
c = (p - DP)/(mu_s + la_s/2)
lam_exact = (c + np.sqrt(c*c + 4))/2
cell_err = float(np.max(np.abs(lam - lam_exact)))

Lp, Lp0 = q/DP, q0/DP
print(f"staggered iterations: {it+1}, relative flux change: {dq:.2e}")
print(f"force residual max |P33 - sigma'|: {force_res:.3e} Pa")
print(f"transport closure |dp - mu q Rh|: {closure:.3e} Pa")
print(f"Newton vs exact confined solution, max |dlambda|: {cell_err:.3e}")
print(f"sigma' feed-side cell centre:  {p[0]-DP:.6e} Pa")
print(f"sigma' support-side cell centre: {p[-1]-DP:.6e} Pa  (-> -dp at support face)")
for l, sl in zip(LAYERS, (slice(0, LAYERS[0]["N"]), slice(LAYERS[0]["N"], n))):
    h_ratio = float(np.sum(delta[sl])/l["H"])
    print(f"{l['name']:9s}: h/H = {h_ratio:.6f}, phi in [{phi[sl].min():.4f}, {phi[sl].max():.4f}], "
          f"k/k0 in [{(k[sl]/k0[sl]).min():.4f}, {(k[sl]/k0[sl]).max():.4f}]")
print(f"q0 = {q0:.6e} m/s, q = {q:.6e} m/s")
print(f"permeance Lp0 = {Lp0:.6e}, Lp = {Lp:.6e} m/(s.Pa);  Lp/Lp0 = {Lp/Lp0:.6f}")
print(f"Lp0 = {Lp0*1e5/2.7778e-7:.1f} LMH/bar, Lp = {Lp*1e5/2.7778e-7:.1f} LMH/bar")
