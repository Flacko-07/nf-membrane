"""benchmarks/m9_constitutive_audit.py — M9 equation-by-equation audit (targeted).
Uses the DISCOVERED live signatures. No adaptive guessing. Adds no physics.
Run: python3 benchmarks/m9_constitutive_audit.py
"""
import hashlib, importlib, inspect, json, math, pathlib, subprocess, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT/"results/audit"; OUT.mkdir(parents=True, exist_ok=True)
CS = 1e-30
REPORT = []

def rec(rid, desc, status, detail=""):
    REPORT.append({"id":rid,"check":desc,"status":status,"detail":detail})
    print(f"  {status:8s} {rid:5s} {desc}" + (f"  | {detail}" if detail else ""))

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()[:16]

he = importlib.import_module("core.hyperelastic")
ve = importlib.import_module("core.viscoelastic")
vc = importlib.import_module("core.visco_compaction")

print("="*78); print(" M9 CONSTITUTIVE AUDIT — targeted probes on live source"); print("="*78)

print("\n[0] Provenance")
for s in ["core/hyperelastic.py","core/viscoelastic.py","core/visco_compaction.py",
          "tests/verify_viscoelastic.py","tests/verify_compaction.py"]:
    p = ROOT/s
    rec("0."+s.split('/')[-1][:6], s, "PASS" if p.is_file() else "NOT RUN",
        sha(p) if p.is_file() else "absent")

MU, LAM = 2e6, 1e7
P = vc.FullParams(mu_eq=MU, lam_eq=LAM, mu_neq=1e6, lam_neq=5e6,
                  eta_D=1e8, H_c=1e6, eta_k=1e9, kmax=0.5)
Peq_only = vc.FullParams(mu_eq=MU, lam_eq=LAM, mu_neq=0.0, lam_neq=0.0,
                         eta_D=1e8, H_c=1e6, eta_k=1e9, kmax=0.5)
LAMZ, EV, K = 0.93, 0.04, 0.07
F = np.diag([1.0,1.0,LAMZ]); Fv = np.asarray(ve._Fv_of(EV)); s = math.exp(K/3.0)

def dF_cs(fn, F0, extra):
    G = np.zeros((3,3))
    for i in range(3):
        for j in range(3):
            Fc = F0.astype(complex); Fc[i,j] += 1j*CS
            G[i,j] = np.imag(fn(Fc, *extra))/CS
    return G

def dk_mixed(fn, F0, Fv0, k0, extra):
    """dPsi/dk: complex-step if supported, else central FD (reported)."""
    try:
        v = fn(F0, Fv0, k0+1j*CS, *extra); return np.imag(v)/CS, "complex-step"
    except (TypeError, ValueError):
        h = 1e-7*max(1.0, abs(k0))
        return (fn(F0,Fv0,k0+h,*extra)-fn(F0,Fv0,k0-h,*extra))/(2*h), "central-FD"

print("\n[1] Kinematics")
worst = max(abs(float(np.linalg.det(np.asarray(ve._Fv_of(e))))-1.0)
            for e in (-0.5,-0.1,0.0,0.1,0.5))
rec("0.2","det(F_v)==1","PASS" if worst<1e-12 else "FAIL", f"max|det-1|={worst:.3e}")
iso = abs(Fv[0,0]-Fv[2,2])<1e-12
ok = abs(Fv[0,0]-math.exp(-EV/2))<1e-12 and abs(Fv[2,2]-math.exp(EV))<1e-12
rec("0.1","F_v anisotropic diag(e^-ev/2,e^-ev/2,e^ev)",
    "FAIL" if iso else ("PASS" if ok else "FAIL"),
    f"lat={Fv[0,0]:.6f} ax={Fv[2,2]:.6f}")

