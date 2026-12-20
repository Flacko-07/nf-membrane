# Research direction audit

**Audit baseline:** `aefc867922cc84ab7826b436b83f95737967a0bf` on `codex/rebuild-nf-membrane`; worktree was clean. This audit is documentary. No model, parameters, data, or historical results were changed.

## Executive assessment

The repository's best-supported central question is coherent: whether finite-strain, time-dependent and irreversible deformation of a TFC membrane support under pressure can predict a persistent loss in composite water permeance. The core mechanics and layered solver have substantial mathematical/numerical verification, and the repository is unusually explicit about source provenance and evidence classes. It does **not** have a uniquely identified commercial-membrane parameter set or independent validation of the complete mechanics-to-permeance prediction.

Scope drift is clearest in M15–M16: tensorial graph learning became a large synthetic research branch despite no validated image-derived graph or directional experimental permeability target. M17–M18 are more aligned because they address the critical data gap, but the project has invested in acquisition schemas and documentation before material, equipment, or facility access is secured. Keep both branches, but make them subordinate: freeze new GNN features and treat M18 as supporting infrastructure whose success is measured by enabling a real M19 experiment.

The largest scientific gap is a traceable, state-matched dataset that pairs pressure/time history, loaded and recovered mechanics, intact TFC permeance, and independent support/interface observables with uncertainty. Without it, reversible relaxation, irreversible support set, resistance redistribution and interface effects are confounded.

## Reconstructed original plan

The Git history available in this repository begins with the rebuild commit `c25ded5` (“Rebuild and verify NF_MEMBRANE research project”); earlier project history or a separate original proposal is not present in the tracked log. The earliest tracked narrative is [IMPLEMENTATION_LOG.md](IMPLEMENTATION_LOG.md), read with the original [README](../README.md), the later [final report](FINAL_RESEARCH_REPORT.md), and milestone matrix. The log records a hyperelastic foundation, then one Maxwell branch, irreversible compaction, and a two-layer mechanics/Darcy solver. Its stated next needs were refinement, literature calibration, resolving selective-layer transport, then possible 2D work. The README and final report consolidate the question around pressure-driven compaction, layered transport and evidence for those mechanisms.

| Original-plan item | Reconstruction from repository evidence | Confidence |
|---|---|---|
| Scientific hypothesis | Pressure loading/history deforms and compacts porous TFC support; time-dependent/recoverable and irreversible components may change transport and yield permeance history dependence. M4 says “hypothesis demonstrated” only for a synthetic numerical history contrast. Whether this exact statement was the initial hypothesis is **UNRESOLVED**. | Medium for research question; low for original wording |
| Constitutive requirements | Compressible finite-strain hyperelastic material point; add a recoverable one-arm multiplicative Maxwell branch; then an energy-driven, bounded irreversible compaction internal variable. Verify stress/energy consistency, objectivity, dissipation, bounds and solver limits. See [implementation log](IMPLEMENTATION_LOG.md), [equation audit](M9_EQUATION_AUDIT.md). | High for implemented staged requirements |
| Transport requirements | Couple through-thickness mechanics to Darcy/series resistance with scalar support porosity/permeability closure; keep membrane layers distinct. The original selective-layer constitutive transport specification and whether it was a fixed resistance or evolving law are **UNRESOLVED**. | Medium |
| Loading-history experiments | The earliest implementation log gives synthetic load/history demos, not an original physical protocol. Later M10/M11/M13 documents specify load/hold/unload/recovery and paired pressure design. Exact originally intended ramp, pressure range, dwell and recovery duration are **UNRESOLVED**. | Low for original experiment; high for later plan |
| Validation strategy | Early notes call for refinement and literature calibration/validation. The historical M9.8 calibration protocol proposed fitting separated support mechanics and forward transport; later audits corrected its state-mismatch and identifiability claims. Current accepted standard requires independent, state-matched held-out experimental validation. | Medium; it evolved materially |
| Exclusions | Current model/report explicitly exclude 3D pore resolution, directional permeability, selective-layer defects, interface connectivity, fouling/scaling and module concentration polarization. Original status of each exclusion is **UNRESOLVED**; they are now documented model limits, not proof of original scope. | Medium for current model; low for original intent |
| Intended deliverables | Verified core mechanics, layered solver, benchmarks/tests, literature comparison and eventual experimental validation are supported by the log and reports. Original publication/software deliverables, exact target membrane and target pressure conditions are **UNRESOLVED**. | Medium |

The early log uses M0–M5 sequencing, while later milestone records group the active framework as M2 and later work. This is a documentation/history difference, not grounds to backfill an undocumented original M2 specification.

## Current evidence maturity

The following categories are kept separate throughout this audit:

- **Computational verification:** Analytical identities, independent numerical comparisons, solver contracts, convergence checks and tests. These establish implementation consistency only.
- **Literature comparison:** A1 Davenport (commercial SW30-XLE), A2 (a distinct lab PA/PSf on Sepro PS20), Danalou (Veolia AD) and other cited systems. Values include direct study observations, derived quantities, digitized plots and source-limited records. Membrane/state identity and uncertainty differ; these do not automatically calibrate NF270 or validate M2.
- **Synthetic modelling:** M11 design scenarios, M15/M16 pore graphs and network labels, model training and image-independent graph interventions. These are not experimental membrane evidence.
- **Experimental validation:** No project-acquired M18/M19 measurements. No independent validation of the complete mechanics–transport model. The project itself records no independently validated A1 constitutive parameter set, no state-matched loaded support morphology plus intact-TFC permeance pair, and no real-image-derived validated pore-network predictor.

