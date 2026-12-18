"""tests/verify_layered.py - Milestone 5 solver verification (7 tests). numpy only."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import core.visco_compaction as vc
import membrane.layered as ml
from membrane.compaction import kappa_max
from membrane.transport import solve_flux

def sel(N, elastic=False):
    pr = vc.FullParams(1e8,5e8,0.0 if elastic else 5e7,0.0 if elastic else 2.5e8,
                       2e8,5e5,1e30 if elastic else 1e11,kappa_max(0.10,0.05))
    return ml.Layer("selective",2e-7,N,pr,0.10,1e-18)
def sup(N, elastic=False):
    pr = vc.FullParams(2e6,1e7,0.0 if elastic else 1e6,0.0 if elastic else 5e6,
                       2e8,5e5,1e30 if elastic else 2e10,kappa_max(0.60,0.30))
    return ml.Layer("support",1e-4,N,pr,0.60,5e-16)
RES=[]
def record(n,ok,d): RES.append((n,ok,d)); print(f"{'PASS' if ok else 'FAIL'}  {n:42s} {d}")

# L1 elastic steady reproduces the verified elastic_two_layer benchmark
se = ml.Stack([sel(8,True), sup(8,True)]); st,_ = se.step(1e6, 1e6, se.initial())
R0 = float(np.sum(se.dX/se.k0)); Lp0 = 1/(8.9e-4*R0); Lp = st["q"]/1e6
hh = se.layer_thickness_ratio(st)
record("L1 elastic reproduction Lp/Lp0=0.915797", abs(Lp/Lp0-0.915797)<1e-5 and abs(hh[1]-0.949568)<1e-5,
       f"Lp/Lp0={Lp/Lp0:.6f}, h/H={[round(x,6) for x in hh]}")

# L2 effective stress profile: 0 at feed -> -dp at support, monotone
_,dg = se.step(1e6, 1e6, se.initial()); sig = dg["sig"]
mono = np.all(np.diff(sig) <= 1e-6)
record("L2 effective-stress profile", mono and sig[0]>-5e5 and sig[-1]<-5e5 and np.max(np.abs(sig))<=1e6+1,
       f"sig[0]={sig[0]:.3e}, sig[-1]={sig[-1]:.3e} Pa, monotone={mono}")

# L3 closure + force residual
record("L3 closure & force residual", dg["closure"]<1e-6 and dg["force_res"]<1e-2,
       f"closure={dg['closure']:.2e}, force_res={dg['force_res']:.2e} Pa")

# L4 history consistency: committed state == single implicit solve at converged target
sf = ml.Stack([sel(2), sup(2)]); s0 = sf.initial()
s1, dg1 = sf.step(1e6, 20.0, s0)
emax = kmax_err = 0.0
for j in range(sf.n):
    _, ev_r, k_r, _, _ = vc.update_stress(dg1["sig"][j], s0["lam"][j], s0["ev"][j], s0["kap"][j], 20.0, sf.prm[j])
    emax = max(emax, abs(ev_r - s1["ev"][j])); kmax_err = max(kmax_err, abs(k_r - s1["kap"][j]))
record("L4 history-consistency (no over-integration)", emax<1e-9 and kmax_err<1e-9,
       f"max|dev diff|={emax:.2e}, |dk diff|={kmax_err:.2e}")

# L5 kappa monotone + bounded + positivity over a short full protocol
sf = ml.Stack([sel(2), sup(2)]); st = sf.initial(); dkmin=1e9; kmax_seen=0.0; kmin=1e9; phok=True
for i in range(80):
    t=(i+1)*20.0; dp=1e6*min(t/300,1) if t<1000 else (1e6*max(0,1-(t-1000)/300) if t<1300 else 0.0)
    kp=st["kap"].copy(); st,dg=sf.step(dp,20.0,st)
    dkmin=min(dkmin,float(np.min(st["kap"]-kp))); kmax_seen=max(kmax_seen,float(np.max(st["kap"])))
    kmin=min(kmin,float(np.min(dg["k"]))); phok &= bool(np.all((dg["phi"]>0)&(dg["phi"]<1)))
record("L5 kappa monotone+bounded, k>0, phi in (0,1)", dkmin>=-1e-14 and kmax_seen<=kappa_max(0.6,0.3)+1e-10 and kmin>0 and phok,
       f"min dk={dkmin:.2e}, max k={kmax_seen:.4f}, min k={kmin:.2e}")

# L6 cell refinement (elastic steady)
l8=[]
for N in (8,16):
    s=ml.Stack([sel(N,True),sup(N,True)]); stt,_=s.step(1e6,1e6,s.initial())
    R0=float(np.sum(s.dX/s.k0)); l8.append((stt["q"]/1e6)/(1/(8.9e-4*R0)))
record("L6 cell refinement N=8 vs 16", abs(l8[0]-l8[1])<1e-3, f"Lp/Lp0: N8={l8[0]:.6f}, N16={l8[1]:.6f}")

# L7 failed flux iteration raises and does not mutate the caller's accepted state.
st0 = sf.initial(); snap = {k: v.copy() if isinstance(v, np.ndarray) else v for k, v in st0.items()}
failed = False
try:
    sf.step(1e6, 20.0, st0, tol=1e-30, max_inner=1)
except RuntimeError:
    failed = True
unchanged = all(np.array_equal(st0[k], snap[k]) if isinstance(snap[k], np.ndarray) else st0[k] == snap[k]
                for k in snap)
record("L7 failed iteration raises; accepted state is unchanged", failed and unchanged,
       f"raised={failed}, state_unchanged={unchanged}")

nf=sum(1 for _,ok,_ in RES if not ok); print(f"\n{len(RES)-nf}/{len(RES)} tests passed"); sys.exit(1 if nf else 0)
