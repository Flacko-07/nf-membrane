# GNN membrane-discovery reference audit

## Scope and identity

Read-only audit of [Flacko-07/gnn-enchanced-membrance-discovery](https://github.com/Flacko-07/gnn-enchanced-membrance-discovery)
at commit `4916d24577546fec8864055d1f34150d82f89d5d` (local audit checkout at
`C:\Users\Naval Singh\.codex\worktrees\nf_membrane\gnn_reference`). The repository
describes a six-gas polymer-membrane permeability workflow for N2, CO2, CH4, O2, He
and H2. This is a gas-separation problem. It is not an aqueous nanofiltration data
source or a validated aqueous NF model. The repository carries AGPL-3.0 and a separate
commercial-license notice; no code was copied into NF-Membrane.

The reference combines RDKit/PyTorch-Geometric molecular graphs, pretraining, a
TensorFlow dense physics-informed model, XGBoost, fusion and ensemble prediction. It is
not evidence that these components improve held-out scientific prediction: the README
does not present a reproducible evaluation protocol or results table, and the inspected
tree has no dedicated tests directory.

## Findings from source inspection

| Area | Observed implementation | Scientific / data consequence |
|---|---|---|
| Graph chemistry (`graphs/molecular.py`, `utils/parsing.py`) | Ten scalar atom features include raw atomic number and `GetHybridization().real`; bond features are bond order only. Failed graphs can fall back to methane or a one-node zero-feature graph. Flexible sanitization can return an unsanitized molecule. | Fallback rows can represent a different molecule than the source record; graph semantics and chemistry coverage are unclear. Ordinal enum values and sparse bond features need a documented, tested representation. |
| Parsing (`data/processor.py`, `graphs/molecular.py`) | Invalid or missing SMILES can be replaced with methane while the original record remains in the processed sequence. | Can create mislabeled synthetic examples and inflate apparent sample count. Must reject or quarantine invalid records with row ID and reason; never substitute a molecule silently. |
| Targets (`data/processor.py`) | Non-numeric gas targets are coerced and missing values are filled with zero in the raw target matrix. | Missing, below-detection, and true zero are conflated unless another mask is preserved. This biases log-space targets and selectivity. Retain censoring/missingness separately. |
| Split (`data/processor.py:create_dataloaders`) | `np.random.permutation` row split; no seed or grouping in the method. | Reproducibility is weak, and repeated polymers/records may land across splits. A chemistry model needs grouped splits by polymer identity and preferably a leave-chemistry-family-out test. Scaffold split alone is not a substitute for polymer-level grouping. |
| Loss (`training/losses.py`) | Ranking loss samples random row subsets; applies `sigmoid(10 * raw difference)` to the unstandardized target; pairwise comparisons are symmetric and ties receive probability 0.5. Selectivity loss uses positive-target ratios. | Ranking scale is unit-dependent and stochastic; tie handling and duplicated pair weighting are unspecified. Masking is needed for detection limits and missing values. No calibration evidence for loss weights was found. |
| Physics (`models/neural.py`, `physics/model.py`) | Hand-set gas correction factors for solubility/free volume/condensability/quadrupole, default polymer parameters, gas-ratio rules and output clipping; code comments say physics weight was reduced to `0.01`. | These are heuristics and priors, not a derived membrane transport observation model. Post-hoc clipping/ratio edits can improve plausibility while worsening calibration or error and should not be counted as validation. |
| Validation (`models/validation.py`) | Replaces nonfinite values, clips to fixed Barrer ranges, smooths outliers, then forces CO2 >= 1.5 N2 and He >= 0.5 H2. | Returned predictions are modified after inference. Metrics computed on these values do not independently validate the underlying model; report raw and constrained results separately, with constraints justified by domain and conditions. |
| Model/stack | `main.py`, `data/processor.py`, `physics/model.py`, `models/neural.py`, and fusion/ensemble modules are very large; imports mix Torch, TensorFlow, RDKit and PyG. Requirements pin an older, mixed stack. | Hard to reproduce and isolate data/physics/model effects. Needs modular pipeline, pinned environment lock, seeds, saved split IDs, ablations, and an end-to-end smoke test. |

## Transferable lessons and boundaries

Potentially useful ideas, after independent implementation and validation, are explicit
chemistry records, pretrained molecular representations, multimodal metadata, and
uncertainty-aware ensembles. For aqueous NF, the targets and covariates must instead
include water permeance and solute rejection under recorded feed composition, pH,
ionic strength, temperature, pressure, recovery, membrane fabrication and support
structure. Gas permeability/selectivity heuristics do not transfer directly.

The NF-Membrane project currently has no curated polymer-SMILES-to-aqueous-performance
dataset and no evidence-based mapping from molecular structure to morphology,
constitutive parameters, or aqueous transport. The appropriate next artifact is a
versioned data contract and dataset audit, not a trained GNN or imported gas heuristics.

## Prioritized repair requirements for the reference

1. Preserve immutable raw rows and stable sample IDs; strict parse failures are
   quarantined with reasons and never converted to methane/empty graphs.
2. Keep observed, missing, censored and true-zero labels distinct; use unit-aware
   target transforms and masks.
3. Split by polymer/sample identity with a fixed seed, publish split IDs, and reserve
   a chemistry-family or time-based external test set.
4. Evaluate raw predictions before any clipping; report constrained predictions as a
   separate post-processing ablation.
5. Add ablations for graph, metadata, each physics term, and each ensemble member;
   compare against simple unit-aware baselines and report uncertainty/calibration.
6. Add small end-to-end tests for data parsing, label masks, split disjointness,
   unit conversion and prediction serialization; pin a reproducible supported stack.

This is a source-code audit of the pinned public snapshot. It is not a reproduction of
training: required datasets, checkpoints, preprocessing artifacts and measured model
outputs were not established by the README/source inspection. No external push or
publication was made.
