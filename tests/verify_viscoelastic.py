"""tests/verify_viscoelastic.py - Milestone 3 verification sprint (9 tests).
Run: python3 tests/verify_viscoelastic.py   (numpy only; exit 1 on failure)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import core.hyperelastic as he
import core.viscoelastic as ve

P = ve.Params(2e6, 1e7, 1e6, 5e6, 2e8)      # SYNTHETIC; tau_D = eta_D/mu_neq = 200 s
TAU = P.eta_D/P.mu_neq
RNG = np.random.default_rng(7)

def rand_F():
    while True:
        F = np.eye(3) + 0.2*RNG.normal(size=(3,3))
        if np.linalg.det(F) > 0.05: return F

def rand_Q():
    Q, R = np.linalg.qr(RNG.normal(size=(3,3)))
    Q = Q*np.sign(np.diag(R))
    if np.linalg.det(Q) < 0: Q[:, 0] *= -1
    return Q

def rand_Fv():
    a, b = np.exp(0.2*RNG.normal(size=2))
    return rand_Q() @ np.diag([a, b, 1.0/(a*b)]) @ rand_Q()   # det = 1

def relerr(a, b):
    return float(np.max(np.abs(a-b))/max(1.0, np.max(np.abs(b))))

RESULTS = []
def record(name, ok, detail):
    RESULTS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name:46s} {detail}")

# V1 elastic limits
p_el = ve.Params(2e6, 1e7, 0.0, 0.0, 2e8)
p_fr = ve.Params(2e6, 1e7, 1e6, 5e6, 1e30)
e = r = d = rf = 0.0
for _ in range(30):
    lam = RNG.uniform(0.8, 1.2); ev = RNG.uniform(-0.1, 0.1)
    F = np.diag([1.0, 1.0, lam])
    e = max(e, abs(ve.confined_pk1(lam, ev, p_el) - he.pk1(F, 2e6, 1e7)[2,2]))
    r = max(r, abs(ve.confined_rate(lam, ev, p_el)))
    d = max(d, abs(ve.dissipation(F, ve._Fv_of(ev), p_el)))
    rf = max(rf, abs(ve.confined_rate(lam, ev, p_fr)))
record("V1 elastic limits (mu_n=0; eta->inf)", max(e,r,d) == 0.0 and rf < 1e-18,
       f"|dP|={e:.1e}, rate0={r:.1e}, D0={d:.1e}, rate_frozen={rf:.1e}")

# V2 reference state
P33, M33, M11 = ve._confined(1.0, 0.0, P)
record("V2 reference (P33=M=rate=D=0)",
       P33 == 0.0 and M33 == 0.0 and M11 == 0.0 and ve.confined_rate(1.0, 0.0, P) == 0.0
       and ve.dissipation(np.eye(3), np.eye(3), P) == 0.0, "all exactly 0")

# V3 objectivity + Mandel invariance/symmetry + D invariance (3D)
e = s = m = d = sym = 0.0
for _ in range(30):
    F, Fv, Q = rand_F(), rand_Fv(), rand_Q()
    e = max(e, abs(ve.psi_total(Q@F, Fv, P)-ve.psi_total(F, Fv, P))/max(1, abs(ve.psi_total(F, Fv, P))))
    s = max(s, relerr(ve.pk1_total(Q@F, Fv, P), Q@ve.pk1_total(F, Fv, P)))
    M = ve.mandel_neq(F, Fv, P)
    m = max(m, relerr(ve.mandel_neq(Q@F, Fv, P), M))
    sym = max(sym, relerr(M, M.T))
    d = max(d, abs(ve.dissipation(Q@F, Fv, P)-ve.dissipation(F, Fv, P))/max(1, ve.dissipation(F, Fv, P)))
record("V3 objectivity, M invariance+symmetry, D inv", max(e,s,m,d,sym) < 1e-11,
       f"max rel: psi={e:.1e}, P={s:.1e}, M={m:.1e}, D={d:.1e}, sym={sym:.1e}")

# V4 stress-energy consistency at frozen F_v (complex-step, 3D)
e = 0.0
for _ in range(30):
    F, Fv = rand_F(), rand_Fv()
    e = max(e, relerr(ve.pk1_total(F, Fv, P), he.cs_grad(lambda G: ve.psi_total(G, Fv, P), F)))
record("V4 P = dPsi/dF at frozen F_v (cs)", e < 1e-10, f"max rel err={e:.2e}")

# V5 discrete dissipation: positivity + exact identity along load/unload history
def lam_hist(t):
    return float(np.interp(t, [0, 100, 400, 500, 900], [1.0, 0.9, 0.9, 1.0, 1.0]))
ev = 0.0; dt = 2.0; Dmin = np.inf; ident = 0.0; Dtot = 0.0
for step in range(450):
    t1 = (step+1)*dt
    lam = lam_hist(t1)
    ev_new, _, _ = ve.confined_update(lam, ev, dt, P)
    _, M33, M11 = ve._confined(lam, ev_new, P)
    dM = M33 - M11
    Dnum = dM*(ev_new - ev)/dt
    Dmin = min(Dmin, Dnum)
    ident = max(ident, abs(Dnum - dM*dM/(3*P.eta_D))/max(1.0, Dnum))
    Dtot += Dnum*dt
    ev = ev_new
record("V5 discrete D>=0 + exact identity", Dmin >= -1e-12 and ident < 1e-7 and Dtot > 0,
       f"min D={Dmin:.3e} W/m^3, identity rel={ident:.1e}, total={Dtot:.3e} J/m^3")

# V6 small-strain analytic relaxation: dt refinement + strain limit
M_inf = P.lam_eq + 2*P.mu_eq + P.lam_neq + 2*P.mu_neq/3
def relax_err(eps0, dt, t_end=1000.0):
    lam = 1.0 + eps0; ev = 0.0; err = 0.0; t = 0.0
    while t < t_end - 1e-12:
        ev, _, _ = ve.confined_update(lam, ev, dt, P); t += dt
        exact = M_inf*eps0 + (4*P.mu_neq/3)*eps0*np.exp(-t/TAU)
        err = max(err, abs(ve.confined_pk1(lam, ev, P) - exact)/abs(exact))
    return err
e2, e1, e05 = (relax_err(-1e-5, d) for d in (2.0, 1.0, 0.5))
e_strain = relax_err(-1e-5, 0.1)
ok = e2/e1 > 1.7 and e1/e05 > 1.7 and e05 < 1e-3 and e_strain < 5e-4
record("V6 analytic relaxation (tau=eta/mu_n)", ok,
       f"err dt=2/1/0.5: {e2:.2e}/{e1:.2e}/{e05:.2e}; dt=0.1: {e_strain:.2e}")

# V7 full recovery: unload + rest -> no permanent set (reversible)
ev = 0.0; dt = 2.0; ev_max = 0.0
for step in range(1750):
    t1 = (step+1)*dt
    lam = float(np.interp(t1, [0, 100, 400, 500, 3500], [1.0, 0.9, 0.9, 1.0, 1.0]))
    ev, _, _ = ve.confined_update(lam, ev, dt, P)
    ev_max = max(ev_max, abs(ev))
P33_res = ve.confined_pk1(1.0, ev, P)
record("V7 full recovery after rest (15 tau)",
       abs(ev) < 1e-6 and abs(P33_res) < 1.0 and ev_max > 0.01,
       f"ev_res={ev:.2e}, P33_res={P33_res:.3e} Pa, max|ev|={ev_max:.4f}")

# V8 consistent algorithmic tangent vs central FD of the full update
e = 0.0
for lam, ev_n, dt in ((0.92, -0.02, 5.0), (1.02, 0.01, 10.0), (0.97, 0.0, 2.0)):
    A = ve.confined_tangent(lam, ev_n, dt, P)
    h = 1e-6
    ep, _, _ = ve.confined_update(lam+h, ev_n, dt, P)
    em, _, _ = ve.confined_update(lam-h, ev_n, dt, P)
    FD = (ve.confined_pk1(lam+h, ep, P) - ve.confined_pk1(lam-h, em, P))/(2*h)
    e = max(e, abs(A-FD)/max(1.0, abs(FD)))
record("V8 algorithmic tangent vs FD (check only)", e < 1e-6, f"max rel err={e:.2e}")

# V9 time-step refinement order (ramp to lam=0.92 over 200 s)
def ramp_end(dt):
    ev = 0.0; t = 0.0
    while t < 200.0 - 1e-12:
        t += dt; lam = 1.0 - 0.08*min(t/200.0, 1.0)
        ev, _, _ = ve.confined_update(lam, ev, dt, P)
    return ev
ref = ramp_end(0.0625)
errs = [abs(ramp_end(d) - ref) for d in (4.0, 2.0, 1.0, 0.5)]
orders = [np.log2(errs[i]/errs[i+1]) for i in range(3)]
record("V9 implicit-Euler order ~1", min(orders) > 0.8,
       "observed orders: " + ", ".join(f"{o:.2f}" for o in orders))

n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
print(f"\n{len(RESULTS)-n_fail}/{len(RESULTS)} tests passed")
sys.exit(1 if n_fail else 0)
