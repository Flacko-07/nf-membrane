"""benchmarks/calibration/foam_kappa_d_profile.py — M9.12 follow-up.
kappa_d hit its upper bound (3.0) in the free fit => NOT identifiable from 0-150 bar.
Physically kappa_d = -ln(1-phi0) (full densification under confinement), and the
150-bar point requires phi0 >= 0.610. This script fixes kappa_d at physically-plausible
values, refits (sigma_pl, n) at each, and reports the profile + a 2-param SVD.
Run: python3 benchmarks/calibration/foam_kappa_d_profile.py
"""
import csv, math, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from core.foam_plasticity_diagnostic import kappa_from_pressure

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT/"research_data/processed/davenport_fig1b_thickness_wpd.csv"
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

P,L=[],[]
for r in csv.DictReader(open(DATA)):
    try:
        p=float(r["compaction_pressure_bar"])
        if p>0: P.append(p); L.append(float(r["thickness_mean_digitized_um"]))
    except (ValueError,KeyError): pass
L0=63.241
kdata=np.array([-math.log(l/L0) for l in L]); P=np.array(P)
kd_min=float(kdata.max())
print("max kappa_data = %.4f  -> physical kappa_d must exceed this (phi0 >= %.3f)"
      %(kd_min, 1-math.exp(-kd_min)))

def fit_sn(kd):
    best,bp=1e9,None
    for spl in np.linspace(5,45,41):
        for n in np.linspace(0.3,8.0,39):
            s=sum((kappa_from_pressure(p,spl,kd,n)-k)**2 for p,k in zip(P,kdata))
            if s<best: best=s; bp=(spl,n)
    return bp,math.sqrt(best/len(P))

print("\n kappa_d  phi0_implied  sigma_pl(bar)     n     RMSE_norm")
rows=[]
for kd in [0.95,1.00,1.05,1.10,1.20,1.40]:
    (spl,n),rmse=fit_sn(kd)
    phi0=1-math.exp(-kd)
    print(" %6.2f    %8.3f     %8.2f   %6.2f   %8.4f"%(kd,phi0,spl,n,rmse))
    rows.append([kd,phi0,spl,n,rmse])

# 2-param SVD at a literature-anchored kappa_d (Xu SW-30 phi_t=0.64 -> kd~1.02)
kd_ch=1.02
(spl0,n0),_=fit_sn(kd_ch)
def kmod2(th): return np.array([kappa_from_pressure(p,th[0],kd_ch,th[1]) for p in P])
def jac2(th,eps=1e-5):
    J=np.zeros((len(P),2))
    for j in range(2):
        d=np.zeros(2); d[j]=eps*max(abs(th[j]),1e-6)
        J[:,j]=(kmod2(th+d)-kmod2(th-d))/(2*d[j])
    return J
J=jac2([spl0,n0]); Jw=J*np.array([spl0,n0])
U,s,Vt=np.linalg.svd(Jw,full_matrices=False)
cov=np.linalg.inv(Jw.T@Jw); Dv=np.sqrt(np.diag(cov)); corr=cov/np.outer(Dv,Dv)
print("\nSVD for (sigma_pl, n) at fixed kappa_d=%.2f (phi0=%.3f):"%(kd_ch,1-math.exp(-kd_ch)))
print("  sigma_pl=%.2f bar, n=%.2f"%(spl0,n0))
print("  singular values:",np.array2string(s,precision=4))
print("  condition number: %.3g"%(s[0]/s[-1]))
print("  correlation(sigma_pl,n) = %+.3f"%corr[0,1])

with open(OUT/"foam_kappa_d_profile.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["kappa_d","phi0_implied","sigma_pl_bar","n","rmse_norm"])
    w.writerows(rows)
print("\nWrote results/calibration/foam_kappa_d_profile.csv")
print("INTERPRET: if RMSE is near-flat across kappa_d, it is only BOUNDED BELOW (~%.2f);"%kd_min)
print("report sigma_pl and n conditional on an assumed phi0, with phi0 as the stated prior.")
