"""benchmarks/verify_m9_final.py — AUTHORITATIVE M9 verification (corrected probes).

Single entry point for reviewers. Uses the confirmed live signatures and the
amended dt contract (M9_CONTRACT_AMENDMENTS.md Amendment 1/2).
Read-only. Modifies no source. Exits non-zero if any critical row is not PASS.
Run: python3 benchmarks/verify_m9_final.py
"""
import importlib, json, math, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
OUT = ROOT/"results/audit"; OUT.mkdir(parents=True, exist_ok=True)
CS = 1e-30
R = []
def rec(i, d, s, det=""):
    R.append({"id": i, "check": d, "status": s, "detail": det})
    print(f"  {s:8s} {i:6s} {d}" + (f"  | {det}" if det else ""))

he = importlib.import_module("core.hyperelastic")
ve = importlib.import_module("core.viscoelastic")
vc = importlib.import_module("core.visco_compaction")
MU, LAM = 2e6, 1e7
P = vc.FullParams(mu_eq=MU, lam_eq=LAM, mu_neq=1e6, lam_neq=5e6,
                  eta_D=1e8, H_c=1e6, eta_k=1e9, kmax=0.5)
P_eqonly = vc.FullParams(mu_eq=MU, lam_eq=LAM, mu_neq=0.0, lam_neq=0.0,
                         eta_D=1e8, H_c=1e6, eta_k=1e9, kmax=0.5)
LZ, EV, K = 0.93, 0.04, 0.07
F = np.diag([1.,1.,LZ]); Fv = np.asarray(ve._Fv_of(EV)); s = math.exp(K/3.)

print("="*78); print(" M9 AUTHORITATIVE VERIFICATION"); print("="*78)

print("\n[1] Kinematics")
worst = max(abs(float(np.linalg.det(np.asarray(ve._Fv_of(e))))-1.) for e in (-.5,-.1,0.,.1,.5))
rec("K1","det(F_v)=1 (isochoric)","PASS" if worst<1e-12 else "FAIL",f"max dev {worst:.3e}")
ok = abs(Fv[0,0]-math.exp(-EV/2))<1e-12 and abs(Fv[2,2]-math.exp(EV))<1e-12
rec("K2","F_v anisotropic diag(e^-ev/2,e^-ev/2,e^ev)","PASS" if ok else "FAIL",
    f"lat {Fv[0,0]:.6f} ax {Fv[2,2]:.6f}")

print("\n[2] Energy and stress")
Fbar=s*F; Fe=s*(F@np.linalg.inv(Fv))
psi_ref=he.energy(Fbar,MU,LAM)+he.energy(Fe,P.mu_neq,P.lam_neq)+0.5*P.H_c*K*K
rel=abs(vc.psi_full(F,Fv,K,P)-psi_ref)/max(abs(psi_ref),1e-30)
rec("E1","Psi = Psi0(sF;eq)+Psi0(sF Fv^-1;neq)+H_c k^2/2","PASS" if rel<1e-12 else "FAIL",f"rel {rel:.3e}")
G=np.zeros((3,3))
for i in range(3):
    for j in range(3):
        Fc=F.astype(complex); Fc[i,j]+=1j*CS
        G[i,j]=np.imag(vc.psi_full(Fc,Fv,K,P))/CS
e=np.max(np.abs(vc.pk1_full(F,Fv,K,P)-G))/max(np.max(np.abs(G)),1e-30)
rec("E2","P = s[P_eq + P_neq Fv^-T] = dPsi/dF","PASS" if e<1e-6 else "FAIL",f"rel {e:.3e}")
Peq=he.pk1(Fbar,MU,LAM); Pneq=he.pk1(Fe,P.mu_neq,P.lam_neq)
Pf=vc.pk1_full(F,Fv,K,P)
e33=abs(float(Pf[2,2])-s*(Peq[2,2]+math.exp(-EV)*Pneq[2,2]))
e11=abs(float(Pf[0,0])-s*(Peq[0,0]+math.exp(EV/2)*Pneq[0,0]))
rec("E3","confined P33 axial pull-back e^-ev","PASS" if e33<1e-6 else "FAIL",f"abs {e33:.3e}")
rec("E4","confined P11 lateral pull-back e^{+ev/2}","PASS" if e11<1e-6 else "FAIL",f"abs {e11:.3e}")
Meq,Mneq=[np.asarray(x) for x in vc.mandel_pair(F,Fv,K,P)]
em=max(np.max(np.abs(Meq-Fbar.T@Peq)),np.max(np.abs(Mneq-Fe.T@Pneq)))
rec("E5","M_eq=Fbar^T P_eq ; M_neq=Fe^T P_neq","PASS" if em<1e-6 else "FAIL",f"abs {em:.3e}")
dP=np.imag(vc.psi_full(F,Fv,K+1j*CS,P))/CS
Ak=float(vc.A_kappa(F,Fv,K,P))
e9=abs(Ak+dP)/max(abs(dP),1e-30)
rec("E6","A_kappa = -dPsi/dkappa","PASS" if e9<1e-5 else "FAIL",f"rel {e9:.3e} [complex-step]")

