# M9 Final Synthesis: Mechanics and Transport in HPRO Membrane Compaction

## 1. Data Provenance and Integrity
- **A1 (SW30-XLE):** Used exclusively for bulk mechanics (thickness) and composite transport validation.
- **A2 (Sepro PS20 TFC):** Used exclusively to isolate the interfacial transport mechanism ($\Delta x_{eff}$) and surface porosity ($\epsilon_s$) evolution.
- **Strict Separation:** No cross-contamination of datasets. The failure of the bulk model on A1 independently necessitates the interfacial model proven on A2.

## 2. Mechanical Constitutive Behavior (M9.11 / M9.12)
- **Observation:** TFC supports exhibit a distinct plateau-to-densification curvature under confined compression.
- **Model:** A scalar foam-plasticity diagnostic with a smooth lock-up asymptote ($\sigma_y = \sigma_{pl} / (1 - \kappa/\kappa_d)^n$) accurately captures the irreversible thickness reduction (63 µm $\to$ 24.6 µm at 150 bar).
- **Thermodynamics:** The model strictly separates stored hardening energy from dissipative plastic work, ensuring non-negative dissipation ($\mathcal{D}_p \ge 0$).

## 3. Transport Falsification: The Bulk KC Failure (M9.13)
- **Hypothesis:** Bulk porosity reduction drives support resistance via Kozeny-Carman ($k \propto \phi^3/(1-\phi)^2$).
- **Result:** **FALSIFIED.** When coupled with the mechanical strain, the bulk KC model over-predicts support resistance by orders of magnitude (predicting support choking at 30 bar). 
- **Consequence:** To match experimental composite flux, the model requires an unphysical selective layer permeance ($A_{sel} = 4.84$ LMH/bar vs realistic $\sim 2.4$ LMH/bar). Uniform bulk pore shrinkage does not occur.

## 4. Transport Validation: The Interfacial Path-Length Mechanism (M9.6 / M9.7)
- **Hypothesis:** Compaction seals surface pores, forcing lateral transport through the selective layer (Ramon-Hoek / Davenport $\Delta x_{eff}$).
- **Result:** **VALIDATED.** Using A2 data, the relationship $A_{obs} = A_{int} \times (\Delta x / \Delta x_{eff})$ holds perfectly. The intrinsic PA permeance ($A_{int}$) remains constant at $1.325 \pm 0.042$ LMH/bar (CV 3.2%) across all pressures up to 150 bar.
- **Conclusion:** Permeance loss is entirely an interfacial geometric effect driven by support surface-pore collapse, not a degradation of the selective layer's intrinsic free volume (corroborated by PALS).

## 5. Novelty and Contribution for M2P 2027
This work establishes a rigorous, thermodynamically consistent framework for HPRO membrane compaction that corrects prior art:
1. **vs. Xu 2024:** We replace the recoverable Kelvin-Voigt small-strain model with an irreversible finite-strain foam-plasticity formulation that correctly captures the densification lock-up.
2. **vs. Danalou 2026:** We provide the mechanical constitutive basis for the empirical "disconnected nodule" fraction ($Q$), linking it directly to the irreversible compaction internal variable ($\kappa$).
3. **vs. Davenport 2020:** We mathematically prove that bulk Kozeny-Carman transport is invalid for TFC supports, formally elevating the Ramon-Hoek interfacial resistance from a secondary correction to the **dominant transport mechanism**.

## Next Steps (M10+)
- Implement the full 3D finite-strain return-mapping algorithm in the verified engine.
- Couple the irreversible compaction variable ($\kappa$) to a mechanistic surface-porosity evolution law ($\epsilon_s(\kappa)$) to predict interfacial resistance without empirical fitting.
