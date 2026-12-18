# M10 mechanical model discrimination

## Question and evidence boundary

M10 asks which ingredients the current model needs and what observations distinguish
them. The active confined material-point model has an 8-parameter `FullParams` record
(`mu_eq`, `lambda_eq`, `mu_neq`, `lambda_neq`, `eta_D`, `H_c`, `eta_k`, `kmax`). Its
finite-strain energy, stress and implicit evolution are verified in code. Those tests
do not show that all eight parameters are identified for a particular membrane.

The experimental record does not contain a pressure/time-resolved, loaded mechanical
trajectory for either dataset. A1 has five residual support-thickness means including
the zero-pressure reference, plus four loaded composite-water-permeance means. A2 has
four pressure levels with surface morphology and direct composite permeance; it is a
different lab-fabricated system and cannot identify A1 parameters. Davenport's A1
thickness observations are post-unloading, while its permeance observations are loaded.

## Hierarchy

| Model | Kinematics and state | Free energy / stress | Dissipation and symmetry | Parameters and signatures | Current evidence |
|---|---|---|---|---|---|
| **M0 elastic reference** | `F` only; no history state. | Current compressible neo-Hookean `Psi0(F)`; `P = dPsi0/dF`. | No internal dissipation; isotropic. | 2 elastic constants. At full unloading/equilibrium returns to its unique stress-free reference and cannot produce a permanent set. | Residual A1 thickness rules out M0 only if post-unloading observations are after sufficient equilibration; that elapsed recovery time is not established as a limiting-equilibrium measurement. |
| **M1 reversible viscoelastic** | `F = Fe Fv`; current model's confined state uses `ev` for isochoric Maxwell flow. | Equilibrium plus non-equilibrium hyperelastic branches; stress is derived from both branches. | Positive viscous dissipation for the implemented Maxwell flow; isotropic branches. | 5 current parameters. Predicts time-dependent loading and unloading, followed by eventual recovery if the material has no irreversible state. A broad spectrum can require multiple relaxation times. | A single residual-time observation can be mimicked by a long relaxation time. No A1/A2 time series separates a slow Maxwell tail from permanent set. |
| **M2 current irreversible compaction** | `F = Fe Fv Fc`, `Fc = exp(-kappa/3) I`; scalar `kappa` plus `ev`. | Current three-dimensional stored energy in `core/visco_compaction.py`; stress and compaction force derive from that energy. | Confined viscous rate `ev_dot=(M33-M11)/(3 eta_D)`; `A_k=−tr(Meq+Mneq)/3−H_c k`; `k_dot=(1−k/kmax)<A_k>+/eta_k`. Current model is isotropic in irreversible compaction. | 8 `FullParams` values. Predicts residual set and protocol dependence, but a single thickness curve cannot separate elasticity, viscosity, hardening, viscosity scale and compaction bound. | Code/equation verified; not experimentally calibrated to A1. The pressure-to-effective-stress and support morphology closures remain assumptions. |
| **M3 directional compaction / evolving fabric** | Candidate `Fc=exp(−Ec)`, with `Ec=kappa I/3 + A`, `A=A^T`, `tr A=0`; five independent components in 3D before symmetry reduction. Optional structural direction/fabric. | Retain an elastic energy in the elastic distortion; add hardening energy for `kappa`, `A`, and fabric. Derive driving forces from those energies. | Use an objective material or spatial fabric representation and a convex dissipation potential `R(Ec_dot, A_dot)`; a positive-semidefinite mobility then gives nonnegative force-rate power, subject to contraction bounds. | At least five extra state components plus evolution/hardening parameters; a known transverse axis reduces the independent anisotropy but does not eliminate rate parameters. Predicts different axial/lateral residual strains and directional pore closure. | Not implemented. No measured directional strain, orientation distribution, or loaded pore map currently identifies it. |
| **M4 alternative dissipative laws** | (a) More Maxwell branches; (b) volumetric/deviatoric viscoplastic flow; or (c) pressure-sensitive cap surface with hardening. | Maxwell branches add stored energy; viscoplastic/cap model adds an elastic domain/yield function and hardening energy. | Specify rates from a convex potential or admissible overstress law and check each force-rate product. Cap flow must respect volumetric/deviatoric conjugacy and state bounds. | Each Maxwell branch adds modulus/relaxation information; a cap adds at least cap pressure/hardening and rate parameters. Different signatures are frequency dependence, lateral-vs-axial plastic strain, and different hydrostatic/shear yield paths. | Candidate families only. No basis for selecting or fitting a cap or extra relaxation branch from current data. |

