"""Fast deterministic M16 mathematical and interface checks."""
from __future__ import annotations
import json
import numpy as np
from core.visco_compaction import FullParams
from membrane.layered import Layer, Stack
from research.m15_tensorial_gnn.pore_network import cubic_network, effective_permeability
from .deformation import nonaffine_graph
from .transport import spatial_to_reference, reference_to_spatial, darcy_flux, piola_flux, reference_flux


def main():
    checks={}
    F=np.array([[1.1,.17,.03],[0,.92,.04],[0,0,.98]])
    K=np.array([[4,.7,.3],[.7,2,.2],[.3,.2,1.1]])*1e-15
    K0=spatial_to_reference(F,K)
    checks["roundtrip_relative_error"]=float(np.linalg.norm(reference_to_spatial(F,K0)-K)/np.linalg.norm(K))
    gradx=np.array([1.,-2.,.5])*1e5; gradX=F.T@gradx
    q=darcy_flux(K,1e-3,gradx); Q=piola_flux(F,q); Q0=reference_flux(K0,1e-3,gradX)
    checks["flux_mapping_relative_error"]=float(np.linalg.norm(Q-Q0)/np.linalg.norm(Q))
    checks["symmetry"]=bool(np.allclose(K0,K0.T)); checks["positive_definite"]=bool(np.linalg.eigvalsh(K0)[0]>0)
    net=cubic_network(seed=1661,parent_id="verify",nodes_per_axis=4)
    state=net.deform(F); Kgraph=effective_permeability(state)
    rng=np.random.default_rng(92); Qrot,_=np.linalg.qr(rng.normal(size=(3,3)))
    if np.linalg.det(Qrot)<0: Qrot[:,-1]*=-1
    Krot=effective_permeability(net.deform(Qrot@F))
    checks["graph_rotation_relative_error"]=float(np.linalg.norm(Krot-Qrot@Kgraph@Qrot.T)/np.linalg.norm(Kgraph))
    n0=nonaffine_graph(net,F,0.0); n1=nonaffine_graph(net,F,1e-4)
    checks["nonaffine_zero_matches_affine_relative_error"]=float(np.linalg.norm(n0.edge_conductance-state.edge_conductance)/np.linalg.norm(state.edge_conductance))
    checks["nonaffine_small_change_finite"]=bool(np.all(np.isfinite(n1.edge_conductance)) and np.all(n1.edge_conductance>0))
    Kn=effective_permeability(nonaffine_graph(net,F,.04))
    Knrot=effective_permeability(nonaffine_graph(net,Qrot@F,.04))
    checks["nonaffine_rotation_relative_error"]=float(np.linalg.norm(Knrot-Qrot@Kn@Qrot.T)/np.linalg.norm(Kn))
    # Real M2 Stack entry point: test scalar closure with a valid constitutive point.
    params=FullParams(2e6,2e6,1e6,1e6,1e8,1e6,1e8,.8)
    stack=Stack([Layer("support",1e-6,2,params,.35,8e-16)],mu_w=1e-3)
    st,diag=stack.step(1e5,1.0,stack.initial())
    checks["m2_step_closure_residual_relative"]=float(diag["closure"]/1e5)
    checks["m2_positive_flux"]=bool(st["q"]>0)
    checks["m2_state_finite"]=bool(np.all(np.isfinite(st["lam"])) and np.all(st["lam"]>0))
    limits={"roundtrip_relative_error":1e-12,"flux_mapping_relative_error":1e-12,"graph_rotation_relative_error":1e-10,"nonaffine_rotation_relative_error":1e-10,"m2_step_closure_residual_relative":1e-9}
    failures=[name for name,tol in limits.items() if checks[name]>tol]
    failures += [name for name in ("symmetry","positive_definite","nonaffine_small_change_finite","m2_positive_flux","m2_state_finite") if not checks[name]]
    result={"checks":checks,"limits":limits,"failures":failures,"status":"PASS" if not failures else "FAIL"}
    print(json.dumps(result,indent=2))
    if failures: raise SystemExit(1)

if __name__=="__main__": main()
