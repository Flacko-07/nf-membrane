# NF_MEMBRANE — consolidated research report

**Status:** computational verification complete for the implemented M3/M4 engine;
experimental inference is bounded by available A1/A2 evidence. No coupled A1 model is
claimed experimentally validated.

## Research question

The project asks how pressure driven deformation of the porous support in a thin film
composite membrane can change composite water transport, and which finite strain,
viscoelastic and irreversible compaction mechanisms can be justified from the available
measurements. The implementation provides a verified material point and layered
calculation framework; the current experiments do not identify a unique A1 constitutive
or transport model.

## Active implementation

The authoritative constitutive implementation is `core/hyperelastic.py`,
`core/viscoelastic.py` and `core/visco_compaction.py`, assembled by `membrane/`. The
kinematics use `F = F_e F_v F_c`, with isochoric anisotropic `F_v` and isotropic
compaction `F_c = exp(-kappa/3) I`. Stresses and internal forces follow from the
implemented free energy. The M9 equation audit checks energy derivatives, Mandel
conjugacy, dissipation identities, tangent consistency, admissible bounds and solver
failure behavior. The layered flux solver now raises explicitly when its inner
iteration limit is reached; regression coverage confirms the accepted input state
remains unchanged on failure. The separate scalar foam diagnostic is phenomenological. It is not
the active constitutive engine and its fitted pressure scale must not be transferred to
a Mandel stress yield surface.

Older rejected foam code has been moved to `prototype/quarantine/`; it is not imported,
tested as current science, or included in the active model API.

## Experimental evidence and model results

### A1 — commercial SW30-XLE

Davenport et al. (2020) report a decline in loaded composite permeance with pressure and
substantial residual support thickness reduction after unloading; PALS indicates that
the selective layer does not irreversibly compact under the examined protocol. This
supports a qualitative association between support changes and composite loss. It does
not supply an isolated SW30 support permeability, surface porosity or loaded support
stretch. Quantitative coupling and mechanical parameter calibration for A1 are therefore
not identified. The figure digitization and prose values that differ are retained as
separate records.

### A2 — laboratory PA/PSf on Sepro PS20

The A2 Table 1 surface porosity, modal pore radius and selective layer thickness
reconstruct Davenport's *calculated* effective thickness using Ramon et al.'s Eq. (7),
with no fitted geometric coefficient. This is a consistency check against a calculated
quantity. The one point calibration plus geometry predicts the other measured A2
permeance rows substantially better than a constant permeance null in the recorded
comparison. The result is evidence that the geometric path model is a useful A2
predictor for this dataset, not independent validation of the assumed pore geometry.

The A2 support pore geometry is idealized as a square array; the mapping from modal PSD
radius to the model radius is assumed. Ramon et al. describe Eq. (7) as an approximate
trend relation and show deviations from numerical solutions, particularly at low
porosity. The low porosity A2 states and missing Davenport SI limit stronger conclusions.

## Verification results

The independent checks run on this checkout under Python 3.14.5 and NumPy 2.4.4:

| Check | Result |
|---|---:|
| Hyperelastic core | 9/9 pass |
| Viscoelastic branch | 9/9 pass |
| Compaction branch | 11/11 pass |
| Layered assembly | 7/7 pass, including a forced failure and transactional state check |
| Membrane base | 6/6 pass |
| M9 equation and numerical contract | 26 pass, 0 fail, 0 not run |
| M9 record presence manifest | complete |

These are mathematical, numerical and code verification results. They are not
experimental validation. The foam implementation rejected during this audit was
removed from active imports and retained in quarantine because its internal state
kinematics and solver behavior contradicted the verified engine contract.

## Parameters and identifiability

The A1 residual thickness data alone do not identify equilibrium elastic constants,
Maxwell parameters, loaded support deformation, the mapping between applied hydraulic
pressure and mean Mandel stress, or a unique irreversible compaction law. A scalar
pressure fit remains a phenomenological diagnostic. Parameters inferred from A2 are not
transferred to A1. The A2 geometry uses reported inputs and no fitted coefficient, but
its pore radius correspondence and idealized arrangement remain assumptions.

## Reproduction and data status

Runtime dependency and verification commands are in the root README and
`requirements.txt`. Input values, digitization logs, source access and SHA-256 provenance
are under `research_data/`. A full review archive with the six original PDFs is retained
and regenerated with the project bundle script.

## Open limitations and next milestone

The Davenport supplementary information, including the original effective-thickness
calculation, was not recovered. A1 needs independent support transport and surface
porosity measurements, plus loaded-state mechanical characterization, before a
quantitative coupled model can be calibrated. A2 would benefit from measured pore
spatial statistics or pore-resolved imaging, uncertainty covariance for porosity and
radius, and independent path-length or effective-diffusivity measurements. Until such
data exist, a pore-scale numerical solution would add assumed geometry rather than
resolve the experimental identifiability problem.

The next milestone is a source-complete A2 dataset package and a blinded A2 prediction
using independently measured morphology, followed by A1-specific support measurements.
Detailed derivations and audit history remain in the linked documents; source-to-equation
mapping is in `docs/SOURCE_TRACEABILITY.md`.
