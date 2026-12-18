# Assumption register

This register separates mathematical choices, source approximations, and missing
measurements. A verified implementation only establishes that its equations are
implemented consistently; it does not establish that the equations describe a given
membrane.

| ID | Assumption or unresolved choice | Current use and evidence | Consequence / identifiability | Discriminating measurement or next action |
|---|---|---|---|---|
| A-01 | Multiplicative split `F = Fe Fv Fc`, with `Fc = exp(-kappa/3) I` | Active finite-strain material point; documented in `MULTIPLICATIVE_STRESS_DERIVATION.md` | A constitutive architecture choice. A1 does not identify the split or its parameters uniquely. | Measure loaded and residual 3D support deformation through a pressure/unloading/time protocol; compare alternative splits on held-out protocols. |
| A-02 | Isochoric, anisotropic Maxwell flow and deviatoric driving stress | Active viscoelastic branch and its derivation | Restricts viscous volume change and permits directional relaxation; not identified by the current thickness/permeance series. | Time-resolved confined and unconfined relaxation with volumetric and lateral strain. |
| A-03 | Isotropic irreversible compaction variable and isotropic `Fc` | Active compaction branch | Cannot represent fabric evolution, oriented pore collapse, or spatial heterogeneity. | In-situ 3D morphology or directional strain under load and after unloading. |
| A-04 | Selected hyperelastic free energy and finite number of internal variables | Active engine; equations and derivatives are numerically verified | Verification does not choose among competing energies or prove material adequacy. Several constants remain unidentifiable. | Independent stress/strain and relaxation data over multiple loading paths; compare nested alternatives out of sample. |
| A-05 | Mapping applied hydraulic pressure to local effective stress; Terzaghi coefficient `alpha = 1` in the 1D layered solver | Implemented boundary/effective-stress convention in `membrane/layered.py` | Local stress partition and poroelastic coupling are not directly measured in the available A1/A2 record. | Measure pore pressure and local solid deformation across a supported membrane while loaded. |
| A-06 | Scalar porosity/permeability closure in the layered support | Implemented as a geometric constitutive closure in `membrane/compaction.py` | Homogenizes a heterogeneous pore network; it cannot resolve surface pore accessibility or connectivity changes. | Loaded-state bulk and surface porosity, connectivity and support permeability on the same specimen. |
| A-07 | A2 square-array interfacial path approximation and mapping of modal PSD radius to `R1` | Ramon, Wong & Hoek (2012), Eq. (7), as traced in `SOURCE_TRACEABILITY.md` | An approximate geometry relation, not an observed pore path. A2 agreement against Davenport's calculated effective thickness is not independent validation. | Spatial pore maps plus independently measured effective path length or selective-layer flux. |
| A-08 | A1 and A2 are separate experimental systems; values and fitted parameters do not transfer between them | Davenport source records and audits `M9_10_DATASET_PAIRING_AUDIT.md`, `M9_13_A1_DATA_AUDIT.md` | Prevents pseudo-replication and cross-system calibration. A1 lacks the A2 surface morphology/support transport inputs needed for quantitative coupling. | Obtain A1-specific loaded surface morphology and isolated support transport. |
| A-09 | Reported SDs and digitization uncertainties are kept distinct; covariance is generally unavailable | Canonical data and digitization metadata | Treating errors as independent would understate uncertainty for derived geometry/permeance. No covariance is inferred without evidence. | Recover raw replicate data or supplementary files; otherwise sensitivity analysis over plausible covariance. |
| A-10 | A1 thickness is residual post-unloading while permeance is measured under applied pressure | Figure 1B interpretation in `M9_13_A1_DATA_AUDIT.md` | These are not paired observations of one state; direct loaded strain-to-permeance calibration is not supported. | Simultaneous in-situ thickness/morphology and permeance at each pressure, followed by unloading. |
| A-11 | Molecular descriptors may inform chemistry, but no current descriptor-to-aqueous-transport bridge is established | GNN reference audit in `GNN_REFERENCE_AUDIT.md`; its target is gas permeability in polymer membranes | Gas/polymer correlations cannot be relabeled as aqueous NF rejection or water permeance. | Curated chemistry and aqueous NF data with polymer identity, membrane fabrication, feed chemistry, pressure, temperature, rejection and censoring metadata. |

## Decision rule

Do not add a constitutive term or train a predictor merely because it is plausible. Add
it only when its state variables and observation operator are defined, inputs are
traceable, parameters are identifiable from a stated experiment, and a falsifiable
comparison against a simpler model can be run. Until then, keep the choice explicit
and carry it as uncertainty or a deferred experiment.

## References

- Davenport et al. (2020), DOI [10.1016/j.memsci.2020.118268](https://doi.org/10.1016/j.memsci.2020.118268).
- Ramon, Wong & Hoek (2012), DOI [10.1016/j.memsci.2012.05.013](https://doi.org/10.1016/j.memsci.2012.05.013).
- Equation, source-file, and extraction links are listed in `SOURCE_TRACEABILITY.md` and `research_data/literature/source_register.csv`.
