"""benchmarks/convergence_study.py - Milestone 8 numerical verification.
Time-step + cell refinement (material point and membrane BVP), observed orders.
SYNTHETIC parameters - not experimental. SI units. numpy only.
Run: python3 benchmarks/convergence_study.py   (full config; several minutes)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"benchmarks"))
import numpy as np
import core.visco_compaction as vc
from membrane.compaction import kappa_max
from membrane.protocols import protocol
import layered_history as lh

def mp_kappa_T(dt, eta_k=2e10):
    P=vc.FullParams(2e6,1e7,1e6,5e6,2e8,5e5,eta_k,kappa_max(0.6,0.3))
    pf=protocol("A",T=7200.0,dp_max=1e6); lam,ev,k=1.0,0.0,0.0; t=0.0
    while t<7200-1e-9:
        t+=dt; lam,ev,k,_,_=vc.update_stress(-float(pf(t)),lam,ev,k,dt,P)
    return k

def material_point_refinement():
    print("== Material-point time refinement (protocol A, kappa_T, eta_k=2e10) ==")
    dts=[40,20,10,5,2.5,1.25]; ks=[mp_kappa_T(d) for d in dts]; ref=ks[-1]
    print(f"{'dt':>6} {'kappa_T':>12} {'|err vs finest|':>16} {'order':>7}")
    for i,(d,k) in enumerate(zip(dts,ks)):
        err=abs(k-ref)
        order=np.log2(abs(ks[i-1]-ref)/err) if i>0 and err>1e-15 else float('nan')
        print(f"{d:6.2f} {k:12.6f} {err:16.3e} {order:7.2f}")

def membrane_time_refinement(N=4,T=7200.0,rest=3600.0,dts=(40,20,10,5)):
    print(f"== Membrane time refinement (full, N={N}/layer, T={T}, protocol A) ==")
    stack=lh.make_stack(N,"full"); R0=float(np.sum(stack.dX/stack.k0)); Lp0=1/(8.9e-4*R0)
    res=[]
    for d in dts:
        kT,hh,Lp=lh.run_protocol(stack,"A",d,T,rest); res.append((d,kT,Lp/Lp0))
    ref=res[-1][2]
    print(f"{'dt':>6} {'kappa_sup':>10} {'Lp/Lp0':>10} {'|dLp| finest':>14} {'order':>7}")
    for i,(d,kT,lp) in enumerate(res):
        err=abs(lp-ref); order=np.log2(abs(res[i-1][2]-ref)/err) if i>0 and err>1e-9 else float('nan')
        print(f"{d:6.1f} {kT:10.5f} {lp:10.6f} {err:14.3e} {order:7.2f}")

def membrane_cell_refinement(dt=10.0,T=7200.0,rest=3600.0,Ns=(2,4,8,16)):
    print(f"== Membrane cell refinement (full, dt={dt}, T={T}, protocol A) ==")
    for N in Ns:
        stack=lh.make_stack(N,"full"); R0=float(np.sum(stack.dX/stack.k0)); Lp0=1/(8.9e-4*R0)
        kT,hh,Lp=lh.run_protocol(stack,"A",dt,T,rest)
        print(f"N={N:2d}/layer: kappa_sup={kT:.5f}, Lp/Lp0={Lp/Lp0:.6f}, h2/H2={hh[1]:.5f}")

if __name__=="__main__":
    material_point_refinement()
    membrane_time_refinement()
    membrane_cell_refinement()
