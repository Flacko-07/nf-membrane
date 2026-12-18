# M11 model-based experimental design

## Design question

Can a practical load/hold/unload/recovery observation sequence distinguish M0 elastic
response, M1 reversible viscoelasticity and M2 the current irreversible compaction
formulation? The analysis uses only the existing hyperelastic, visco-compaction,
porosity/permeability and layered Stack solvers. All inputs and outputs are synthetic;
none are fitted to A1 or A2.

## Controlled scenarios

The central numerical scenario uses the M9 support material values with a 5x support
stiffness multiplier. That multiplier keeps the 30–150 bar coupled stack trajectories
inside the current admissible porosity domain. Scenario checks use:

| Scenario | Support stiffness scale | Maxwell viscosity multiplier | Compaction viscosity multiplier |
|---|---:|---:|---:|
| stiffer / fast rates | 8 | 0.1 | 0.1 |
| central synthetic case | 5 | 1 | 1 |
| lower stiffness / slow rates | 5 | 10 | 10 |

The rate multipliers span one decade on either side of the M9 synthetic values. These
are deterministic coverage points, not a probability distribution, prior or parameter
estimate. All cases are isothermal because the current constitutive equations do not
have a temperature law.

## Candidate designs and result

| Candidate | Fresh coupons | Protocol | Worst pairwise separation at conservative doubled noise | Meets 3-sigma rule? |
|---|---:|---|---|---|
| Four pressure levels, loaded permeance only | 4 | 30, 70, 110, 150 bar; 600 s hold each | See machine-readable scores | No |
| One high-pressure residual-only test | 1 | 150 bar; 600 s hold; thickness and frozen-geometry residual permeance | See machine-readable scores | No |
| One high-pressure full-state test | 1 | 150 bar; 3,600 s hold; loaded, dwell, unload and recovery measurements | See machine-readable scores | **Yes** |
| Two-pressure full-state test | 2 | 70 bar / 1,800 s and 150 bar / 3,600 s on fresh coupons | See machine-readable scores | **Yes** |

The detailed pairwise values in results/m11/design_analysis.json are computed for
each model pair, each deterministic scenario and three assumed noise levels. The
minimum decisive design among the candidates is one fresh coupon at 150 bar with:

1. a 300 s linear pressure ramp;
2. a 3,600 s pressure hold;
3. loaded support thickness, local axial stretch and water permeance measured together;
4. support thickness sampled during the hold;
5. a 300 s ramp to zero pressure, followed by immediate residual thickness and
   frozen-geometry permeance;
6. recovery observations at 60, 300, 1,800 and 7,200 s for thickness and small-gradient
   frozen-geometry permeance.

At nominal assumed noise, the worst M0–M1, M0–M2 and M1–M2 noise-scaled distances are
22.47, 118.86 and 117.81. At twice the assumed noise, the minimum distances across
all three selected scenarios are 11.23, 59.43 and 58.90, so all pairs still exceed 3.
The one-coupon design uses a 3,600 s
hold and one high-pressure exposure. The two-pressure design gives slightly greater
separation but doubles the coupon count and uses 5,400 s combined pressure-hold time.

The pressure-only design cannot identify which mechanical history generated the
transport change. A residual-only endpoint strongly separates M2 from the other cases
but cannot reliably distinguish M0 from M1. Dwell and recovery-time mechanics are the
minimum additional observations that resolve that ambiguity in this scenario study.

## Loading rate, unloading rate and initial state

The protocol sensitivity sweep uses M2 at 70 bar with an 1,800 s hold. Changing the
loading ramp from 60 to 300 to 1,800 s changes loaded support-thickness ratio from
0.94545 to 0.92751 to 0.86511; the largest recovery/transport feature changes by
139.4 LMH/bar relative to the 300 s ramp. Ramp rate therefore needs to be specified
and logged alongside the pressure level and hold duration. Changing the unloading
ramp from 60 to 300 to 1,800 s changes residual support ratio from 0.85392 to 0.85370
to 0.84864. Unloading rate has a smaller effect in this one scenario, but is not
assumed irrelevant.

The initial-state comparison uses a 30 bar conditioning cycle, a 7,200 s recovery, and
then the measured 30 bar cycle. M0 and M1 return to their fresh-state trajectory to
numerical precision after that recovery. M2 does not: residual support ratio changes
from 0.95313 in the fresh start to 0.93189 after the preconditioning cycle, and frozen-
geometry residual permeance changes from 905.84 to 863.29 LMH/bar. The decisive
protocol therefore calls for a fresh sample or a fully recorded conditioning history.
These protocol variations are included in the JSON evidence but are not part of the
three-scenario pairwise separation score.

This is a conditional design recommendation, not universal optimality. It assumes the
listed parameter scenarios, the 3-sigma distance threshold, and these instrument
resolutions: 0.002 absolute support-thickness ratio, 0.001 axial strain, and the larger
of 1 LMH/bar or 3% for permeance. The noise sensitivity analysis also evaluates half
and twice those values. A 150 bar pressure rating, sample integrity and instrument
feasibility must be confirmed before running the proposed protocol. If that pressure
cannot be applied safely, the two-pressure candidate is a lower-maximum-pressure
alternative only if its 150 bar second coupon is also feasible; a new lower-pressure
full-state design should be recomputed otherwise.

## Layer-resolved and directional measurements

The layered solver calculates selective-layer and support-layer Darcy resistance
components from the same intact-stack state. These are model decompositions, not
independent observed permeances: isolating a layer changes boundary conditions and may
change its mechanical state. An independently measured support-only transport coupon
and a selective-layer transport control would be useful validation controls, but the
current model cannot turn those separated-coupon measurements into a paired same-state
observation without extra boundary and interface physics.

Directional strain is not an available output. The current model imposes one-dimensional
through-thickness deformation and has isotropic scalar transport; it cannot predict
in-plane strain or directional permeability. Directional strain measurements are
therefore a targeted future test for anisotropy, not part of the quantitative M0/M1/M2
score. No 3D imaging is required to answer this model-discrimination question.

## Reproduction and records

Run py -3.14 benchmarks/m11_forward_observation_model.py,
py -3.14 benchmarks/m11_design_analysis.py, and
py -3.14 tests/verify_m11_forward_observation_model.py.

The forward trajectories are in results/m11/forward_model_trajectories.csv;
candidate scores are in results/m11/design_scores.csv; detailed design scenarios,
pairwise distances and sensitivity matrices are in results/m11/design_analysis.json.
