# M16 Continuum Coupling Report

## Interface

The isolated coupling probe invokes the existing M2 `membrane.layered.Stack` and its `geometry` / `step` methods without changing M2. It records M2 deformation state, porosity, scalar permeability and flux closure residual. Separately, the M15 pore-network solver produces a tensor label, and the tensorial GNN predicts its tensor.

The experimental adapter is `K_coupled = k_M2 K_GNN / (trace(K_GNN)/3)`. Thus M2 supplies the scalar magnitude and the graph prediction supplies a dimensionless directional shape. This defines an executable interface but joins closures with distinct synthetic inputs and calibration. The resulting error relative to graph truth is therefore diagnostic only and is not proof of added predictive value.

## Configuration transformation

With spatial flux `q` and reference flux `Q=J F^-1 q`, and pressure gradients related by `grad_x p=F^-T Grad_X p`, substitution in Darcy's law yields `K0=J F^-1 K F^-T`. Conversely `K=J^-1 F K0 F^T`. This transformation preserves the Darcy flux under change of configuration and maintains symmetry/positive definiteness for orientation-preserving nonsingular F.

## Comparison and evidence boundary

The machine-readable result bundle compares the M2 scalar closure, graph-only tensor prediction, and the scalar-normalized coupled tensor against the independent synthetic graph tensor. A four-way calibrated predictive comparison is not possible because M2 does not predict the graph tensor's directional morphology from matched experimental measurements. No claim of coupling improvement is made. Experimental readiness requires pressure-matched loaded 3D pore morphology and directional aqueous permeability, including loaded deformation, throat/pore distributions, connectivity/tortuosity, interface accessibility and uncertainty.