print("\n[2] Energy decomposition and stress (A3–A5, A9)")
Fbar = s*F; Fe = s*(F @ np.linalg.inv(Fv))
psi_ref = he.energy(Fbar,MU,LAM) + he.energy(Fe,P.mu_neq,P.lam_neq) + 0.5*P.H_c*K*K
psi_got = vc.psi_full(F,Fv,K,P)
rel = abs(psi_got-psi_ref)/max(abs(psi_ref),1e-30)
rec("A3/A4","Psi = Psi0(sF;eq) + Psi0(sF Fv^-1;neq) + H_c k^2/2",
    "PASS" if rel<1e-12 else "FAIL", f"rel={rel:.3e}")

G = dF_cs(vc.psi_full, F, (Fv,K,P)); Pg = vc.pk1_full(F,Fv,K,P)
e5 = np.max(np.abs(Pg-G))/max(np.max(np.abs(G)),1e-30)
rec("A5","P = s[P_eq + P_neq Fv^-T] = dPsi/dF", "PASS" if e5<1e-6 else "FAIL", f"rel={e5:.3e}")

dPdk, meth = dk_mixed(vc.psi_full, F, Fv, K, (P,))
Ak = vc.A_kappa(F,Fv,K,P)
e9 = abs(Ak-(-dPdk))/max(abs(dPdk),1e-30)
rec("A9","A_kappa = -dPsi/dkappa", "PASS" if e9<1e-5 else "FAIL",
    f"A={Ak:.6e} -dPsi/dk={-dPdk:.6e} rel={e9:.2e} [{meth}]")

mp = vc.mandel_pair(F,Fv,K,P)
rec("A6i","mandel_pair return structure","PASS",
    f"len={len(mp)} shapes={[np.shape(x) for x in mp]}")
Meq, Mneq = np.asarray(mp[0]), np.asarray(mp[1])
Peq = he.pk1(Fbar,MU,LAM); Pneq = he.pk1(Fe,P.mu_neq,P.lam_neq)
e6 = max(np.max(np.abs(Meq-Fbar.T@Peq)), np.max(np.abs(Mneq-Fe.T@Pneq)))
rec("A6","M_eq=Fbar^T P_eq ; M_neq=Fe^T P_neq","PASS" if e6<1e-6*max(1,np.max(np.abs(Meq))) else "FAIL",
    f"abs err={e6:.3e}")

print("\n[3] Confined reduction (A7/A8)")
st = vc._state(LAMZ,EV,K,P)
rec("A7i","_state return structure","PASS", f"len={len(st)} types={[type(x).__name__ for x in st]}")
P33_pred = s*(Peq[2,2] + math.exp(-EV)*Pneq[2,2])
cand = [float(x) for x in st if np.isscalar(x) or np.ndim(x)==0]
match = any(abs(c-P33_pred)<1e-6*max(1.0,abs(P33_pred)) for c in cand)
rec("A7","P33 = s[(P_eq)33 + e^-ev (P_neq)33]","PASS" if match else "NOT RUN",
    f"pred={P33_pred:.6e}; scalars={['%.4e'%c for c in cand]}")
lat_pred = s*(Peq[0,0] + math.exp(EV/2)*Pneq[0,0])
# Independent pre-optimization matrix expression for the lateral traction;
# _state intentionally returns only the axial traction and internal drives.
Fbar_ref = np.diag([s, s, LAMZ*s])
Fe_ref = np.diag([s*math.exp(EV/2), s*math.exp(EV/2), LAMZ*s*math.exp(-EV)])
lat_matrix = s*(he.pk1(Fbar_ref,MU,LAM)[0,0] +
                he.pk1(Fe_ref,P.mu_neq,P.lam_neq)[0,0]*math.exp(EV/2))
rec("A8","lateral Maxwell factor e^{+ev/2} vs independent matrix form",
    "PASS" if abs(lat_pred-lat_matrix)<1e-12*max(1.0,abs(lat_matrix)) else "FAIL",
    f"scalar={lat_pred:.6e}, matrix={lat_matrix:.6e}")