Published observations are useful mechanism constraints, but M12/M13 comparisons use distinct membranes and/or incomplete paired states. For example, M13's deterministic T0/T1 comparisons have no reported replicate count/uncertainty; T2 is deliberately not fit. Davenport A1 residual thickness is post-unloading while its permeance is measured under pressure. A2 is not transferable calibration for A1. See [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md), [M9 data audits](M9_13_A1_DATA_AUDIT.md), [M13 design](M13_TRANSPORT_DISCRIMINATION_AND_EXPERIMENTAL_DESIGN.md), and [M17.1 reconciliation](M17_1_NF270_DATA_RECONCILIATION.md).

## Scope drift and disposition

Priority is relative to answering the central mechanics–transport question: `P0` essential, `P1` necessary support, `P2` useful but deferrable, `P3` exploratory/outside current primary scope.

| Research activity | Original or added | Scientific relevance | Evidence maturity | Scope priority | Recommended action |
|---|---|---|---|---|---|
| M0–M2 finite-strain constitutive mechanics and scalar layered solver | Core original direction, though early numbering is grouped later | Directly models stress/deformation and support transport closure | Mathematically/numerically verified; membrane parameters not identified | P0 | Keep primary; do not add constitutive states before experiment discriminates them |
| M3 Maxwell relaxation and M4 irreversible compaction | Staged additions in earliest implementation log, aligned with pressure-history question | Separates recoverable response from residual set in principle | Verified computationally; synthetic demos only; physical contributions not identified | P0 | Keep as competing state mechanisms; require time-resolved loading and recovery data |
| M5 layered mechanics/Darcy coupling | Early planned continuation | Maps support mechanics into composite transport | Solver verified; scalar closures and resistance partition are assumptions | P0 | Keep primary; test against simple resistance nulls and paired measurements |
| M6–M8 protocol demos and convergence | Later support to solver credibility | Necessary to distinguish numerical error from modeled behavior | Synthetic/selected numerical benchmark; convergence limitations documented | P1 | Retain verification evidence; avoid presenting as physical confirmation |
| M9 source audit, competing literature mapping, identifiability, model correction | Added research maturation | Prevents overclaim and identifies measurable gaps | Literature/source evidence plus computational audits; not independent validation | P1 | Keep as the scientific guardrail; preserve corrections to early calibration claims |
| M10 identifiability and mechanical/transport discrimination | Added supporting analysis | Helps choose measurements and avoid unidentifiable fits | Combination of literature point comparisons and synthetic Fisher/scenario results | P1 | Retain and use to preregister M19; update with measured noise only after calibration |
| M11 forward observation model and design | Added, directly serves experiment planning | Maps candidate observables to primary model predictions | Computational, synthetic noise/design assumptions | P1 | Keep as design support; replace assumed instrument noise with calibration data |
| M12–M13 external literature comparison and transport resistance tests | Added evidence audit/model discrimination | Constrains simple alternatives and prevents unsupported interface fits | Literature-derived; incomplete uncertainty and state matches | P1 | Keep bounded comparisons; do not pool membranes or call these M2 validation |
| M14 release/reproducibility | Added research-software discipline | Supports reproducibility rather than physics directly | Command-level regeneration and checks | P1 | Keep as maintenance/release practice; do not rerun if it rewrites historical outputs unnecessarily |
| M15 synthetic pore networks and GNN | Major added extension | Could eventually connect 3D morphology to anisotropic support transport | Synthetic graph/Poiseuille labels; limited parent/split, shift sensitivity; no real-image ground truth | P3 | Preserve in repository, label exploratory, freeze expansion; reopen only after representative images and independent directional targets |
| M16 tensorial generalisation and continuum coupling | Added extension to M15 | Mathematical tensor conventions may inform later work | Synthetic study/interface probes; no experimental tensor labels and no validated M2 coupling | P3 | Preserve as exploratory; no use as evidence for primary model |
| M17/M17.1 data search, NF270 reconciliation, schema and image audit | Added experimental-readiness work | Necessary provenance and acquisition planning | Public/literature and supplied raw-file audits; no new experiments; some provenance unresolved | P1 | Keep as data governance; experimental conclusions remain blocked |
| M18 procurement/facility review, five-coupon design and acquisition framework | Added practical experimental infrastructure | Directly enables primary validation if material and apparatus become accessible | Public listings and proposed software/protocol; no purchase, booking or experiment | P1 | Keep small and frozen; next effort should secure access and acquire data, not build more infrastructure |

M15 is disproportionate in code/results relative to the lack of real morphology/transport labels; M18 is proportionate only as a bridge to M19 and must not become a substitute for acquiring measurements. Neither should be deleted or silently promoted into the primary evidence chain.

## Scientific gaps that block the central answer

1. **State-matched mechanics and transport:** No same coupon/state record links loading, loaded thickness/deformation, intact-TFC permeance, unloading and recovery.
2. **Mechanism separation:** No sufficiently long recovery/time series and independent deformation observation separates a slow reversible Maxwell response from irreversible set.
3. **Resistance partition:** No matched support-only hydraulic resistance and intact composite data with state and chemistry aligned; support removal itself may alter interfaces.
4. **Selective layer/interface:** No independent layer-resolved deformation or validated interface accessibility measured alongside transport.
5. **Identification and prediction:** No independently validated A1 parameter set; literature studies do not close this gap due to different systems, pressure states, inferred quantities and missing covariance.
6. **M16 readiness:** No real-image-derived validated support graph and no independent directional hydraulic permeability tensor target.
7. **Acquisition prerequisites:** NF270 lot, India delivery, qualifying assembled cell, calibration and facility access are unconfirmed in M18.

The project should now stop expanding the model hierarchy and resolve the experimental prerequisites. The next defensible scientific outcome may be an inconclusive mechanism result; M19 must permit that outcome rather than forcing calibration of M2.
