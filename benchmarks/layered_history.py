"""benchmarks/layered_history.py - Milestone 5 membrane-level history dependence.
Two-layer stack, full model vs baselines, identical max pressure + duration,
common rest + probe. Reports residual permeance spread across protocols.
SYNTHETIC parameters - not experimental. SI units. numpy only.
Run: python3 benchmarks/layered_history.py   (full config; a few minutes)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import core.visco_compaction as vc
import membrane.layered as ml
from membrane.compaction import kappa_max
from membrane.protocols import protocol

def make_stack(N, baseline):
    if baseline == "elastic":
        s = vc.FullParams(1e8,5e8,0.0,0.0,2e8,5e5,1e30,kappa_max(0.10,0.05))
        u = vc.FullParams(2e6,1e7,0.0,0.0,2e8,5e5,1e30,kappa_max(0.60,0.30))
    elif baseline == "reversible":
        s = vc.FullParams(1e8,5e8,5e7,2.5e8,5e9,2e7,1e30,kappa_max(0.10,0.05))
        u = vc.FullParams(2e6,1e7,1e6,5e6,2e8,5e5,1e30,kappa_max(0.60,0.30))
    else:
        s = vc.FullParams(1e8,5e8,5e7,2.5e8,5e9,2e7,1e11,kappa_max(0.10,0.05))
        u = vc.FullParams(2e6,1e7,1e6,5e6,2e8,5e5,2e10,kappa_max(0.60,0.30))
    return ml.Stack([ml.Layer("selective",2e-7,N,s,0.10,1e-18),
                     ml.Layer("support",1e-4,N,u,0.60,5e-16)])

def run_protocol(stack, pname, dt, T, rest, probe_dp=1e5, probe_dur=60.0, dp_max=1e6):
    pf = protocol(pname, T=T, dp_max=dp_max); st = stack.initial(); t = 0.0
    while t < T - 1e-9:
        t += dt; st, _ = stack.step(float(pf(t)), dt, st)
    kT = float(np.max(st["kap"][stack.slices[1]]))
    while t < T + rest - 1e-9:
        t += dt; st, _ = stack.step(0.0, dt, st)
    hh = stack.layer_thickness_ratio(st)
    while t < T + rest + probe_dur - 1e-9:
        t += dt; st, dg = stack.step(probe_dp, dt, st)
    Lp = st["q"]/probe_dp
    return kT, hh, Lp

def main():
    N, DT, T, REST = 4, 10.0, 7200.0, 3600.0
    PROTOCOLS = ["A","B","C","D1","D2","D3"]; BASELINES = ["elastic","reversible","full"]
    print(f"N={N}/layer, dt={DT}s, T={T}s, rest={REST}s, probe=1e5 Pa/60s")
    print(f"{'baseline':11s} {'proto':5s} {'kappa_sup':>9s} {'h1/H1':>8s} {'h2/H2':>8s} {'Lp_probe':>12s}")
    spread = {}
    for b in BASELINES:
        stack = make_stack(N, b); R0 = float(np.sum(stack.dX/stack.k0)); Lp0 = 1/(8.9e-4*R0)
        lps = []
        for pn in PROTOCOLS:
            kT, hh, Lp = run_protocol(stack, pn, DT, T, REST)
            lps.append(Lp/Lp0)
            print(f"{b:11s} {pn:5s} {kT:9.5f} {hh[0]:8.5f} {hh[1]:8.5f} {Lp/Lp0:12.6f}")
        spread[b] = max(lps)-min(lps)
    print("\nMembrane history-dependence spread H = (max Lp_probe - min Lp_probe)/Lp0:")
    for b,H in spread.items(): print(f"  {b:11s}: H = {H:.6f}")

if __name__ == "__main__":
    main()
