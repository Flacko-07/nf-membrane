# M9.8 Calibration Protocol

## Core Principle
Calibrate ONLY parameters that are structurally identifiable from the available experimental data. 
Do not fit parameters that are collinear, unidentifiable from steady-state data, or reliant on 
methodologically flawed observables (e.g., using SEM surface porosity as bulk porosity).

## Phase 1: Support Layer Mechanics (Equilibrium & Compaction)
**Observable**: Support thickness vs. compaction pressure.
- Davenport: 63 µm (pristine) -> 26 µm (150 bar).
- Danalou: Fig S12 (thickness decline).
**Model**: Confined finite-strain compression + irreversible compaction.
- $P_{33} = M_{conf}(\lambda - 1/\lambda)$ where $M_{conf} = \mu_{eq} + \Lambda_{eq}/2$.
- $\dot{\kappa} = (1 - \kappa/\kappa_{max}) \langle A_\kappa \rangle_+ / \eta_\kappa$.
**Parameters**:
- `M_conf`: **CALIBRATE**. (Note: $\mu_{eq}$ and $\Lambda_{eq}$ are perfectly collinear in confined compression; only their combination $M_{conf}$ is identifiable. We will fix Poisson's ratio $\nu$ from literature to separate them if 3D modeling is required later).
- `kappa_max`: **CALIBRATE**. Bounded by the maximum observed thickness reduction (e.g., $\lambda_{min} = 26/63 = 0.413$).
- `H_c`: **CALIBRATE**. Controls the hardening/shape of the compaction curve.
- `eta_k`: **FIX/BOUND**. Davenport and Wu show compaction is nearly instantaneous (<1 hr). $\eta_\kappa$ is weakly identifiable. We will set it to a small value (fast relaxation) and treat the response as rate-independent plasticity for steady-state validation.

## Phase 2: Viscoelasticity (Time-Dependent Response)
**Observable**: Flux decline vs. time (Xu 2024 Fig 3).
**Model**: Maxwell arm (recoverable).
**Parameters**:
- `mu_neq`, `eta_D`: **FIX FROM LITERATURE**. Do not calibrate against Davenport/Danalou, as they only report steady-state (1 hr+) endpoints. Use Xu 2024 fitted values ($D_{kv}$, $\tau_0$) for SW-30/NF-90 as prior bounds.

## Phase 3: Transport (Composite Membrane)
**Observable**: TFC water permeance vs. pressure.
- Davenport: 2.0 LMH/bar (70 bar) -> 1.3 LMH/bar (150 bar).
- Danalou: 2.44 -> 0.96 LMH/bar.
**Model**: Series resistance $1/A_{TFC} = 1/A_{PA} + 1/A_{Support}$.
**Crucial Decision**: We DO NOT use Kozeny-Carman with $\epsilon_s$ for the support, due to the 
monotonicity violation proven in M9.7. Instead, we use the **Danalou Interfacial Model (Model 4)** 
or **Davenport Effective Thickness (Model 2)** as the transport forward model.
**Parameters**:
- `P_PA` (Intrinsic PA permeability): **FIX**. Use Danalou's calibrated value ($4.37 \times 10^{-20}$ m²/s/Pa).
- Support Transport: Use the empirical $A_{Support,SC}$ curve from Danalou Table S3, or the $\Delta x_{eff}$ formulation from Davenport Table 1. **DO NOT FIT** a new $k(\phi)$ exponent.

## Validation Strategy (M9.10)
1. Calibrate Phase 1 (Mechanics) against Davenport thickness data.
2. Predict TFC permeance using the calibrated mechanics + Phase 3 transport model.
3. Compare predicted TFC permeance against Davenport Fig 1B / Danalou Table S3.
4. If the prediction matches without tuning transport parameters, the hypothesis 
   ("support compaction drives TFC permeance loss via interfacial/effective-thickness mechanisms") 
   is validated.

## Unidentifiable / Out of Scope
- Selective layer deformation: PALS (Davenport) proves it doesn't compact irreversibly. Model assumes rigid PA.
- Lateral strain: 1D confined model assumes zero lateral strain. Hollow fiber (Cai 2026) is a different geometry and will be used only for qualitative transferability comparison, not direct calibration.
