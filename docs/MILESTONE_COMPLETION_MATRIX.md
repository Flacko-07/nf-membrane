# NF Membrane milestone completion matrix (M0–M12)

Status here distinguishes a milestone's implemented/verified objective from the overall research question. The early foundation records group M0–M2 rather than naming every original task separately; the table does not invent missing sub-milestone requirements.

| Milestone | Auditable objective/result | Status | Remaining limitation |
|---|---|---|---|
| M0 | Project foundation, hyperelastic material point, membrane base and analytical elastic benchmark. | Complete; foundational objectivity, derivatives and reference-state checks recorded. | Synthetic elastic parameters; no membrane-specific calibration. |
| M1 | Initial membrane-base closures and layered resistance protocols. | Complete as recorded in `docs/VERIFICATION_REPORT.md` (6/6 base checks). | Closure is scalar/isotropic and not validated against loaded A1 morphology. |
| M2 | Active finite-strain constitutive framework and layered mechanics/transport assembly. | Complete as the protected current engine; equation and numerical audit passed. | A1 parameter set and stress mapping not identified. |
| M3 | One-arm multiplicative Maxwell viscoelastic branch. | Complete; analytical relaxation, objectivity, dissipation and tangent checks recorded. | No A1 time-resolved data separate slow recovery from permanent set. |
| M4 | Irreversible scalar compaction state with energy-derived driving force. | Complete; bounds, dissipation, loading and unloading checks recorded. | Isotropic scalar law; material parameters not experimentally identified. |
| M5 | Coupled two-layer mechanics/Darcy solver with history-consistent stepping. | Complete; solver regression and refinement checks recorded. | Selective-layer Darcy idealization and unmeasured support closure. |
| M6 | Full membrane protocol benchmark / history demonstration. | Complete as a synthetic numerical demonstration. | Not experimental validation. |
| M7 | The current repository contains no separate M7 specification or change ledger. | Historical status not independently reconstructable from tracked milestone documents. | Do not infer a completion claim; locate original directive if milestone-specific review is needed. |
| M8 | Time and cell convergence study. | Complete for recorded user-host study; first-/second-order trends documented. | Peak local compaction is boundary-cell-sampling sensitive; benchmark material inputs are synthetic. |
| M9 | Data/source audit, equation checks, identifiability/falsification work, quarantine of rejected foam implementation. | Complete with historical corrections retained. | Davenport SI absent; A1 coupled transport and several transfer assumptions remain unresolved. |
| M10 | Model discrimination, A2 LOO transport comparison, synthetic identifiability and solver optimization. | Complete; tests and reproduction records retained. | A2 is within-series evidence; A1 and full eight-parameter model remain unidentifiable. |
| M11 | Actual-solver load/hold/unload/recovery observation operators and synthetic experimental design/Fisher analysis. | Complete as computational design; CI and historical reproduction records retained. | Model separation and Fisher ranks rely on synthetic scenarios/noise assumptions, not measured instrument uncertainties. |
| M12 | Independent literature inventory and Danalou held-out bulk-support resistance check. | Complete at mechanism-evidence level; pushed as `44516fd`. | Studies are different membranes/states; T1 misses held-out permeance; Q remains fitted; no A1 validation. |
| M13 | Competing T0/T1 transport scoring, T2 identifiability gate, paired experiment design and quality gates. | Local computational/documentation scope complete; all 15 CI-equivalent commands pass on Windows Python 3.14.5 / NumPy 2.4.4. GitHub Actions is pending push. | Scientific T2/A1 validation remains blocked by missing paired data; M13 does not claim that external experiment has been performed. |

## Overall readiness

The supported result is **B: computationally complete for the implemented and auditable analyses, with experimental validation still required**. The current M13 work adds a reproducible held-out T0/T1 comparison; it does not make the scientific project category A. Publication of a research software/evidence package is possible after the documented automated gates pass and the outstanding source limitations are visible. A claim of completed independent validation requires new state-matched experiments.
