# M9 Research Synthesis: Mechanics and Transport in HPRO Membrane Compaction

## 1. Data provenance and limits

- **A1 (commercial SW30-XLE):** Residual support thickness after unloading and loaded composite permeance are available. These are measurements at different states; A1 does not provide independent support permeability or loaded surface porosity.
- **A2 (laboratory PA/PSf TFC on Sepro PS20):** Surface porosity, modal pore radius, selective-layer thickness, and reported effective thickness/permeance are recorded. Some table values are calculated quantities, not independent measurements.
- **Strict separation:** A1 and A2 are different systems. No A2 parameter or morphology value is transferred to A1.

## 2. Mechanical framework

The active project contains a finite-strain material-point model and a 1D layered
through-thickness solver. The scalar foam-plasticity diagnostic fitted to residual A1
thickness is phenomenological and is not the active constitutive law. Mathematical
verification supports consistency of the implemented energy, stress, evolution and
solver contracts; it does not establish unique identification or experimental adequacy.

## 3. Transport comparisons

The tested bulk Kozeny-Carman coupling did not reproduce the A1 composite response
under its assumptions and parameterization. A1 lacks loaded bulk porosity and isolated
support permeability, so this does not falsify bulk transport generally or prove that
uniform pore shrinkage does not occur. A fitted selective-layer permeance is a model
diagnostic, not an independent material measurement.

For A2, reported inputs reconstruct Davenport's calculated effective-thickness values
through the approximate Ramon-Hoek square-array relation. The recorded comparison is
consistent with an interfacial path-length mechanism. It is not independent validation:
the effective thickness is calculated from reported morphology, modal PSD radius is
mapped to an idealized pore geometry, and uncertainty covariance is unavailable. It
does not establish that A1 transport loss is entirely interfacial or exclude selective
layer changes under other conditions.

## 4. Current contribution and open hypotheses

The current contribution is a numerically verified finite-strain/layered research
framework, a provenance-aware A1/A2 data record, and explicit model comparisons. It
does not yet establish a unique mechanism or experimentally supersede prior models.
The following hypotheses remain to be discriminated:

1. Whether irreversibility and finite strain improve held-out prediction over simpler
   mechanical models.
2. Whether measured pore-network changes couple to the internal variable `kappa` or
   require independent morphology state variables.
3. Whether bulk, interfacial, or mixed transport dominates in A1 after A1-specific
   loaded morphology and support transport are measured.

## 5. Next research steps

- Acquire same-sample loaded and residual morphology, support transport and permeance
  measurements for A1; obtain pore maps and uncertainty covariance for A2.
- Discriminate scalar versus tensorial morphology evolution using directional evidence
  before adding fabric variables or 3D spatial mechanics.
- Treat chemistry-to-structure and structure-to-transport mappings as unresolved
  until paired aqueous NF data support their identification.

See `ASSUMPTION_REGISTER.md`, `MULTISCALE_RESEARCH_ARCHITECTURE.md`, and
`GNN_REFERENCE_AUDIT.md` for decision gates and unresolved assumptions.
