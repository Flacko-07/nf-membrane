# M18 final report

## Milestone outcome

M18 turns M17.1 readiness work into a conditional, traceable five-coupon pilot protocol and an offline data/analysis framework. It does not contain experimental observations and it does not validate an existing model.

| Deliverable | Status |
|---|---|
| Baseline audit | COMPLETE |
| NF270 procurement investigation | COMPLETE as public-source review; purchase decision REQUIRES_EXTERNAL_ACTION |
| India lab/equipment feasibility | COMPLETE as feasibility review; actual access BLOCKED/unconfirmed |
| Five-coupon protocol | COMPLETE as proposed design |
| Acquisition schema and utilities | COMPLETE |
| First-principles analysis functions | COMPLETE; no parameter fit |
| Model mapping and acceptance gates | COMPLETE; experimental gates BLOCKED |
| Offline verification | COMPLETE, 13 tests passed |

## Verified public evidence

DuPont identifies NF270 NF Flatsheet part 366479 as a rolled TFC flat sheet with 557 m² roll area, shipped dry in protective packaging. Sterlitech publicly lists exact NF270 PA-TFC SKU YMNF2704060 in a one-pack 1016 × 1524 mm format. Current stock, shipping to India, pack contents/area, landed cost, duties, seller channel and lot documentation remain unverified. **It is not established that NF270 can currently be purchased in India.**

IIT Bombay documents external-user registration for FIB-SEM, with dry/high-vacuum sample requirements and explicit exclusion of wet samples. Bio-AFM and NIT Andhra Pradesh membrane crossflow capabilities have public pages, but project access, coupon fit, pressure rating and relevant sample modes remain unconfirmed. The pilot can begin only after a qualifying transport system, calibrated instruments and operator access are secured. **Equipment is not currently established as accessible to this project.**

## Implementation and verification

Created the schema 1.1 and isolated standard-library package for validation, explicit unit conversion, append-only JSONL ingestion, transport/uncertainty calculations, measured-thickness mechanics and coupon-level baselines. Offline fixtures are labelled synthetic; no data file of measurements was created. See [verification report](M18_VERIFICATION_REPORT.md).

Starting/final HEAD: `c9909cec098cbf60f539e133094cc024a5cc1a69`; branch `codex/rebuild-nf-membrane`. No commit or push. M2/M15/M16 source and historical output files remain unchanged. No real experimental measurements were acquired. M2 and M16 have not been experimentally validated.

## Remaining external actions and next milestone

Request written exact-SKU quotes, India shipment and lot/COA details from DuPont/Sterlitech; confirm customs details with a broker; obtain written lab/equipment access and full system pressure/calibration evidence; validate the protocol's hold/stabilization criterion; then receive and document a traceable lot. The next milestone should be **M19: first NF270 five-coupon acquisition**, and should start only after the procurement, equipment safety/calibration, sample identity and acceptance prerequisites pass. If those prerequisites cannot be met, document the blocker and do not represent a pilot as underway.
