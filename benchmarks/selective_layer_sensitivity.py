"""benchmarks/selective_layer_sensitivity.py - Open issue O1.
The dense NF selective layer may transport by solution-diffusion (Wijmans & Baker 1995)
rather than Darcy pore flow; the mechanism is debated (Wang et al. 2023 argue pore flow).
The dense-skin mechanical limit is R1 >> R2: the selective layer carries the full TMP
as a boundary traction, so the support sees sigma' ~ -dp nearly uniform. We bracket this
limit by increasing selective hydraulic resistance R1 (lowering k0_sel) and test whether
the history-dependence conclusion survives. SYNTHETIC parameters. SI units. numpy only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"benchmarks"))
import numpy as np
import core.visco_compaction as vc
import membrane.layered as ml
from membrane.compaction import kappa_max
import layered_history as lh

H1, H2, K0_SUP = 2e-7, 1e-4, 5e-16
def make_stack_k0(N, k0_sel):
    s=vc.FullParams(1e8,5e8,5e7,2.5e8,5e9,2e7,1e11,kappa_max(0.10,0.05))
    u=vc.FullParams(2e6,1e7,1e6,5e6,2e8,5e5,2e10,kappa_max(0.60,0.30))
    return ml.Stack([ml.Layer("selective",H1,N,s,0.10,k0_sel), ml.Layer("support",H2,N,u,0.60,K0_SUP)])

def sweep(N=2, dt=40.0, T=3600.0, rest=1800.0, prots=("A","D1"), k0s=(1e-18,1e-19,1e-20)):
    R2=H2/K0_SUP
    print(f"{'k0_sel':>9} {'R1/R2':>7} {'sig_intf/dp':>11} {'H_spread':>9} {'kappa_A':>8} {'kappa_D1':>9} {'Lp_A/Lp0':>9} {'Lp_D1/Lp0':>10}")
    for k0 in k0s:
        stack=make_stack_k0(N,k0); R1=H1/k0; R0=float(np.sum(stack.dX/stack.k0)); Lp0=1/(8.9e-4*R0)
        lps=[]; kaps=[]
        for pn in prots:
            kT,hh,Lp=lh.run_protocol(stack,pn,dt,T,rest); lps.append(Lp/Lp0); kaps.append(kT)
        H=max(lps)-min(lps)
        print(f"{k0:9.1e} {R1/R2:7.1f} {R1/(R1+R2):11.3f} {H:9.5f} {kaps[0]:8.5f} {kaps[1]:9.5f} {lps[0]:9.5f} {lps[1]:10.5f}")

if __name__=="__main__":
    sweep(N=4, dt=10.0, T=7200.0, rest=3600.0, prots=("A","B","C","D1","D2","D3"))
