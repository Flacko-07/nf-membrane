"""tests/verify_compaction.py - Milestone 4 verification sprint (11 tests).
Run: python3 tests/verify_compaction.py   (numpy only; exit 1 on failure)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import core.hyperelastic as he
import core.viscoelastic as ve
import core.visco_compaction as vc
from membrane.compaction import kappa_max, porosity, permeability

KMAX = kappa_max(0.6, 0.3)
P = vc.FullParams(2e6, 1e7, 1e6, 5e6, 2e8, 5e5, 2e10, KMAX)   # SYNTHETIC
RNG = np.random.default_rng(11)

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
    return rand_Q() @ np.diag([a, b, 1.0/(a*b)]) @ rand_Q()
def relerr(a, b):
    return float(np.max(np.abs(a-b))/max(1.0, np.max(np.abs(b))))

RESULTS = []
def record(name, ok, detail):
    RESULTS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name:48s} {detail}")

# C1 limits: eta_k->inf reproduces the verified reversible model exactly
p_ve = ve.Params(2e6, 1e7, 1e6, 5e6, 2e8)
P_fr = vc.FullParams(2e6, 1e7, 1e6, 5e6, 2e8, 5e5, 1e30, KMAX)
ev_a = ev_b = k = 0.0; e = 0.0
for lam in (0.95, 0.92, 0.90, 0.93, 1.0, 1.0):
    ev_a, _, _ = ve.confined_update(lam, ev_a, 7.0, p_ve)
    ev_b, k, _, _ = vc.update_strain(lam, ev_b, k, 7.0, P_fr)
    e = max(e, abs(ev_a - ev_b))
record("C1 eta_k->inf == reversible model", e < 1e-10 and k < 1e-15,
       f"max|dev diff|={e:.2e}, kappa={k:.2e}")

# C2 reference
P33, M33, M11, A = vc._state(1.0, 0.0, 0.0, P)
fv, fk = vc.rates(1.0, 0.0, 0.0, P)
record("C2 reference state", P33 == 0 and M33 == 0 and M11 == 0 and fv == 0 and fk == 0,
       f"P33={P33:.1e}, rates=({fv:.1e},{fk:.1e})")

# C3 objectivity with kappa (3D)
e = s = m = a = d = 0.0
for _ in range(30):
    F, Fv, Q = rand_F(), rand_Fv(), rand_Q()
    k = RNG.uniform(0.0, 0.3)
    e = max(e, abs(vc.psi_full(Q@F, Fv, k, P)-vc.psi_full(F, Fv, k, P))/max(1, abs(vc.psi_full(F, Fv, k, P))))
    s = max(s, relerr(vc.pk1_full(Q@F, Fv, k, P), Q@vc.pk1_full(F, Fv, k, P)))
    Meq, Mneq = vc.mandel_pair(F, Fv, k, P)
    MeqQ, MneqQ = vc.mandel_pair(Q@F, Fv, k, P)
    m = max(m, relerr(MeqQ, Meq), relerr(MneqQ, Mneq))
    a = max(a, abs(vc.A_kappa(Q@F, Fv, k, P)-vc.A_kappa(F, Fv, k, P))/max(1, abs(vc.A_kappa(F, Fv, k, P))))
    Dv, Dk = vc.dissipation_3d(F, Fv, k, P); DvQ, DkQ = vc.dissipation_3d(Q@F, Fv, k, P)
    d = max(d, abs(DvQ-Dv)/max(1, Dv), abs(DkQ-Dk)/max(1, Dk))
record("C3 objectivity (psi,P,M,A,D) with kappa", max(e,s,m,a,d) < 1e-11,
       f"max rel: psi={e:.1e}, P={s:.1e}, M={m:.1e}, A={a:.1e}, D={d:.1e}")

# C4 stress-energy cs + thermodynamic force A = -dPsi/dk
e = ea = 0.0
for _ in range(30):
    F, Fv = rand_F(), rand_Fv(); k = RNG.uniform(0.0, 0.3)
    e = max(e, relerr(vc.pk1_full(F, Fv, k, P), he.cs_grad(lambda G: vc.psi_full(G, Fv, k, P), F)))
    cs_k = np.imag(vc.psi_full(F, Fv, k + 1j*1e-20, P))/1e-20
    ea = max(ea, abs(vc.A_kappa(F, Fv, k, P) + cs_k)/max(1, abs(cs_k)))
record("C4 P=dPsi/dF and A=-dPsi/dk (cs)", e < 1e-10 and ea < 1e-10,
       f"stress rel={e:.2e}, force rel={ea:.2e}")

# C5 kappa monotone + bounded over random stress history
lam, ev, k = 1.0, 0.0, 0.0; dkmin = 1e9; kmax_seen = 0.0
for _ in range(3000):
    sig = RNG.uniform(-2e6, 3e5); dt = RNG.uniform(0.5, 50.0)
    kp = k
    lam, ev, k, _, _ = vc.update_stress(sig, lam, ev, k, dt, P)
    dkmin = min(dkmin, k - kp); kmax_seen = max(kmax_seen, k)
record("C5 kappa monotone+bounded (3000 steps)", dkmin >= -1e-14 and kmax_seen <= KMAX + 1e-10 and lam > 0.05,
       f"min dk={dkmin:.2e}, max k={kmax_seen:.5f} <= {KMAX:.5f}")

# C6 kappa frozen during zero-stress rest
lam, ev, k = 1.0, 0.0, 0.0
for i in range(100): lam, ev, k, _, _ = vc.update_stress(-1e6, lam, ev, k, 10.0, P)
k_rest0 = k; dk_rest = 0.0
for i in range(200):
    kp = k; lam, ev, k, _, _ = vc.update_stress(0.0, lam, ev, k, 10.0, P)
    dk_rest = max(dk_rest, abs(k - kp))
record("C6 kappa frozen at zero stress", dk_rest == 0.0 and k > 0.01,
       f"k={k:.5f}, max|dk| during rest={dk_rest:.2e}")

# C7 dissipation during cycling: Dv,Dk >= 0 + Dv identity
lam, ev, k = 1.0, 0.0, 0.0; dt = 5.0
Dvmin = Dkmin = np.inf; ident = 0.0; Ev = Ek = 0.0
for cyc in range(4):
    for i in range(240):
        t = i*dt
        sig = -1e6*(min(t/100, 1) if t < 400 else max(0, 1-(t-400)/100)) if t < 500 else 0.0
        evp, kp = ev, k
        lam, ev, k, _, _ = vc.update_stress(sig, lam, ev, k, dt, P)
        Dv, Dk = vc.dissipation_step(lam, evp, kp, ev, k, dt, P)
        _, M33, M11, _ = vc._state(lam, ev, k, P)
        ident = max(ident, abs(Dv - (M33-M11)**2/(3*P.eta_D))/max(1, Dv))
        Dvmin = min(Dvmin, Dv); Dkmin = min(Dkmin, Dk); Ev += Dv*dt; Ek += Dk*dt
record("C7 Dv,Dk>=0 cycling + identity", Dvmin >= -1e-12 and Dkmin >= -1e-12 and ident < 1e-7 and Ek > 0,
       f"min Dv={Dvmin:.2e}, min Dk={Dkmin:.2e}, ident={ident:.1e}, Ek={Ek:.3e} J/m^3")

# C8 stress-free compacted state (unconstrained): F = e^{-k/3} I, Fv = I
k0 = 0.2; F = np.exp(-k0/3)*np.eye(3); Fv = np.eye(3)
Pn = np.max(np.abs(vc.pk1_full(F, Fv, k0, P)))
Ares = vc.A_kappa(F, Fv, k0, P) + P.H_c*k0
record("C8 stress-free compacted state P=0", Pn < 1e-8 and abs(Ares) < 1e-8,
       f"|P|={Pn:.2e}, A+H_c*k={Ares:.2e}")

# C9 time-step refinement order (stress ramp+hold)
def kappa_end(dt):
    lam, ev, k = 1.0, 0.0, 0.0; t = 0.0
    while t < 1500 - 1e-9:
        t += dt; sig = -1e6*min(t/300, 1)
        lam, ev, k, _, _ = vc.update_stress(sig, lam, ev, k, dt, P)
    return k, lam
ref = kappa_end(0.625)
errs = [abs(kappa_end(d)[0]-ref[0]) for d in (10.0, 5.0, 2.5)]
orders = [np.log2(errs[i]/errs[i+1]) for i in range(2)]
record("C9 implicit-Euler order ~1 (kappa)", min(orders) > 0.8,
       f"orders: {orders[0]:.2f}, {orders[1]:.2f}")

# C10 strain-controlled algorithmic tangent vs FD
e = 0.0
for lam, ev_n, k_n, dt in ((0.93, -0.02, 0.1, 5.0), (1.0, 0.0, 0.05, 10.0)):
    A = vc.strain_tangent(lam, ev_n, k_n, dt, P)
    h = 1e-6
    ep, kp, _, _ = vc.update_strain(lam+h, ev_n, k_n, dt, P)
    em, km, _, _ = vc.update_strain(lam-h, ev_n, k_n, dt, P)
    FD = (vc.pk1_33(lam+h, ep, kp, P) - vc.pk1_33(lam-h, em, km, P))/(2*h)
    e = max(e, abs(A-FD)/max(1, abs(FD)))
record("C10 algorithmic tangent vs FD (check)", e < 1e-6, f"max rel err={e:.2e}")

# C11 confined relaxed target: ev = (2/3) ln lam, P33 = 0
lam, ev, k = 1.0, 0.0, 0.0
for i in range(100): lam, ev, k, _, _ = vc.update_stress(-1e6, lam, ev, k, 10.0, P)
for i in range(400): lam, ev, k, _, _ = vc.update_stress(0.0, lam, ev, k, 10.0, P)
e_ev = abs(ev - (2/3)*np.log(lam)); P33 = abs(vc.pk1_33(lam, ev, k, P))
record("C11 confined relaxed target", e_ev < 1e-4 and P33 < 1.0,
       f"|ev-(2/3)ln lam|={e_ev:.2e}, |P33|={P33:.2e} Pa")

n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
print(f"\n{len(RESULTS)-n_fail}/{len(RESULTS)} tests passed")
sys.exit(1 if n_fail else 0)
