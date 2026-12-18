"""tests/verify_core.py - Nine-test verification sprint for the foundation engine.
Independent derivatives via complex-step (machine precision; all ops analytic).
Run: python tests/verify_core.py   (numpy only; exit code 1 on any failure)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from core.hyperelastic import energy, pk1, pk2, kirchhoff, cauchy, tangent, cs_grad, cs_jac

MU, LAM = 2.0e6, 1.0e7          # Pa (synthetic support-like parameters)
RNG = np.random.default_rng(42)
N = 40

def rand_F():
    while True:
        F = np.eye(3) + 0.25*RNG.normal(size=(3,3))
        if np.linalg.det(F) > 0.05:
            return F

def rand_Q():
    Q, R = np.linalg.qr(RNG.normal(size=(3,3)))
    Q = Q*np.sign(np.diag(R))
    if np.linalg.det(Q) < 0: Q[:, 0] *= -1
    return Q

def relerr(a, b):
    return np.max(np.abs(a-b))/max(1.0, np.max(np.abs(b)))

RESULTS = []
def record(name, ok, detail):
    RESULTS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name:42s} {detail}")

Fs = [rand_F() for _ in range(N)]

# T1 reference state
e0 = abs(energy(np.eye(3), MU, LAM)); p0 = np.max(np.abs(pk1(np.eye(3), MU, LAM)))
record("T1 reference state (Psi=0, P=0)", e0 < 1e-8 and p0 < 1e-8,
       f"|Psi(I)|={e0:.2e}, ||P(I)||={p0:.2e}")

# T2 objectivity (superposed rigid rotation)
e = p = s = 0.0
for F in Fs:
    Q = rand_Q()
    e = max(e, abs(energy(Q@F, MU, LAM)-energy(F, MU, LAM))/max(1, abs(energy(F, MU, LAM))))
    p = max(p, relerr(pk1(Q@F, MU, LAM), Q@pk1(F, MU, LAM)))
    s = max(s, relerr(cauchy(Q@F, MU, LAM), Q@cauchy(F, MU, LAM)@Q.T))
record("T2 objectivity (energy, P, sigma)", max(e,p,s) < 1e-12,
       f"max rel: energy={e:.2e}, P={p:.2e}, sigma={s:.2e}")

# T3 isotropy (material symmetry, right rotation)
e = s = 0.0
for F in Fs:
    Q = rand_Q()
    e = max(e, abs(energy(F@Q, MU, LAM)-energy(F, MU, LAM))/max(1, abs(energy(F, MU, LAM))))
    s = max(s, relerr(pk2(F@Q, MU, LAM), Q.T@pk2(F, MU, LAM)@Q))
record("T3 isotropy (Psi(FQ)=Psi(F), S transform)", max(e,s) < 1e-12,
       f"max rel: energy={e:.2e}, S={s:.2e}")

# T4 stress-energy consistency (complex-step gradient of Psi)
e = 0.0
for F in Fs:
    e = max(e, relerr(pk1(F, MU, LAM), cs_grad(lambda G: energy(G, MU, LAM), F)))
record("T4 P = dPsi/dF (complex-step)", e < 1e-10, f"max rel err={e:.2e}")

# T5 tangent consistency (complex-step Jacobian of P)
e = 0.0
for F in Fs:
    e = max(e, relerr(tangent(F, MU, LAM), cs_jac(lambda G: pk1(G, MU, LAM), F)))
record("T5 A = dP/dF (complex-step)", e < 1e-10, f"max rel err={e:.2e}")

# T6 symmetry: S, tau symmetric; A major-symmetric
s = t = a = 0.0
for F in Fs:
    S = pk2(F, MU, LAM); T = kirchhoff(F, MU, LAM); A = tangent(F, MU, LAM)
    s = max(s, relerr(S, S.T)); t = max(t, relerr(T, T.T))
    a = max(a, relerr(A, A.transpose(2,3,0,1)))
record("T6 symmetries (S, tau, A major)", max(s,t,a) < 1e-12,
       f"max rel: S={s:.2e}, tau={t:.2e}, A={a:.2e}")

# T7 small-strain limit: exact Lame identification + first-order convergence
E = RNG.normal(size=(3,3)); E = 0.5*(E+E.T); E /= np.linalg.norm(E)
errs = []
for eps in (1e-2, 1e-3, 1e-4, 1e-5):
    sig = cauchy(np.eye(3)+eps*E, MU, LAM)
    lin = LAM*np.trace(eps*E)*np.eye(3) + 2*MU*eps*E
    errs.append(np.linalg.norm(sig-lin)/np.linalg.norm(lin))
ratios = [errs[i]/errs[i+1] for i in range(3)]
record("T7 small-strain Lame limit (O(eps) rel)", min(ratios) > 5 and errs[-1] < 1e-4,
       "rel err @1e-2..1e-5: " + ", ".join(f"{x:.2e}" for x in errs))

# T8 confined compression: closed form + sigma33=P33 identity + complex-step
e = c = g = 0.0
for lam_ in (0.7, 0.85, 0.95, 1.0, 1.05, 1.2):
    F = np.diag([1.0, 1.0, lam_])
    exact = (MU + LAM/2)*(lam_ - 1.0/lam_)
    P33 = pk1(F, MU, LAM)[2,2]
    e = max(e, abs(P33-exact)/max(1, abs(exact)))
    c = max(c, abs(cauchy(F, MU, LAM)[2,2]-P33)/max(1, abs(P33)))
    g = max(g, abs(P33-cs_grad(lambda G: energy(G, MU, LAM), F)[2,2])/max(1, abs(exact)))
record("T8 confined closed form + sigma33=P33", max(e,c,g) < 1e-10,
       f"max rel: closed-form={e:.2e}, identity={c:.2e}, cs={g:.2e}")

# T9 volumetric limits: Psi>=0, growth, hydrostatic stress, pressure sign
Js = (1e-3, 1e-2, 0.1, 0.5, 1.0, 2.0, 10.0)
ps = [energy(J**(1/3)*np.eye(3), MU, LAM) for J in Js]
e = 0.0; signs_ok = True
for J in Js:
    F = J**(1/3)*np.eye(3)
    sig = cauchy(F, MU, LAM)
    exact = (MU*(J**(2/3)-1) + LAM/2*(J*J-1))/J
    e = max(e, relerr(sig, exact*np.eye(3)))
    p_hydro = -np.trace(sig)/3
    if J < 1: signs_ok &= p_hydro > 0
    if J > 1: signs_ok &= p_hydro < 0
pos = all(x >= 0 for x in ps)
growth = ps[0] > ps[1] > ps[2] > ps[3] and ps[-1] > ps[-2] > ps[4]
rand_pos = all(energy(F, MU, LAM) >= 0 for F in Fs)
record("T9 volumetric limits & positivity", e < 1e-12 and signs_ok and pos and growth and rand_pos,
       f"hydrostatic rel err={e:.2e}; Psi(0.001)={ps[0]:.3e}, Psi(10)={ps[-1]:.3e} Pa")

n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
print(f"\n{len(RESULTS)-n_fail}/{len(RESULTS)} tests passed")
sys.exit(1 if n_fail else 0)
