# M17.1 Raw Data Audit

The two Zenodo images and two workbooks were inspected in place. Originals were not edited, recompressed or overwritten. File metadata, dimensions, visible annotations, spreadsheet sheet names, sizes, formula counts and SHA-256 checks are in `research_data/m17_1/metadata/raw_file_audit.csv` and `image_metadata.csv`.

## Images

`NF270.tif` is a 704×576 RGB TIFF with 8 bits per channel and LZW compression. Its visible `Height Sensor` color map, vertical range (about −17.3 to +27.6 nm) and 2.0 µm scale bar support AFM surface-topography export. The displayed map is approximately 19 nm per image pixel by measuring its embedded bar; this is a raster-derived scale estimate, not the raw scan calibration. It contains no through-thickness section, no measured support volume, no pressure state and no demonstrated hydration state. The feature scale and surface-only geometry do not support pore/throat graph segmentation.

`NF270 - wet.bmp` is a 1906×962 RGB-decoded BMP with a 32-bit file header. The raster is a NanoScope-style plot, not a 2D membrane image. Visible annotations give a height profile, x position in µm, ScanLength 225.75 µm, ScanResolution 0.0751999 µm, scan duration 10 s, force 10 mg and a 2019-11-07 date. The filename says “wet”, but the plot metadata itself does not establish hydration history or pressure conditioning. It cannot form a 2D/3D pore graph.

PIL metadata and OCR were used only to record image annotations. No segmentation, pore-size extraction, graph or permeability estimate was generated from either real NF270 image.

## Spreadsheets

`Permselectivity of NF270.xlsx` was inspected with `openpyxl` with formulas preserved. Both sheets are visible; neither has hidden rows or columns. The `NF270` sheet has 43×31 used cells, 172 formula cells, some missing Jw values, and no sample/lot identifiers. `Sheet2` has 20×23 used cells and 101 formulas, is headed 2 mM NaCl, mixes NF270 and lab-made PIP, and contains no water-flux column. Creator and last editor are Cody Ritt; file properties show creation 2019-07-23 and modification 2020-08-06. Formula results were not substituted for input data.

`NF Membrane Pore Size - NF270.xls` has five visible sheets, with dimensions 15×6, 43×17, 55×29, 75×19, and 376×16. Its `2.Rejection` and `3.Polarisation` sheets contain mixed product and experiment blocks; `MWCO - NF270` includes a large calculation table. It carries OLE author Cody Ritt, creation date 2003-04-24 and last-saved date 2020-08-06. `xlrd` exposes cached cell values but not formulas; the workbook is not treated as a raw per-coupon measurement ledger.

## Image-to-graph decision

The prototype is deliberately stopped before quantitative processing of real files. A 2D AFM surface export is not a cross-section through the PSf support, and the plotted BMP is one dimensional. Neither captures pressure-loaded 3D connectivity. Synthetic unit tests exercise the software primitives only. No synthetic graph is packaged as an NF270 graph.
