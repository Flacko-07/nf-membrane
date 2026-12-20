# M17.1 NF270 Data Reconciliation

## Scope and preserved baseline

Audit baseline was branch `codex/rebuild-nf-membrane`, HEAD `88003a9b57176d32d56a92d418c7e4288d600420`, with a clean worktree tracking `origin/codex/rebuild-nf-membrane`. The four original Zenodo files remain byte-for-byte unchanged; their MD5 and SHA-256 are recorded in `research_data/m17_1/metadata/raw_file_audit.csv` and match the M17 download manifest.

This reconciliation distinguishes the exact product, experimental state and quantity rather than treating every NF270-labelled row as one experiment. The linked files contain no coupon or lot identifiers. M17's harmonized transport CSV was not amended with disputed workbook rows.

## NF270 source reconciliation

| Source | Evidence audited | Exact scope and units | Assessment |
|---|---|---|---|
| S01, Avidar et al. 2026, DOI [10.1016/j.seppur.2026.138301](https://doi.org/10.1016/j.seppur.2026.138301) | Full article methods and pressure-series sections/Fig. 3 | Commercial NF270 flat sheet, aqueous crossflow, overnight 40 bar compaction, 5–40 bar cycle; 25°C, pH 7; DI-water transport and separate NF salt tests; flux-derived water permeability is reported as m s⁻¹ bar⁻¹, salt permeability as m/s | Direct source measurements and reported before/after transport loss. The roughly 43% result is an irreversible water-permeability loss after cycle, not measured strain. Independent coupon n was not established in the inspected text; raw data are available on request and were not requested. |
| S02, Ding et al. 2024, DOI [10.1021/acs.est.4c05865](https://doi.org/10.1021/acs.est.4c05865) | Methods and Figs. 2, 4, 6, 7; licensed SI | Named NF270 commercial TFC composite. Dry clamp/impedance compression and cryo-snap SEM; thickness values in µm, pressure in psi, 25°C. Water feed is absent because this is dry mechanics. | Direct dry whole-composite and SEM evidence, with some derived residual compaction. Six image locations per sample are stated; independent n for displayed SEM images is not. Not a wet layer constitutive calibration. |
| S05/S06, Ritt et al. 2020, DOI [10.1073/pnas.2008421117](https://doi.org/10.1073/pnas.2008421117) / [Zenodo 3974975](https://zenodo.org/records/3974975) | Fig. 5 text, workbook metadata/sheets/formulas, source bundle file list | Paper says salt rejection in Fig. 5B–C for 2 and 20 mM NaCl was measured at constant water flux 10 L m⁻² h⁻¹. Workbook has a visible `NF270` tab with pH, rejection, ΔP, Δπ and Jw, and a separate visible `Sheet2` with 2 mM NaCl and mixed NF270/lab-made PIP rows. | Scope is only partially mapped; see discrepancy below. Do not reuse high-flux workbook rows as Fig. 5 observations. |
| S07, official [NF270-440 PDS](https://www.dupont.com/content/dam/water/amer/us/en/water/public/documents/en/NF-FilmTec-NF270-440-PDS-45-D02827-en.pdf) | Typical Properties | NF270-440 spiral-wound element, 41 m² active area; 13,750 US gal/day typical flow at 2,000 mg/L MgSO₄, 70 psi/4.8 bar, 25°C, 15% recovery. | Manufacturer-reported element performance only. Not flat-sheet coupon flux, permeability, or independent validation. |
| S09, Yang et al. 2026, DOI [10.1021/acs.est.6c05116](https://doi.org/10.1021/acs.est.6c05116) | Public SI Text S1–S7, tables and figures; main article was purchase-restricted | SI describes NF270 support-layer validation at operating pressures 20–60 bar and reports plotted support thickness/porosity/permeance-related results. Test pH and exact coupon counts were not recoverable from the SI passages audited. | Procedures and plots are product relevant, but no numerical plots were digitized. Abstract-level claims remain abstract-level. |

## Workbook discrepancy

The preserved `Permselectivity of NF270.xlsx` was opened with formulas visible. It has two visible sheets:

| Sheet | Contents observed | Why it does not establish Fig. 5 identity |
|---|---|---|
| `NF270` (43×31; 172 formula cells) | Header columns include `Membrane`, pH, `Ro`, `ΔP (bar)`, `Δπ (bar)`, `Jw (LMH)`, and calculated transport columns. Labels include `NF270 - 2 mM` and `NF270 - 20 mM`; ΔP is 10.3425 bar in the populated blocks, Δπ is 0.01/0.1 bar, and populated Jw entries span 109.9–170.3 LMH. There are blank Jw cells. | The workbook gives no figure-panel or run identifier, coupon/lot ID, flux-control mode, temperature, crossflow, or explicit text saying these rows generated Fig. 5B/C. Its fluxes do not equal the 10 LMH stated for those rejection panels. |
| `Sheet2` (20×23; 101 formula cells) | Begins with `2 mM NaCl`, has grouped blank, NF270 and 1L/2L/5L PIP rejection data and calculations. Pressure values vary; this sheet has no Jw field. | It cannot confirm actual flux or the constant-flux control for any row. It mixes commercial NF270 and separately fabricated PIP membranes. |

The separate `NF Membrane Pore Size - NF270.xls` has five visible sheets: `1.TOC Calculation`, `2.Rejection`, `3.Polarisation`, `4.NF-tracer`, and `MWCO - NF270`. These contain calculations, rejection and transport-polarization values, tracer/MWCO analysis, and in places mixed NF270 and lab-made PIP/blank observations. They do not supply a specimen key or a direct workbook-to-Fig. 5 map. The legacy XLS formulas cannot be audited with the installed BIFF reader; cached numeric content and sheet dimensions were inventoried, and no values were promoted to the canonical M17 measurements.

The paper's 10 LMH statement is explicitly attached to its Fig. 5B–C salt-rejection panels. The workbook's high Jw block is therefore not a valid transcription of those stated Fig. 5 conditions. The available files do not identify what exact experiment, membrane coupon, pressure-control mode, or other figure those high-flux rows belong to. This is **PARTIALLY_RESOLVED**: the paper condition is verified and the workbook block is separated from it, but the workbook block's source experiment remains unknown. Confidence is high for sheet contents and paper Fig. 5 text, medium for treating them as separate experiments, and low for any proposed figure identity. No disputed values enter the M17 canonical transport CSV.

## Product and measurement distinctions

- NF270 in S01/S02 is commercial flat sheet. NF270-440 in S07 is an element. The M17 manufacturer flow cannot be converted into a coupon water permeance from area-average flow alone without the full module and operating-state interpretation.
- Flux `Jw` is volume per area per time (e.g. LMH). Permeance `A` is flux divided by net pressure (e.g. LMH/bar). Thickness-normalized water permeability is a distinct quantity; Ritt et al. define an active-layer coefficient after normalizing permeance by selective-layer thickness. Salt rejection is a dimensionless fraction/percent. Salt permeability `B` has its own flux/concentration-difference definition and units.
- No workbook value is converted to intrinsic material permeability. No pressure history, temperature, or sample count is backfilled where absent.

## Outstanding questions

1. Which manuscript figure, run and measurement objective correspond to the `NF270` sheet's 2/20 mM and 110–170 LMH rows?
2. Are rows within each pH block technical repeats of a single coupon, independent coupons, or repeat readings? No IDs answer this.
3. Which row(s) in `Sheet2` generated paper Fig. 5B? Does its constant-flux control appear in another source file?
4. Are reported pH, feed salt concentrations, flow and pressure in the workbook actual experiment conditions or model inputs/derived values?

Resolving these questions requires an unambiguous paper supplement/cell-key mapping or author-provided metadata. No authors were contacted. Until resolved, retain original workbooks but do not harmonize the disputed observations.
