# Research scope changelog

This is a direction record, not an edit to prior milestone reports. Earlier claims and evidence remain in their original documents with their original qualifications.

## Reconstructed starting scope

The earliest tracked history available is the repository rebuild commit and [IMPLEMENTATION_LOG.md](IMPLEMENTATION_LOG.md), rather than an original proposal. That log documents a sequence: hyperelastic foundation and membrane base, recoverable multiplicative Maxwell response, energy-driven irreversible compaction, and coupled two-layer mechanics/Darcy solver. Its next actions were refinement, literature calibration, a resolved selective-layer transport model and possible 2D work. The current core question in the [README](../README.md) and [final report](FINAL_RESEARCH_REPORT.md) is pressure-driven finite-strain, viscoelastic and irreversible support compaction and its connection to composite permeance. Original exact hypothesis wording, test membrane, pressure programme and final publication/software deliverable remain unresolved.

## Major expansions and decisions

| Expansion | Scientific reason it was added | Consequence / evidence limit | Reset decision |
|---|---|---|---|
| Refinement and solver-verification studies (M6–M8) | Establish numerical behavior before interpreting mechanics | Demonstrates selected numerical properties, not membrane behavior; peak local state remains more grid-sensitive than integrated permeance | Retain as supporting verification; do not use synthetic convergence as physics evidence |
| M9–M14 provenance, literature audits, model discrimination, identifiability and design | Correct state mismatch, compare alternatives and identify missing experiments | Important guardrail, but literature points span distinct membranes/states; some design/identifiability results use synthetic noise | Keep as P1; prioritize measurements over repeated reanalysis of the same incomplete sources |
| M15 synthetic pore-network/GNN and M16 tensorial extension | Explore a future morphology-to-directional-transport route | Large implementation and synthetic dataset, no real-image-derived validated graph or independent hydraulic tensor; shift limits are documented | Preserve unchanged as P3; freeze feature work and make no primary validation claim |
| M17/M17.1 external evidence ingestion, NF270 audit and schema | Establish a route from theory to a traceable commercial TFC experiment | Public/literature/raw-file audits only; several source mappings and access points remain unresolved; no new measurements | Keep as P1 data governance and acquisition preparation |
| M18 procurement/facility research and acquisition utilities | Make the first coupon experiment reproducible and auditable | Exact listings found but India procurement/access unconfirmed; software tests use synthetic fixtures; no measurements | Keep the minimal framework, then shift effort to procurement/access and real acquisition; do not equate infrastructure with scientific progress |

## Earlier calibration claims and corrections

The historical [M9.8 calibration protocol](CALIBRATION_PROTOCOL.md) proposed calibrating support mechanics and forwarding transport, fixing selected values from literature, and called a match “validated.” Later M9/M10/M13/final reports qualified or corrected that strategy: A1 support thickness is residual while permeance is loaded; key parameters and transport partitions are not identifiable from the available records; some same-study values are derived; A2 and Danalou are not A1/NF270; and a match to those sources is not independent experimental validation. The reset follows the later evidence audits and does not erase or rewrite the earlier protocol.

## Decisions made in this reset

1. Keep M2 mechanics, viscoelasticity, irreversible compaction, layered transport and pressure history as the primary P0 research line.
2. Keep identifiability, uncertainty, experimental design, literature discrimination and provenance as P1 support.
3. Preserve M15/M16 as P3 exploratory synthetic research; do not delete, rewrite, or promote it to experimental evidence.
4. Keep M18 as a bridge only. New M18 software features stop unless a concrete acquisition need arises.
5. Define M19 as a gated five-coupon pilot followed by a separately powered confirmatory study. Five coupons are not presumed to yield adequate power.
6. Make non-identifiability and blocked access acceptable outcomes. Do not fit an unidentifiable model to force a milestone conclusion.
7. Separate numerical verification, literature comparison, synthetic modelling and experimental validation in every report.

## Files changed in this reset

Only the following four new documentation files are authorized and created by this direction reset:

- [RESEARCH_DIRECTION_AUDIT.md](RESEARCH_DIRECTION_AUDIT.md)
- [REVISED_RESEARCH_ROADMAP.md](REVISED_RESEARCH_ROADMAP.md)
- [M19_EXPERIMENTAL_VALIDATION_PLAN.md](M19_EXPERIMENTAL_VALIDATION_PLAN.md)
- [RESEARCH_SCOPE_CHANGELOG.md](RESEARCH_SCOPE_CHANGELOG.md)

No existing document, source code, model parameter, dataset, result, or repository history was modified.
