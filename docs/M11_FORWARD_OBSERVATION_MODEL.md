# M11 forward observation model

## Scope and evidence boundary

The operators in benchmarks/m11_forward_observation_model.py call the current
core.visco_compaction material-point update through membrane.layered.Stack.step.
Every reported trajectory is synthetic. The support stiffness multiplier of 5, the
transport constants, rate constants, and assumed measurement noise are scenario inputs,
not estimates from A1 or A2. No Davenport rows enter these simulations.

All M0, M1 and M2 runs use the same Stack transport solver, stress update, pressure
history and time grid. The closure tolerance is 1e-11, unchanged from Stack.step. The
flux iteration cap is raised to 500 for this analysis because some feedback cases need
more secant iterations; the closure tolerance and equations remain unchanged.

## Shared layered equations

For each cell j, current layer thickness is

\[
\delta_j = \lambda_{z,j}\,\Delta X_j,\qquad
R_h = \sum_j \frac{\delta_j}{k_j},\qquad
q = \frac{\Delta P}{\mu_w R_h}.
\]

The pressure profile follows the series Darcy resistances. The mechanics uses the
existing alpha=1 effective-stress target sigma'_j = p_j - p_feed in
membrane/layered.py. The existing scalar porosity/permeability closure maps the
current stretch into phi_j and k_j. It is isotropic and does not resolve directional
transport.

## Observation operators

| Observable | Operator | Meaning and limit |
|---|---|---|
| Loaded total support thickness | h_sup = sum(delta_j) over support cells | Current support thickness during positive pressure, not the post-unloading SEM state. |
| Loaded local axial deformation | Cell-wise lambda_z,j (and reported lambda_z,j - 1) | Confined through-thickness stretch from the mechanical solver. No in-plane strain is predicted. |
| Loaded water permeance | A_loaded = q / DeltaP from the converged Stack step | Composite selective-plus-support permeance under applied hydraulic pressure. |
| Pressure-hold deformation evolution | Repeated Stack.step(DeltaP, dt, committed_state); sample support thickness during the hold | Every step starts from the last accepted material state. Hold samples do not reintegrate the same interval. |
| Unloaded residual thickness | sum(delta_j) after a pressure ramp to zero | The zero-pressure step evolves Maxwell and compaction variables using the same implicit material update. This is a post-unloading state. |
| Unloaded residual permeance | A_res = 1 / (mu_w * sum(delta_j/k_j)) at the zero-pressure state | Infinitesimal-gradient, frozen-geometry Darcy limit. A finite probe can deform or further compact the sample; that probe-induced mechanical response is not part of this operator. |
| Recovery-time deformation and transport | Repeated zero-pressure material updates to each target time; report thickness and frozen-geometry Darcy permeance at 60, 300, 1,800 and 7,200 s | State history is carried continuously from loading through dwell and unloading into recovery. The transport value is a small-gradient limit, not a simulated finite-flow recovery measurement. |

support_darcy_permeance_lmh_bar reports the hydraulic permeance calculated from
support-layer resistance alone. It is a model decomposition, not a directly measured
support-only coupon result.

## Mechanical hierarchy and scenarios

- **M0 elastic:** non-equilibrium moduli are zero and compaction viscosity is infinite,
  so both internal variables remain frozen. Elastic support and selective-layer
  moduli use the M9 synthetic base values.
- **M1 reversible viscoelastic:** the existing Maxwell branch is active and compaction
  viscosity is infinite, disabling irreversible evolution.
- **M2 current compaction model:** the Maxwell branch and the existing kappa evolution
  are both active.

The shared central case scales the M9 synthetic support moduli by 5 to keep the
30–150 bar coupled Darcy/compaction sweep inside the current admissible porosity
domain. M11's deterministic sensitivity scenarios vary this scale and the relaxation
and compaction timescales. This is a numerical design assumption, not an identified
support modulus or plausible-population distribution. Temperature is not varied:
the current constitutive parameters have no defensible temperature dependence.

The fresh initial state starts at the model reference state. A preconditioned
initial state is also available in the forward script: it runs one complete cycle and
recovery before the reported cycle. All states are passed forward rather than reset
between phases.

## Reproduction

Run py -3.14 benchmarks/m11_forward_observation_model.py and
py -3.14 tests/verify_m11_forward_observation_model.py.

The default run writes results/m11/forward_model_trajectories.csv. It tests the
nominal 110 bar, 3,600 s hold trajectory for each model. This result is a controlled
synthetic comparison, not calibration or experimental validation.
