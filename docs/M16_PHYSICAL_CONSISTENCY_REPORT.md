# M16 Physical Consistency Report

## Permeability and Darcy law

The independent pore-network solver reconstructs a symmetric effective permeability tensor from conservative Kirchhoff flow solves. Its energy construction gives positive eigenvalues for the tested connected graphs. Tensor models in M15 use a positive isotropic term plus positive dyadic terms, giving symmetric positive-definite outputs by construction; M16 reports predicted minimum eigenvalue per group so shifted violations would remain visible.

Spatial Darcy flow is implemented as `q = -(K/mu) grad_x p`. Tests confirm the flux opposes the imposed pressure gradient and the dissipation `-q dot grad_x p` is positive. Solver checks include interior node mass residuals.

## Rotation and continuity

For seeded arbitrary proper 3D rotations, direct solver covariance error is at floating-point roundoff (about 7e-16 in the recorded run). The fast verification runner also checks rotated graph permeability. A one-part-per-million throat-radius change produces a finite approximately 4.1e-6 relative K change; no smoothing or post-processing is used to conceal physical failures.

## Material and spatial configurations

Using `Q = J F^-1 q` and `grad_x p = F^-T Grad_X p`, reference permeability is `K0 = J F^-1 K F^-T`. The inverse is `K = J^-1 F K0 F^T`. M16 checks positive definiteness, round-trip recovery and equality of spatially computed Piola flux and reference Darcy flux under a general finite F.

## Limitations

The graph's throat conductances use cylindrical Poiseuille flow and omit entrance effects, noncircular sections, slip, inertia, chemistry and unresolved distributions. Positive definiteness applies to connected hydraulic networks with positive edge conductance; disconnected or singular cases require separate handling. Experimental dimensional ranges and measurement noise cannot be assessed without measurements. All M16 verification evidence is synthetic or mathematical.