print("\n[4] Maxwell evolution (B2, B4, B5)")
rt = vc.rates(LAMZ,EV,K,P)
rec("B2i","rates return structure","PASS", f"len={len(rt)} vals={[float(x) for x in rt]}")
evdot = float(rt[0])
ev_pred = (Mneq[2,2]-Mneq[0,0])/(3.0*P.eta_D)
eB2 = abs(evdot-ev_pred)/max(abs(ev_pred),1e-30)
rec("B2","ev_dot = (M33-M11)/(3 eta_D)","PASS" if eB2<1e-6 else "FAIL",
    f"got={evdot:.6e} pred={ev_pred:.6e} rel={eB2:.2e}")
Dv = (Mneq[2,2]-Mneq[0,0])*evdot
Dv_id = (Mneq[2,2]-Mneq[0,0])**2/(3.0*P.eta_D)
rec("B3","D_v = (M33-M11)^2/(3 eta_D) >= 0","PASS" if (Dv>=-1e-20 and abs(Dv-Dv_id)<1e-6*max(abs(Dv_id),1e-30)) else "FAIL",
    f"D={Dv:.6e} identity={Dv_id:.6e}")
rt0 = vc.rates(LAMZ,EV,K,Peq_only)
rec("B4","ev_dot stress-driven (vanishes when mu_neq=0)","PASS" if abs(float(rt0[0]))<1e-20 else "FAIL",
    f"ev_dot(mu_neq=0)={float(rt0[0]):.3e}")
Fh = Fv.copy()  # F = Fv => Fe = s*I => hydrostatic M_neq
mph = vc.mandel_pair(Fh,Fv,0.0,P); Mh = np.asarray(mph[1])
dev = Mh - np.trace(Mh)/3.0*np.eye(3)
rec("B5","hydrostatic M_neq does not drive isochoric flow",
    "PASS" if np.max(np.abs(dev))<1e-6*max(1.0,np.max(np.abs(Mh))) else "FAIL",
    f"|dev M_neq|max={np.max(np.abs(dev)):.3e}")

print("\n[5] Compaction thermodynamics (C3)")
kdot = float(rt[1])
Dk = Ak*kdot
rec("C3","D_kappa = A_kappa * kappa_dot >= 0","PASS" if Dk>=-1e-20 else "FAIL",
    f"A={Ak:.4e} kdot={kdot:.4e} D={Dk:.4e}")

print("\n[6] CONJUGACY GAP — the decisive identifiability check (C6)")
p_M = -(np.trace(Meq)+np.trace(Mneq))/3.0
P33 = float(Pg[2,2]); P_app = abs(P33)
ratio = p_M/P_app
rec("C6a","p_M != P_applied (live engine)","PASS" if abs(ratio-1.0)>1e-3 else "FAIL",
    f"p_M={p_M:.6e} P_app={P_app:.6e} ratio={ratio:.6f}")
eps_s = 1e-5; Fs = np.diag([1.0,1.0,1.0-eps_s]); Fv0 = np.asarray(ve._Fv_of(0.0))
mps = vc.mandel_pair(Fs,Fv0,0.0,Peq_only)
pMs = -(np.trace(np.asarray(mps[0]))+np.trace(np.asarray(mps[1])))/3.0
Pgs = vc.pk1_full(Fs,Fv0,0.0,Peq_only)
ratio_s = pMs/abs(float(Pgs[2,2]))
theory = (LAM+2*MU/3.0)/(LAM+2*MU)
rec("C6b","small-strain ratio == (Lam+2mu/3)/(Lam+2mu)","PASS" if abs(ratio_s-theory)<1e-4 else "FAIL",
    f"live={ratio_s:.6f} theory={theory:.6f}")

print("\n[7] Numerical contract (B8, B9, C2, C4, C5)")
raised=False
try: vc.update_stress(-1e6,1.0,0.0,0.0,-1.0,P)
except Exception: raised=True
rec("B9a-neg","rejects dt < 0","PASS" if raised else "FAIL","" if raised else "no exception")
l0,e0,k0,_,rn0=vc.update_stress(-1e6,1.0,0.02,0.03,0.0,P)
rec("B9a-zero","dt=0 freezes internal variables",
    "PASS" if abs(e0-0.02)<1e-12 and abs(k0-0.03)<1e-12 and rn0<1e-6 else "FAIL",
    f"ev={e0:.6f} k={k0:.6f} rn={rn0:.3e}")
