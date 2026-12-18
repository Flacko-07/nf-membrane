"""benchmarks/m9_audit_final.py — correct B7 probe; path-restricted conjugacy sweep.
Read-only. No source modified.
Run: python3 benchmarks/m9_audit_final.py
"""
import importlib, json, math, pathlib, sys
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
OUT=ROOT/"results/audit"; OUT.mkdir(parents=True,exist_ok=True)
he=importlib.import_module("core.hyperelastic")
ve=importlib.import_module("core.viscoelastic")
vc=importlib.import_module("core.visco_compaction")
R=[]
def rec(i,d,s,det=""):
    R.append({"id":i,"check":d,"status":s,"detail":det})
    print(f"  {s:8s} {i:8s} {d}"+(f"  | {det}" if det else ""))

MU,LAM=2e6,1e7
P=vc.FullParams(mu_eq=MU,lam_eq=LAM,mu_neq=1e6,lam_neq=5e6,
                eta_D=1e8,H_c=1e6,eta_k=1e9,kmax=0.5)
print("="*78); print(" M9 AUDIT FINAL — B7 correction + path-restricted conjugacy"); print("="*78)

print("\n[B7] strain_tangent vs FD of P33 reconstructed via _state")
lam0,ev_n,k_n,dt=0.95,0.0,0.0,1.0
def P33_at(lam):
    ev,k,it,rn = vc.update_strain(lam,ev_n,k_n,dt,P)
    return float(vc._state(lam,ev,k,P)[0]), float(ev), float(k), int(it), float(rn)
h=1e-6
pp,ep,kp,itp,rnp = P33_at(lam0+h)
pm,em,km,itm,rnm = P33_at(lam0-h)
p0,e0,k0,it0,rn0 = P33_at(lam0)
fd=(pp-pm)/(2*h)
tan=float(vc.strain_tangent(lam0,ev_n,k_n,dt,P))
rel=abs(fd-tan)/max(abs(tan),1e-30)
print(f"    P33(lam)   = {p0:.8e} Pa   ev={e0:.6e} k={k0:.6e} iters={it0} rn={rn0:.2e}")
print(f"    P33(lam+h) = {pp:.8e}   P33(lam-h) = {pm:.8e}")
print(f"    FD = {fd:.8e}   strain_tangent = {tan:.8e}   rel = {rel:.3e}")
rec("B7","dP33/dlam: strain_tangent vs independent central FD",
    "PASS" if rel<1e-4 else "FAIL", f"rel={rel:.3e}")
# second-order convergence of the FD itself (confirms no noise floor)
h2=h/2
pp2,_,_,_,_=P33_at(lam0+h2); pm2,_,_,_,_=P33_at(lam0-h2)
fd2=(pp2-pm2)/(2*h2)
rec("B7b","FD step refinement stable","PASS" if abs(fd2-fd)<1e-3*max(abs(fd),1.0) else "FAIL",
    f"FD(h)={fd:.6e} FD(h/2)={fd2:.6e}")

print("\n[C6d] conjugacy ratio along the ADMISSIBLE monotone loading path")
print(f"    {'P(bar)':>7} {'lam_z':>9} {'ev':>10} {'kappa':>9} {'p_M(Pa)':>12} {'P_app(Pa)':>12} {'ratio':>9}")
lam,ev,k=1.0,0.0,0.0
rows=[]; ratios=[]
for Pb in (10,30,50,70,100,110,150):
    lam,ev,k,it,rn = vc.update_stress(-Pb*1e5,lam,ev,k,10.0,P)
    F=np.diag([1.,1.,lam]); Fv=np.asarray(ve._Fv_of(ev))
    Meq,Mneq=[np.asarray(x) for x in vc.mandel_pair(F,Fv,k,P)]
    pM=-(np.trace(Meq)+np.trace(Mneq))/3.
    Papp=abs(float(vc.pk1_full(F,Fv,k,P)[2,2]))
    r=pM/Papp if Papp>1e-12 else float('nan')
    ratios.append(r); rows.append([Pb,lam,ev,k,pM,Papp,r])
    print(f"    {Pb:7.0f} {lam:9.6f} {ev:10.3e} {k:9.6f} {pM:12.4e} {Papp:12.4e} {r:9.5f}")
rec("C6d","p_M/P_app varies along admissible path (no single conversion)",
    "PASS" if (max(ratios)-min(ratios))>1e-3 else "FAIL",
    f"range {min(ratios):.5f} .. {max(ratios):.5f}")
rec("C6e","p_M > 0 throughout compressive loading path",
    "PASS" if all(r>0 for r in ratios) else "FAIL",
    "all positive" if all(r>0 for r in ratios) else "sign change on path")
(OUT/"m9_conjugacy_admissible_path.csv").write_text(
    "P_bar,lam_z,ev,kappa,p_M_Pa,P_app_Pa,ratio\n"+
    "\n".join(",".join(f"{v:.10g}" for v in r) for r in rows)+"\n")
print(f"    wrote {(OUT/'m9_conjugacy_admissible_path.csv').relative_to(ROOT)}")

print("\n"+"="*78)
np_=sum(1 for r in R if r["status"]=="PASS"); nf=sum(1 for r in R if r["status"]=="FAIL")
print(f" PASS={np_} FAIL={nf}")
(OUT/"m9_audit_final.json").write_text(json.dumps({"rows":R},indent=2))
print(f"Wrote {(OUT/'m9_audit_final.json').relative_to(ROOT)}")