print("\n[3] Maxwell evolution and dissipation")
evd,kd=[float(x) for x in vc.rates(LZ,EV,K,P)]
pred=(Mneq[2,2]-Mneq[0,0])/(3.*P.eta_D)
rec("M1","ev_dot = (M33-M11)/(3 eta_D)","PASS" if abs(evd-pred)<1e-9*max(abs(pred),1e-30) else "FAIL",
    f"got {evd:.6e} pred {pred:.6e}")
Dv=(Mneq[2,2]-Mneq[0,0])*evd; Did=(Mneq[2,2]-Mneq[0,0])**2/(3.*P.eta_D)
rec("M2","D_v = (M33-M11)^2/(3 eta_D) >= 0","PASS" if Dv>=-1e-20 and abs(Dv-Did)<1e-6*max(Did,1e-30) else "FAIL",
    f"{Dv:.6e} = {Did:.6e}")
rec("M3","ev_dot vanishes when mu_neq=0","PASS" if abs(float(vc.rates(LZ,EV,K,P_eqonly)[0]))<1e-20 else "FAIL")
Mh=np.asarray(vc.mandel_pair(Fv,Fv,0.0,P)[1])
dev=Mh-np.trace(Mh)/3.*np.eye(3)
rec("M4","hydrostatic M_neq does not drive flow","PASS" if np.max(np.abs(dev))<1e-6*max(1.,np.max(np.abs(Mh))) else "FAIL",
    f"|dev| {np.max(np.abs(dev)):.3e}")
found=False
for lz in (0.99,0.95,0.90,0.85,0.80):
    Fa=np.diag([1.,1.,lz]); F0=np.asarray(ve._Fv_of(0.0))
    A=float(vc.A_kappa(Fa,F0,0.0,P)); kdot=float(vc.rates(lz,0.0,0.0,P)[1])
    if A>0 and kdot>0:
        D=A*kdot; Did=P.eta_k*kdot**2/(1.-0./P.kmax)
        rec("M5","ACTIVE D_k = eta_k kdot^2/(1-k/kmax) > 0","PASS" if D>0 and abs(D-Did)<1e-6*Did else "FAIL",
            f"lam={lz} D={D:.4e} id={Did:.4e}"); found=True; break
if not found: rec("M5","active-branch dissipation","NOT RUN","no active state found")

print("\n[4] Numerical contract (amended dt semantics)")
try:
    vc.update_stress(-1e6,1.,0.,0.,-1.0,P); rec("N1","rejects dt < 0","FAIL","no exception")
except Exception as ex: rec("N1","rejects dt < 0","PASS",type(ex).__name__)
l0,e0,k0,it0,rn0=vc.update_stress(-1e6,1.,0.02,0.03,0.0,P)
rec("N2","dt=0 = frozen-internal elastic predictor",
    "PASS" if abs(e0-0.02)<1e-12 and abs(k0-0.03)<1e-12 else "FAIL",
    f"ev {e0:.6f} k {k0:.6f} rn {rn0:.2e}")
lam,ev,k=1.,0.,0.; ks=[]; last=None
for Pb in (10,30,50,70,100,150):
    lam,ev,k,it,rn=vc.update_stress(-Pb*1e5,lam,ev,k,10.0,P); ks.append(k); last=(it,rn)
rec("N3","kappa monotone under increasing load",
    "PASS" if all(ks[i]<=ks[i+1]+1e-12 for i in range(len(ks)-1)) else "FAIL",
    "k="+",".join(f"{x:.4f}" for x in ks))
rec("N4","kappa_n <= kappa <= kmax","PASS" if all(-1e-12<=x<=P.kmax+1e-12 for x in ks) else "FAIL",
    f"max {max(ks):.6f} <= {P.kmax}")
