# M15 graph representation and hydraulic solver

## Scope

The present graph is a synthetic pore-network graph only. Polymer monomer graphs and polyamide/support interface graphs are not generated: no commercial-polymer molecular identity or state-matched measured interface graph is available in this repository. The graph must not be interpreted as an image reconstruction of SW30-XLE, Veolia AD or another membrane.

## Data contract

Each parent graph has:

- Nodes: pore bodies at fractional reference-cell positions.
- Undirected edges: throat connections; duplicate/self edges are rejected.
- Edge reference radii, water-like viscosity, and a positive history conductance factor.
- A stable `parent_id` that groups every deformation/history state in one split.

The learning model receives scalar node features (normalized degree and boundary flag), scalar edge features (log conductance, log length, log radius and history factor) and separate edge-direction vectors. Absolute positions are not used as scalar neural inputs. Synthetic axes, radii, diagonal-edge frequency and damage are seeded and recorded in `results/m15/dataset_manifest.json`.

## Edge flow and conservation

For a circular cylindrical throat:

`Gij = pi rij^4/(8 mu Lij)`; `qij = Gij (pi-pj)`.

Each interior node solves `sum_j qij=0` via the weighted graph Laplacian with affine pressure values imposed on cell-boundary nodes. A direct energy identity is used for the effective tensor:

`D(g) = sum_e Ge (Delta pe)^2 = (V/mu) g^T K g`.

Solves with `g=e_i` and `g=e_i+e_j` reconstruct the symmetric `K` in m². It is PSD by energy construction; the generated connected 3D grids produce strictly positive eigenvalues. The reference cubic case matches the analytical grid result `Kii=n^2 pi r^4/(8 L^2)` for `n` points per side and no diagonal edges.

## Deformation and irreversible synthetic history

Reference edge vectors transform as `d=F d0`; current direction is `n=d/|d|`. For a cross-section initially normal to `n0`, its area ratio under affine deformation is `J |F^-T n0|`; an equal-area circle defines `r'=r sqrt(J |F^-T n0|)`. This assumes affine node motion and circular equal-area throat sections; real compaction may rotate, close or reconnect throats non-affinely. The synthetic post-compaction-unloaded sample sets `F=I` but preserves a random 0.35 conductance factor on 8% of edges. This illustrates history persistence and is not a constitutive compaction law.

## Limitations of the hydraulic approximation

Poiseuille conductance assumes steady fully developed laminar Newtonian flow through a straight circular tube. It omits entrance/exit losses, tortuous and noncircular sections, partial wetting, slip, surface charge, concentration polarization, osmotic effects, pore-size distributions below graph resolution and support/PA interfacial resistance. Boundary-condition and cell-size effects require a future convergence study. `K` is called the network effective coefficient only for this finite graph and boundary-value problem; no theorem of scale-separated continuum homogenization is claimed.
