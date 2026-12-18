# Multiscale research architecture and evidence gates

## Active capability

The project has a verified finite-strain material-point engine and a 1D layered
through-thickness solver. The active model uses a multiplicative elastic/viscous/
compaction split and couples local states to a scalar porosity/permeability closure and
Darcy flux. This is an internally verified research framework, not a three-dimensional
spatial simulation and not a uniquely calibrated membrane law.

The current layered solver resolves variation across thickness only. Its cells are
material points, not pore-resolved elements. It assumes an effective-stress boundary
convention, scalar permeability, and a closure from stretch to porosity/permeability.
It does not resolve in-plane stress, oriented pore collapse, connectivity, selective
layer defects, or a measured pore network.

## Research layers and contracts

| Scale | State/inputs | Observation operator | Evidence gate before implementation |
|---|---|---|---|
| Chemistry | Polymer repeat-unit/sequence, crosslinking, additives, fabrication and conditioning | Chemistry descriptors with explicit identity and provenance | Paired polymer chemistry and membrane-performance data; no substitution of gas labels for aqueous NF targets. |
| Molecular/segmental | Sorption, mobility/free volume, chemistry-specific interactions | Independently measured sorption/diffusion or validated atomistic outputs | State conditions, force-field provenance, finite-size/convergence checks, and held-out polymer validation. |
| Morphology | 3D support and selective-layer geometry, pore size/connectivity, anisotropy, defects | Loaded/residual imaging and pore statistics with uncertainty | Same-sample morphology and transport; spatial maps adequate for the claimed resolution. |
| Constitutive mechanics | `F`, viscoelastic internal variables, irreversible compaction, fabric if supported | Stress, loaded/residual thickness and lateral strain under known pressure/time path | Independent multiaxial/time-dependent data and identifiable parameters; compare simpler alternatives. |
| Homogenized transport | Morphology-conditioned tensor `K`, selective-layer resistance, interfacial accessibility | Water flux and solute rejection under recorded feed/operating state | Independent support transport, surface accessibility and loaded morphology; validate on withheld conditions. |
| Device/stack | Spatial pressure, concentration polarization, fouling/scaling only when measured | Module flux/rejection and mass balance | Module geometry and operational data; quantify model discrepancy and scale-up uncertainty. |

## Tensorial mechanics and morphology

The present formulation stores tensorial deformation and stress at a material point,
but its irreversible compaction map is isotropic. A tensorial fabric or anisotropic
permeability variable would add parameters that the current A1/A2 measurements do not
identify. Do not add such variables until imaging or directional mechanical/transport
measurements support them. Report loaded and post-unloading states as distinct
observation operators; the current A1 thickness/permeance pair mixes these states.

Pore-scale homogenization should use measured or statistically supported 3D morphology
and compare predicted effective transport against independent support permeance. The
A2 square-array relation is an analytical approximation and modal pore radius mapping,
not a substitute for a pore map. A2 agreement with a calculated thickness is a
consistency check, not independent pore-resolved validation.

## Chemistry and learning

The external GNN project targets six-gas permeability in polymer membranes and has
data/validation weaknesses recorded in `GNN_REFERENCE_AUDIT.md`. NF-Membrane has no
curated paired chemistry-to-aqueous-NF dataset. Do not train or import gas physics
heuristics into water permeance or rejection. A future model needs explicit identities,
units, censoring/missingness, fabrication and test conditions, sample-level split
groups, an external test set, raw predictions, and ablations against simple baselines.

## Evidence-led sequence

1. Maintain canonical source/provenance records and enforce A1/A2 sample separation.
2. Obtain A1 loaded-state thickness/morphology and independent support transport; for
   A2 obtain spatial pore statistics and uncertainty covariance.
3. Test the current scalar closures against those independent observations and compare
   against constant-support and interfacial alternatives on withheld pressures.
4. Add tensorial morphology/fabric only if directional evidence rejects isotropy.
5. Add chemistry-to-property or ML components only after a traceable paired dataset
   and group-held-out validation exist.
6. Couple to module-scale concentration polarization/fouling only with operating data
   that identify those mechanisms.

The current software verification establishes code and equation consistency. None of
these gates should be described as experimental proof until the corresponding
independent measurements exist.

## M10 effective stress and transport tensor decision

The layered solver's current cell target is `sigma' = p_cell - p_feed`, the
`alpha = 1` Terzaghi limit with tension-positive skeleton stress and compressive
targets negative. In linear Biot poroelasticity the skeleton stress is coupled to pore
pressure through a material coefficient; `alpha = 1` is a limiting assumption, not a
universal property of porous polymer. M10's fixed-geometry sensitivity script compares
`sigma'_cell = -p_feed + alpha*p_cell` for `alpha` in `[0,1]` at a 1 MPa feed pressure.
It tests only the stress mapping and holds pore pressure/geometry fixed; it does not
solve deformation or infer `alpha`. Use the value 1 until a pressure/strain/pore-pressure
measurement can discriminate the alternatives, and report it explicitly.

The tensor Darcy law `q = -K grad(p)/mu` has spatial `K` in m². It must transform as
`K' = Q K Q^T`, remain symmetric positive definite, and reduce to `k I` in the
isotropic limit. A known transverse direction needs two principal permeabilities; a
general symmetric tensor needs six independent components. A through-thickness-only
flux measurement has no information about the other components. The reference-frame
flux transform and `K0 = J F^{-1} K F^{-T}` are specified in
`M10_TRANSPORT_DISCRIMINATION.md`. No tensor transport implementation is added.

An evolving fabric tensor is admissible only if its frame, objectivity, symmetry and
free-energy/dissipation coupling are stated. A possible logarithmic irreversible
deformation is `Fc = exp[-(kappa I/3 + A)]` with symmetric traceless `A`; it requires
directional data and a constrained evolution law. Until those data exist, the
verified isotropic scalar closure remains the minimal implementation.
