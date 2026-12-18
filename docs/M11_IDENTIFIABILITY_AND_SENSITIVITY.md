# M11 identifiability and sensitivity

## Scope

Sensitivity calculations finite-difference the actual layered forward model in
benchmarks/m11_forward_observation_model.py. The synthetic responses are not fits to
Davenport data. The four varied M2 design parameters are grouped log multipliers:

1. support stiffness scaling all support elastic and Maxwell moduli together;
2. support Maxwell viscosity eta_D;
3. support compaction viscosity eta_k;
4. support intrinsic Darcy permeability k0.

Selective-layer properties, H_c, kmax, fluid viscosity and stress partition are fixed.
This is a four-dimensional design subspace, not identification of the eight FullParams
values or the complete M2 model.

The observation Jacobian uses a central 1% log-parameter perturbation. A 5% positive
support-permeability perturbation in the 150 bar scenario can drive the current
compaction model outside its porosity domain; the local derivative is therefore kept
inside the verified physical domain. This records a forward-model boundary rather than
silently clipping porosity.

## Fisher method

For observation vector y and parameter vector theta, the scaled sensitivity is
J_ij = (1/sigma_i) * d y_i / d log(theta_j), with diagonal sigma built from the
declared thickness, strain and permeance noise scenarios. Singular-value rank uses a
1e-8 relative cutoff. The report includes all right-singular vectors and nullspace
directions. A parameter with nonzero nullspace loading is marked unbounded. A
parameter-wise CRLB covariance is only computed by solving the Fisher matrix when it
is full rank; no pseudoinverse is treated as finite uncertainty.

Three diagonal covariance scenarios are evaluated: half, nominal and twice the
assumed measurement standard deviations. Noise assumptions are 0.002 in support
thickness ratio, 0.001 in axial strain and max(1 LMH/bar, 3% of permeance). They are
design assumptions, not measured instrument specifications.

## Candidate design results

| M2 sensitivity design | Rank | Condition number | Nominal log-parameter CRLB SDs: stiffness, eta_D, eta_k, k0 |
|---|---:|---:|---|
| Four loaded-permeance pressure levels | 4/4 | 2.71e6 | 1,035; 80,274; 1,295; 0.323 |
| One residual endpoint | 2/4 | 2.56 | Unbounded for all four coordinates |
| One 150 bar full-state trajectory | 4/4 | 148.5 | 0.0538; 1.146; 0.0877; 0.0222 |
| Two-pressure full-state trajectories | 4/4 | 141.7 | 0.0253; 0.878; 0.0327; 0.0160 |

Loaded permeance alone is algebraically full rank in this parameterization, but its
condition number and near-unit correlations make the resulting parameter-wise CRLBs
enormous. Full rank alone is not practical identifiability. The residual-only design
has rank 2/4; the output includes two explicit nullspace directions and reports every
individual parameter CRLB as unbounded.

The one-coupon full-state design is adequate for the specified M0/M1/M2 model
discrimination threshold, but its M2 stiffness and compaction-viscosity estimates are
strongly correlated (nominal correlation about -0.975), and eta_D remains weakly
constrained. A second pressure improves those correlations and local precision but
costs another coupon. If the objective changes from mechanism discrimination to
parameter estimation, add more pressure-hold and recovery-time variation rather than
claiming these local errors as calibrated uncertainties.

For the one-coupon design, doubling every measurement SD leaves rank unchanged and
increases each finite CRLB SD by 2; the Fisher log determinant falls from 27.62 under
half noise to 22.07 nominal and 16.52 under twice noise. The pressure-only and
residual-only cases retain their structural rank deficiencies or severe practical
conditioning at all three noise levels.

## Interpretation and limits

The Fisher and pairwise model-distance results are local to the central synthetic
scenario and its finite deterministic scenario checks. There are no probability
weights, Bayesian priors or expected-information-gain claims. The reported D-optimal
log determinant is shown only for full-rank designs in this four-parameter subspace.
It is not used to make rank-deficient designs appear informative.

These analyses do not identify separate equilibrium and Maxwell moduli, H_c, kmax,
temperature dependence, the Biot coefficient, anisotropic transport or the full
eight-value M2 parameter set. See results/m11/design_analysis.json for singular
values, explicit nullspace directions, local covariance matrices, parameter
correlations and all noise scenarios.
