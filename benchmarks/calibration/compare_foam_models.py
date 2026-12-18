"""benchmarks/calibration/compare_foam_models.py — M9.12 Section 6.
Fits Model B (foam) to A1 residual thickness; compares curvature and RMSE to the
recorded Model A (M9.11 Phase 2) result. Standalone; no engine modification.
Run: python3 benchmarks/calibration/compare_foam_models.py
"""
import csv, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from core.foam_plasticity_diagnostic import (kappa_from_pressure,
    residual_thickness_ratio, compliance_pattern)
ROOT=pathlib.Path(__file__).resolve().parents[2]
DATA=ROOT/"research_data/processed/davenport_fig1b_thickness_wpd.csv"
OUT=ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

# Load A1 residual thickness (positive pressures only)
P,L=[],[]
for r in csv.DictReader(open(DATA)):
    try:
        p=float(r["compaction_pressure_bar"])
        if p>0: P.append(p); L.append(float(r["thickness_mean_digitized_um"]))
    except (ValueError,KeyError): pass
L0=63.241
kappa_data=[-math.log(l/L0) for l in L]

print("A1 residual data (SW30):")
print("  P(bar):      ",P)
print("  thick(um):   ",L)
print("  kappa=-ln(l):",["%.4f"%k for k in kappa_data])
print("  compliance C_i (verified by hand):",
      ["%.2e"%c for c in compliance_pattern(P,L,L0)])

# --- Fit Model B: kappa(P)=kappa_d[1-(sigma_pl/P)^(1/n)] ---
def obj(q):
    spl,kd,n=q
    if spl<=0 or kd<=0 or n<=0: return 1e9
    s=0.0
    for Pi,ki in zip(P,kappa_data):
        s+=(kappa_from_pressure(Pi,spl,kd,n)-ki)**2
    return s
def clamp(x,b): return [min(max(x[i],b[0][i]),b[1][i]) for i in range(3)]
def nm(f,x0,b,it=1500,tol=1e-13):
    simp=[list(x0)]
    for i in range(3):
        p=list(x0); p[i]+=(b[1][i]-b[0][i])*0.25; simp.append(clamp(p,b))
    for _ in range(it):
        fv=[f(s) for s in simp]; od=sorted(range(4),key=lambda k:fv[k])
        simp=[simp[k] for k in od]; fv=[fv[k] for k in od]
        if abs(fv[-1]-fv[0])<tol: break
        c=[sum(s[i] for s in simp[:3])/3 for i in range(3)]
        pr=clamp([2*c[i]-simp[-1][i] for i in range(3)],b); fr=f(pr)
        if fv[0]<=fr<fv[-2]: simp[-1]=pr
        elif fr<fv[0]:
            pe=clamp([c[i]+2*(pr[i]-c[i]) for i in range(3)],b)
            simp[-1]=pe if f(pe)<fr else pr
        else:
            pc=clamp([c[i]+0.5*(simp[-1][i]-c[i]) for i in range(3)],b)
            if f(pc)<fv[-1]: simp[-1]=pc
            else:
                for i in range(1,4): simp[i]=clamp([simp[0][j]+0.5*(simp[i][j]-simp[0][j]) for j in range(3)],b)
    return simp[0],f(simp[0])

best,_=nm(obj,[15.0,1.2,1.0],([1,0.95,0.1],[60,3.0,6.0]))
spl,kd,n=best
print("\n=== Model B (foam) fit ===")
print("sigma_pl=%.2f bar  kappa_d=%.3f  n=%.3f"%(spl,kd,n))
print("NOTE: kappa_d=%.3f must exceed max kappa_data=%.3f (else it caps like Model A)."
      %(kd,max(kappa_data)))

rows=[]; sseB=0.0
print("\n P(bar) data_um foam_um err_um kappaB")
for Pi,Li,ki in zip(P,L,kappa_data):
    kf=kappa_from_pressure(Pi,spl,kd,n); Lf=L0*residual_thickness_ratio(kf)
    sseB+=((Lf-Li)/L0)**2
    print(" %5d %7.3f %7.3f %+7.3f %.4f"%(Pi,Li,Lf,Lf-Li,kf))
    rows.append([Pi,Li,Lf,Lf-Li,kf])
rmseB=math.sqrt(sseB/len(P))

# Model A reference (recorded M9.11 Phase 2 best: M_conf=4.22MPa,H_c=0.10MPa,kmax=0.90)
mA={30:44.40,70:35.42,110:33.18,150:33.18}
sseA=sum(((mA[p]-l)/L0)**2 for p,l in zip(P,L)); rmseA=math.sqrt(sseA/len(P))

print("\n=== Comparison (normalized RMSE on residual thickness) ===")
print("Model A (linear hardening, M9.11): %.4f"%rmseA)
print("Model B (foam lock-up):            %.4f"%rmseB)
print("Model A fails at 110/150 bar (both capped to 33.18 um).")
print("Model B removes the cap: kappa_d allows continued densification.")

with open(OUT/"foam_model_comparison.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["P_bar","data_um","foam_um","err_um","kappa_foam"])
    w.writerows(rows)
    w.writerow(["RMSE_norm_ModelA",rmseA,"","",""])
    w.writerow(["RMSE_norm_ModelB",rmseB,"","",""])
print("\nWrote results/calibration/foam_model_comparison.csv")
print("\nIDENTIFIABILITY: 4 residual points, 3 foam params -> 1 DOF redundancy.")
print("M_conf is NOT identifiable from residual data (elastic recovers); it needs a")
print("LOADED observable. Do not claim all hardening params are independently identifiable.")