The additive logarithmic-strain and multiplicative finite-strain descriptions can produce
similar responses for restricted one-dimensional paths after parameter changes. They
are not distinguished by a single axial residual-thickness curve. Likewise, a
multi-branch Maxwell spectrum can approximate a slow transient that a one-state
irreversible model calls a permanent set. A better fit on four pressure levels is not
evidence for a more correct mechanism.

## Mathematical checks required of any extension

1. State the configuration and frame of every internal variable. Under a superposed
   spatial rotation `Q`, energy must be invariant and spatial stress/flux must rotate
   consistently.
2. Derive `P` and each internal force by differentiating one declared free energy.
3. Write the Clausius-Duhem residual and show that the chosen evolution rule makes its
   internal-variable contribution nonnegative.
4. Require `det(Fc)>0`; constrain directional logarithmic compaction so that no
   unmeasured expansion is silently admitted.
5. Recover M2 exactly when `A=0` and the added relaxation/plastic rates are disabled.
6. Verify zero stress, monotone irreversible compaction where assumed, dissipation,
   objectivity, and time-step convergence independently of calibration.

For a directional extension, a symmetric traceless `A` alone is not sufficient to
define physics. It needs a declared orientation law, stored-energy coupling, an
objective evolution rule, and an experiment that observes directional deformation.
The current scalar compaction is therefore retained.

## Identifiability and expected separating experiments

- **M0 vs any history model:** measure residual thickness after release and after
  progressively longer recovery. M0 predicts zero residual at equilibrium.
- **M1 vs M2:** record time-resolved loading, unloading, and logarithmically spaced
  recovery measurements until the residual reaches a stable plateau. A finite-time
  residual by itself does not distinguish the two.
- **One Maxwell branch vs several:** use multiple dwell/frequency scales spanning the
  relaxation spectrum, and hold out part of the time protocol.
- **Isotropic vs directional M2/M3:** measure axial and at least two lateral strains;
  rotate the sample relative to the load and compare pore morphology along those axes.
- **Pressure-sensitive cap vs scalar compaction:** combine confined compression with
  at least two lateral-confinement or triaxial stress paths. A single hydrostatic-like
  compression path cannot identify a cap shape.
- **M2 constitutive vs poroelastic stress partition:** measure local pore pressure and
  skeleton deformation during both drained and rapid/undrained loading.

The synthetic recovery-time experiment and numerical rank calculations are in
`benchmarks/m10_synthetic_identifiability.py` and
`results/m10/synthetic_identifiability.json`. They use a deliberately reduced
observation equation; they do not recover or validate `FullParams`.

## Conclusion

Keep M2 as the verified reference implementation. Current measurements support neither
the eight-parameter constitutive calibration nor added tensorial internal state. The
smallest decisive next measurement is a same-sample pressure/unloading/recovery series
with simultaneous loaded thickness and permeance; directional morphology and three-
dimensional homogenization are later gates, not the first addition.

## Sources

- Current free-energy and evolution derivations: [`MULTIPLICATIVE_STRESS_DERIVATION.md`](MULTIPLICATIVE_STRESS_DERIVATION.md), [`MAXWELL_EVOLUTION_DERIVATION.md`](MAXWELL_EVOLUTION_DERIVATION.md), and [`PLASTIC_CONJUGACY_DERIVATION.md`](PLASTIC_CONJUGACY_DERIVATION.md).
- Finite anisotropic multiplicative inelasticity and structural tensors: Sansour, Karšaj & Sorić (2007), [DOI 10.1016/j.jmps.2007.03.013](https://doi.org/10.1016/j.jmps.2007.03.013).
- Thermodynamic multiplicative viscoplasticity with plastic volume change: Scheidler & Wright (2001), [DOI 10.1016/S0749-6419(00)00080-2](https://doi.org/10.1016/S0749-6419(00)00080-2).
