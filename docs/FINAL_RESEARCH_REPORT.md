# NF_MEMBRANE — consolidated research report

**Status:** computational verification complete for the implemented M3/M4 engine;
experimental inference is bounded by available A1/A2 evidence. No coupled A1 model is
claimed experimentally validated.

**Research readiness:** B — computationally complete for the current implemented
analyses, with independent experimental validation still required. The M0–M13 evidence
and status audit is in [the milestone completion matrix](MILESTONE_COMPLETION_MATRIX.md).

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

## M12 update: external validation and resistance discrimination

Independent studies now provide layer-sensitive dry compaction evidence, in-operando
membrane/spacer displacement, and high-pressure support morphology and wet transport.
They are complementary but not same-sample paired validation of the A1 model. A
one-point-calibrated fixed selective-layer plus measured-support series-resistance
baseline underpredicts the observed permeance loss in held-out Danalou 55–100 bar data,
showing that measured bulk support resistance alone is insufficient for that material
and protocol. The candidate interfacial disconnection explanation remains unverified:
its pressure-specific fraction is fitted, not measured. No active constitutive equation
or internal variable was changed. Full evidence, extraction limits and reproducible
predictions are in [the M12 report](M12_EXTERNAL_VALIDATION_REPORT.md).

## M10 update: model discrimination and identifiability

M10 preserves the current M2 engine as a verified reference and does not add
unidentified anisotropic or poroelastic parameters. The 8-value `FullParams` model
cannot be identified from at most four higher-pressure contrasts in A1 residual
post-unloading thickness; the separate A1 permeance observations were collected under
applied hydraulic pressure. Local stress,
loading/recovery timing and loaded strain are also unmeasured. A1's four permeance
means observe total composite resistance, not support, selective-layer and interface
parts separately. A2's calculated effective thickness and intrinsic permeance are not
counted as additional observations.

The stress-partition sensitivity confirms that choosing `alpha=1` materially changes
the target stress field: in a fixed-geometry 1 MPa synthetic Darcy field, mean target
stress spans −1.0 MPa at alpha 0 to −0.5 MPa at alpha 1. This is a sensitivity of the
input mapping, not a deformation prediction or alpha estimate.

A2 four-fold leave-one-pressure-out prediction gives RMSE 0.02387 LMH/bar for the
Ramon-Hoek geometry versus 0.28529 for the constant-permeance null. Varying the
unreported within-pressure porosity-radius correlation changes the median T2 RMSE
from 0.126 to 0.0867 LMH/bar in 50,000 SD-scale Monte Carlo draws; the wide ranges and
four-pressure sample mean this remains within-series prediction, not independent
experimental validation.

The synthetic recovery-time study uses separate, explicitly synthetic reduced
equations. Four pressure points at one recovery time have Jacobian rank 4/7 for the
plateau-plus-relaxation model; four pressures across five recovery times give 7/7 at
the selected synthetic parameters. In the noisy synthetic example, the known-structure
M2 model recovers the held-out recovery windows much better than reversible M1. This
supports measuring time-resolved recovery; it does not identify actual NF membrane
parameters.

Profiling found that the confined diagonal material-point update and repeated accepted
Newton residual evaluations dominated the layered-history runtime. The M10 optimization
uses scalar algebra exactly equivalent to the existing diagonal matrix law and reuses
the accepted residual. An independent old-matrix/Newton reference agrees over 80 full
layered steps to `2.2e-13` relative in state and `2.0e-13` in flux, with identical outer
iteration counts; the controlled prefix ran 4.06 times faster under WSL and 5.13
times faster under supported Windows Python 3.14.5 / NumPy 2.4.4. Newton tolerances,
material equations and benchmark resolution are unchanged. The complete 18-command
M10 reproduction suite passed in the supported environment; `layered_history.py` took
156.624 seconds. The native WSL run also passed, but its NumPy 1.26.4 is below the
declared NumPy 2 requirement and is recorded as a compatibility run.

