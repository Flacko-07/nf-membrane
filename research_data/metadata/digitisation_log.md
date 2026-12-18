# Digitization and transcription log

Status refreshed 2026-12-18. This log supersedes the earlier M9.3 note that incorrectly
said no figures had been digitized.

## A1 commercial SW30-XLE, Davenport Fig. 1B

- Blue support thickness series: manual marker-centre and error-cap digitization from
  the 400-dpi rendered author-manuscript PDF, PDF page 5. Axis calibration uses the
  right-axis ticks 0, 20, 40, 60 and 80 um with a linear least-squares fit. Figure error
  bars are reported experimental SD (n >= 3); digitization uncertainty is separately
  recorded as 0.2 um.
- Red composite permeance series: manual marker-centre and error-cap digitization from
  the same page. Axis calibration uses left-axis ticks and a linear least-squares fit.
  Figure error bars are experimental SD (n >= 3); digitization uncertainty is separately
  recorded as 0.01 LMH/bar. The prose anchors at 70 and 150 bar remain separate fields;
  the 150-bar discrepancy is not reconciled.
- Row-level pixel coordinates, calibration coefficients, tick-fit error, units, source
  DOI, PDF SHA-256, figure/page, extraction method and sample-count text are preserved in
  the two `davenport_fig1b_*_wpd.csv` source tables.

## A2 laboratory PA/PSf on Sepro PS20

- Davenport Table 1 values were transcribed directly from the accessible author-manuscript
  PDF, page 8. Source field, table column, page, DOI, sample classification, units and
  reported SD are retained in `davenport2020_table1_sepro_tfc.csv` and the project alias
  view `a2_table1_source.csv`.
- Table 1 effective selective thickness and intrinsic permeance are labeled calculated,
  not measured. The SI that defines Davenport's original calculation was not recovered.

## Reproducible canonical table

Run `py -3.14 benchmarks/build_davenport_canonical.py` from any directory. It combines
the three preserved source tables into `research_data/processed/davenport2020_canonical.csv`
without fitting, interpolation or alteration of source values. It keeps A1 and A2 sample
identity, loaded versus post-unloading state, experimental SD and digitization uncertainty
separate, and supplies quantity-specific units and source provenance on each row.

Source PDF SHA-256 values are listed in `raw_sha256.txt`. Original source transcriptions
and digitizations are not overwritten by the canonical build.