rec("N5","returns iters + scaled residual","PASS" if last[1]<1e-6 else "FAIL",f"iters {last[0]} rn {last[1]:.3e}")
l2,e2,k2,_,_=vc.update_stress(0.0,lam,ev,k,10.0,P)
rec("N6","zero-stress freezing","PASS" if k2>=k-1e-12 else "FAIL",f"{k:.6f} -> {k2:.6f}")
def P33_at(l):
    ev_,k_,_,_=vc.update_strain(l,0.0,0.0,1.0,P); return float(vc._state(l,ev_,k_,P)[0])
h=1e-6; fd=(P33_at(0.95+h)-P33_at(0.95-h))/(2*h)
tan=float(vc.strain_tangent(0.95,0.0,0.0,1.0,P))
er=abs(fd-tan)/max(abs(tan),1e-30)
rec("N7","strain_tangent vs independent FD (P33 via _state)","PASS" if er<1e-4 else "FAIL",f"rel {er:.3e}")

print("\n[5] Conjugacy — sigma_pl transfer stop")
pM=-(np.trace(Meq)+np.trace(Mneq))/3.; Papp=abs(float(Pf[2,2]))
rec("C1","p_M != P_applied","PASS" if abs(pM/Papp-1.)>1e-3 else "FAIL",f"ratio {pM/Papp:.6f}")
eps_s=1e-5; Fs=np.diag([1.,1.,1.-eps_s]); F0=np.asarray(ve._Fv_of(0.0))
ms=vc.mandel_pair(Fs,F0,0.0,P_eqonly)
pMs=-(np.trace(np.asarray(ms[0]))+np.trace(np.asarray(ms[1])))/3.
rs=pMs/abs(float(vc.pk1_full(Fs,F0,0.0,P_eqonly)[2,2])); th=(LAM+2*MU/3.)/(LAM+2*MU)
rec("C2","small-strain ratio = (Lam+2mu/3)/(Lam+2mu)","PASS" if abs(rs-th)<1e-4 else "FAIL",
    f"live {rs:.6f} theory {th:.6f}")
lam,ev,k=1.,0.,0.; rats=[]
for Pb in (10,30,50,70,100,110,150):
    lam,ev,k,_,_=vc.update_stress(-Pb*1e5,lam,ev,k,10.0,P)
    Fx=np.diag([1.,1.,lam]); Fvx=np.asarray(ve._Fv_of(ev))
    mx=vc.mandel_pair(Fx,Fvx,k,P)
    pm=-(np.trace(np.asarray(mx[0]))+np.trace(np.asarray(mx[1])))/3.
    rats.append(pm/abs(float(vc.pk1_full(Fx,Fvx,k,P)[2,2])))
rec("C3","p_M/P_app state-dependent on admissible path","PASS" if max(rats)-min(rats)>1e-3 else "FAIL",
    f"{min(rats):.5f}..{max(rats):.5f}")
rec("C4","p_M > 0 throughout compressive path","PASS" if all(r>0 for r in rats) else "FAIL")

print("\n[6] Existing Milestone 3/4 suites")
for t in ("tests/verify_viscoelastic.py","tests/verify_compaction.py"):
    p=ROOT/t
    if not p.is_file(): rec("S."+p.stem,t,"NOT RUN","absent"); continue
    r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
    rec("S."+p.stem,t,"PASS" if r.returncode==0 else "FAIL",f"exit {r.returncode}")

CRIT={"K1","K2","E1","E2","E3","E4","E5","E6","M1","M2","M5","N1","N2","N3","N4","N6","N7","C1","C2","C3"}
np_=sum(1 for x in R if x["status"]=="PASS"); nf=sum(1 for x in R if x["status"]=="FAIL")
nn=sum(1 for x in R if x["status"]=="NOT RUN")
bad=[x["id"] for x in R if x["id"] in CRIT and x["status"]!="PASS"]
print("\n"+"="*78)
print(f" PASS={np_}  FAIL={nf}  NOT RUN={nn}")
print(" critical rows not PASS:", bad or "none")
(OUT/"m9_final_verification.json").write_text(json.dumps(
    {"rows":R,"counts":{"pass":np_,"fail":nf,"not_run":nn},"critical_failures":bad},indent=2))
print(f"Wrote {(OUT/'m9_final_verification.json').relative_to(ROOT)}")
if nf or bad:
    print("\n VERIFICATION FAILED."); sys.exit(1)
print("\n ALL CRITICAL ROWS VERIFIED. Engine unchanged; no source modified.")