Full M10 model, transport, identifiability and experimental-design reports are linked
from the README. Reproduction logs distinguish the native WSL compatibility run from
the declared Python 3.14 / NumPy 2 environment in `results/reproduction/m10/`.

## M11 update: forward-model experimental design

The M10 phrase “loaded A1 thickness changes” is corrected: A1 SEM support thickness is
measured after unloading, while A1 composite permeance was measured under applied
hydraulic pressure. Those observations remain distinct states.

M11 runs load, dwell, unload and recovery trajectories through the actual layered
transport solver and M0/M1/M2 mechanical variants. At 150 bar with a 3,600 s hold,
simultaneous loaded support thickness, local axial strain and permeance, hold
deformation, residual thickness/permeance and logarithmically spaced recovery
observations distinguish the three scenarios with minimum pairwise separation 11.23
under conservative doubled assumed noise. The result uses a bounded three-case
scenario ensemble, not A1/A2 calibration or a universal optimum. Pressure-only
permeance and residual-only endpoints do not distinguish all three model classes.

The actual-forward-model sensitivity study varies four grouped support parameters,
not the full eight-value M2 parameter set. It reports singular spectra, nullspaces,
noise sensitivity, correlations and finite CRLBs only for full-rank Fisher matrices.
Residual-only sensitivity is rank 2/4 with all four coordinate uncertainties
unbounded; loaded permeance alone is technically full rank but severely ill-conditioned.
No complete M2 parameter calibration is claimed.

The refreshed M9 live-source audit records full SHA-256 fingerprints for the current
files and distinguishes analytical equation equivalence from source-code identity after
the M10 optimization. The exact clean M10 commit 750ae3c was captured and all ten
baseline checks passed under Python 3.14.5 / NumPy 2.4.4. M11 CI runs supported
verification on pushes and pull requests; the long history and M11 design runs are
scheduled weekly and manually dispatchable. See the linked M11 reports and
results/reproduction/m11/ for reproducible evidence. No changes were pushed.

## M13 update: transport model discrimination and research completion

On Danalou et al.'s Veolia AD series, T1 (constant PA resistance plus measured
strain-corrected support permeance) improves held-out RMSE from 0.9955 to 0.6987
LMH/bar versus the T0 constant-composite baseline, but still overpredicts measured
composite permeance by 38–58% at 55–100 bar. This is a deterministic three-point
comparison with no reported sample counts or uncertainty; it does not support a
significance claim or transfer to A1. T2 remains unidentifiable because Q is fitted
from the same transport data and direct pressure-matched interface connectivity is not
measured. No new transport state or constitutive parameter was introduced. The model
equations, errors, imaging limits and paired experimental design are in
[the M13 report](M13_TRANSPORT_DISCRIMINATION_AND_EXPERIMENTAL_DESIGN.md); benchmark
outputs are in `results/m13/`.

## Consolidated scientific limits

- Mathematical consistency and numerical solver behavior have extensive historical
  tests. They do not identify a unique membrane constitutive law.
- M11 discrimination and Fisher analyses are synthetic design studies; their noise
  levels and scenario ensembles are assumptions, not instrument calibration or
  experimental parameter uncertainty.
- A1/SW30-XLE lacks same-state loaded support morphology, isolated support transport,
  interface accessibility and paired covariance. A1 quantitative mechanics/transport
  validation is therefore outstanding.
- Danalou's pressure-indexed Q is fitted, not independently observed. The support
  surface pore-size change does not itself measure 3D interfacial connectivity.
- T0/T1 are point-validated only against three held-out Danalou pressure means, with
  no reported `n` or uncertainty. T1 still has large systematic prediction errors.
- The proposed paired experiment and target uncertainties are prospective design
  criteria. The experiment has not been run and its power is conditional on pilot
  variance estimates.
- Davenport supplementary data remain missing; A1 and A2 parameter transfer is not
  authorized by current evidence. Literature studies from different membranes,
  pressure states and sample-preparation routes are not pooled as paired observations.
- Project readiness is category B, not independent experimental completion. See
  `docs/MILESTONE_COMPLETION_MATRIX.md` for milestone-specific status and blockers.