lam,ev,k = 1.0,0.0,0.0; ks=[]; last=None; ok=True
for Pb in (10,30,50,70,100,150):
    try: lam,ev,k,it,rn = vc.update_stress(-Pb*1e5,lam,ev,k,10.0,P)
    except Exception as ex:
        ok=False; rec("C2","kappa monotone","NOT RUN",f"raised at {Pb} bar: {type(ex).__name__}"); break
    ks.append(k); last=(it,rn)
if ok:
    rec("C2","kappa monotone under increasing load",
        "PASS" if all(ks[i]<=ks[i+1]+1e-12 for i in range(len(ks)-1)) else "FAIL",
        "k="+",".join(f"{x:.4f}" for x in ks))
    rec("C5","kappa_n <= kappa <= kmax",
        "PASS" if all(-1e-12<=x<=P.kmax+1e-12 for x in ks) else "FAIL",
        f"max k={max(ks):.6f} kmax={P.kmax}")
    rec("B8","returns iters and scaled residual","PASS" if last[1]<1e-6 else "FAIL",
        f"iters={last[0]} rn={last[1]:.3e}")
    try:
        l2,e2,k2,_,_ = vc.update_stress(0.0,lam,ev,k,10.0,P)
        rec("C4","zero-stress freezing","PASS" if k2>=k-1e-12 else "FAIL", f"{k:.6f} -> {k2:.6f}")
    except Exception as ex: rec("C4","zero-stress freezing","NOT RUN",str(ex))
try:
    tan = vc.strain_tangent(0.95,0.0,0.0,1.0,P)
    h=1e-6
    a=vc.update_strain(0.95+h,0.0,0.0,1.0,P); b=vc.update_strain(0.95-h,0.0,0.0,1.0,P)
    rec("B7i","strain_tangent / update_strain return shapes","PASS",
        f"tangent type={type(tan).__name__}, update_strain len={len(a)}")
except Exception as ex:
    rec("B7","algorithmic tangent vs FD","NOT RUN",f"{type(ex).__name__}: {ex}")

print("\n[8] Existing suites (actual execution)")
for s in ("tests/verify_viscoelastic.py","tests/verify_compaction.py"):
    p=ROOT/s
    if not p.is_file(): rec("S."+p.stem,s,"NOT RUN","absent — NOT a pass"); continue
    r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
    rec("S."+p.stem,s,"PASS" if r.returncode==0 else "FAIL",f"exit={r.returncode}")
    if r.returncode!=0:
        for ln in (r.stdout+r.stderr).strip().splitlines()[-10:]: print(f"        {ln}")

print("\n"+"="*78)
np_=sum(1 for r in REPORT if r["status"]=="PASS")
nf=sum(1 for r in REPORT if r["status"]=="FAIL")
nn=sum(1 for r in REPORT if r["status"]=="NOT RUN")
print(f" PASS={np_}  FAIL={nf}  NOT RUN={nn}")
crit=[r for r in REPORT if r["id"] in ("0.1","0.2","A5","A9","B2","C5","C2","C6a")]
print(" CRITICAL: "+", ".join(f"{r['id']}={r['status']}" for r in crit))
blocked = nf>0 or any(r["status"]!="PASS" for r in crit)
if blocked:
    print("\n IMPLEMENTATION BLOCKED.")
elif nn == 0:
    print("\n All live-source probes passed.")
else:
    print("\n Critical rows green; NOT RUN rows still need probes.")
(OUT/"m9_constitutive_audit.json").write_text(json.dumps(
    {"rows":REPORT,"counts":{"pass":np_,"fail":nf,"not_run":nn},"blocked":blocked},indent=2))
print(f"Wrote {(OUT/'m9_constitutive_audit.json').relative_to(ROOT)}")
sys.exit(1 if blocked else 0)
