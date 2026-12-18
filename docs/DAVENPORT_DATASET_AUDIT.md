# DAVENPORT_DATASET_AUDIT.md — M9.3 (primary quantitative source)
DOI 10.1016/j.memsci.2020.118268. Open manuscript: https://par.nsf.gov/servlets/purl/10167258
Two DISTINCT datasets must never be merged.

## A1 — Commercial SW30-XLE (Fig 1A,B,C-G; SI S2,S3)
Conditions: DI water (osmotic=0 => TMP=hydraulic), 25 C, crossflow 0.33 m/s, ramp 10 bar/s,
1 h hold, n>=3 (Fig 1 error bars = SD). Pressures 30/70/110/150 bar.
Prose-confirmed (davenport2020_sw30_fig1b.csv):
- steady composite permeance 2.0 LMH/bar @70 bar; 1.3 @150 bar (Fig 1B, Abstract).
- support cross-section thickness 63 um pristine -> 26 um @150 bar (Sec 3.1.2).
PENDING digitisation (NO values invented): Fig 1A permeability-vs-time; Fig 1B intermediate
30/70/110 bar permeance & thickness; Fig S2 12-h series; Fig S3 recovery.
Earlier automated extractor tables (0-60 min series; "60/65 bar"; 24 um / 1.13 @150) were
REJECTED as inconsistent with the prose.

## A2 — Laboratory PA/PSf TFC on Sepro PS20 (Table 1) [transcribed, user-provided]
davenport2020_table1_sepro_tfc.csv. Classification (NOT all direct):
- surface_porosity: DERIVED from measured PSD (liquid-liquid porosimetry, Eq 3).
- pore_radius_mode: DERIVED (most abundant radius of measured PSD).
- effective_selective_thickness: DERIVED/calculated.
- observed_TFC_permeance: DIRECT measurement.
- intrinsic_TFC_permeance: CALCULATED (not independently measured).
Values (bar | eps% | r nm | deff nm | obs | intr, +/-SD):
Pristine 60.9/3.5, 6.5/0.9, 51.5/0.1, NA, NA
30: 66.0/14.7, 6.2/1.4, 51.4/1.3, 1.26/0.10, 1.30/0.03
70: 11.6/3.8, 6.1/0.5, 64.7/2.4, 0.99/0.03, 1.28/0.05
110: 4.6/2.8, 5.6/0.4, 78.9/9.9, 0.87/0.05, 1.37/0.17
150: 2.2/0.8, 5.8/0.7, 93.5/8.6, 0.72/0.02, 1.35/0.12
ANOMALY PRESERVED: 30-bar surface porosity 66.0% EXCEEDS pristine 60.9% (SD 14.7). Not smoothed.
Sample count: read from Table 1 caption (verify against archived PDF).
KEY MECHANISM: observed permeance falls 1.26->0.72 while intrinsic ~constant 1.30->1.35 and
effective selective thickness rises 51.5->93.5 nm => loss via effective transport path /
surface porosity, NOT intrinsic selective degradation. Basis for any later A_eff law.

## A3 — Support hydraulic transport (Fig 5) [PENDING]
Support compacted beneath an UPSIDE-DOWN SW30 at 30/70/110/150 bar (1 h); SW30 removed;
support permeability measured SEPARATELY at 10 bar. NOT in-situ under 30-150 bar.
Schema created; values pending digitisation.

## A4 — Support PSD (Fig 6) [PENDING]
Surface vs bulk porosity kept separate. Method limit: pores with radius < 5.3 nm NOT
measurable by the described liquid-liquid porosimetry. Schema created; values pending.

## Status
Table 1 transcribed (table criterion MET). A1/A3/A4 figure data BLOCKED pending PDF archiving
+ reproducible digitisation (benchmarks/digitize_figure.py). SI not retrieved.
