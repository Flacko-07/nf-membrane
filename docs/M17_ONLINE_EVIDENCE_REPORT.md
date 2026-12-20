# M17 Online Evidence Report

## Scope and decision

This evidence collection screened six commercial NF/RO products and retained ten source records. The strongest starting candidate is DuPont FilmTec NF270 flat sheet, with NF90 and SW30HR as alternatives for specific subquestions. NF270 has the best overlap between independently reported aqueous transport, pressure conditioning, product-specific composite compaction, public NF270-labelled files, and a well-defined commercial architecture. The overlap is still incomplete: no source supplies pressure-matched 3D support morphology, layer-resolved wet mechanics, and directional aqueous transport on the same coupons.

The database separates direct measurements, derived observations, and manufacturer specifications. It does not digitize plots. Original files are preserved under `research_data/m17/raw/`, while source and measurement provenance are catalogued under `research_data/m17/metadata/`.

## Candidate evidence

The candidate table includes NF270, NF90, BW30, SW30HR, ESPA2, and SP475. Evidence scores use 0–3: 0 no credible product-specific evidence found; 1 limited or indirect; 2 useful but incomplete; 3 multiple product-specific experimental observations. Purchaseability is scored conservatively: all candidates receive 1 because the commercial product is identifiable but direct procurement of the same research flat sheet and lot was not confirmed. Manufacturer element sheets do not earn a high purchaseability or independent-validation score. Compatibility must be read across score columns; high scores do not imply that datasets share the same product variant, coupon, pressure, hydration, or test chemistry.

NF270 is described in sources as a piperazine-based PA TFC over PSf with polyester backing. S01 reports aqueous pressure-dependent water and salt transport on commercial NF270 flat sheet at 5–40 bar after 40 bar overnight precompaction. The source defines water permeability as flux divided by net driving pressure, in m s⁻¹ bar⁻¹, and salt permeability as salt flux divided by the concentration difference, in m/s. It reports nonmonotone water permeability and about 43% irreversible water-permeability loss following pressure cycling. That percentage is a transport change, not a directly measured strain.

S02 provides dry compression and SEM evidence for NF270 and SP475. NF270 total composite thickness is reported as 138±5 µm pristine, 116±2 µm after 80 psi, and 109±2 µm after 300 psi; PSf thickness is 46, 41, and 40 µm, respectively. The image measurements use six locations per sample, but the number of independent samples for these displayed SEM observations is not stated. The paper also reports NF270 15.0% compaction and 10.8% recovery in the first 80 psi cycle (4.2% residual), and an average 3% irreversible compaction across its incremental 10–80 psi sequence. These are dry whole-composite responses, not layer-specific wet constitutive parameters.

S09's public supporting information identifies NF90 as PA over PSf and describes NF90 compaction/rejection protocols at 20, 40, and 60 bar. It also includes NF270 support-layer validation over 20–60 bar. The main article was purchase-restricted during this search; no plotted NF270 values were digitized and no abstract statement was upgraded to a full-text measurement. This makes NF90 a useful alternative for high-pressure compaction, though not a stronger integrated dataset than NF270.

S04 provides 3D FIB-SEM reconstruction of the PA selective layer for the distinct SW30HR product. The reconstruction is valuable morphology evidence, but it does not provide a pressure-loaded PSf support graph or same-state transport labels. SW30, SW30HR, and SW30HRLE are kept separate throughout. S08's SW30HRLE element performance is manufacturer-reported and cannot be substituted for S01's SW30 flat-sheet transport.

## Comparative transport and product sheets

S03 Table 2 compares four commercial products. Its quantity is labelled “permeability” but is reported in permeance units, L m⁻² h⁻¹ bar⁻¹, with no membrane-thickness normalization. Values are NF270 12.1, NF90 6.2, ESPA2 3.7, and BW30 2.9. Unit conversion to m Pa⁻¹ s⁻¹ is recorded in the transport CSV. The corresponding NaCl rejections are 45%, 85%, 96.5%, and 97.7%. Feed is 20 mM NaCl plus 1 mM CaCl₂ at pH 8. NF270 was tested at 5 bar and the other products at 10 bar. The table does not show SD or sample count, so these are not pressure-matched rankings.

The official NF270-440 product sheet gives a typical 13,750 US gal/day (52 m³/day) element flow at 2,000 mg/L MgSO₄, 70 psi/4.8 bar, 25°C and 15% recovery on 41 m² area. The SW30HRLE-440 sheet gives 8,000 US gal/day (30.2 m³/day) and 99.8% stabilized NaCl rejection at 32,000 ppm NaCl plus 5 ppm boron, 800 psi/55 bar, 25°C, pH 8 and 8% recovery. Both are manufacturer specifications for different spiral-wound products and test feeds; neither is an independent coupon measurement.

## Downloaded files, access and conflicts

Six public files were downloaded and hash-verified: four files from the S06 Zenodo record (CC BY 4.0), the 2024 ACS supporting information (CC BY-NC 4.0), and the 2026 ACS supporting information (CC BY-NC 4.0). File-level sizes, licenses, URLs, MD5 and SHA-256 values are in `research_data/m17/manifests/downloaded_files.json` and `checksums.sha256`.

The S06 `Permselectivity of NF270.xlsx` workbook contains rows labelled 2 and 20 mM, with ΔP=10.3425 bar and water flux roughly 110–170 L m⁻² h⁻¹. S05 Fig. 5 describes salt rejection at fixed water flux of 10 L m⁻² h⁻¹. The identity of the mismatch is unresolved; the workbook is retained as raw evidence and excluded from the canonical transport table. The other NF270 workbook has five tabs, but per-tab specimen and protocol identity was not confirmed, so its pore-size values were not promoted. The two NF270 image files lack enough filename metadata to establish imaging modality, pressure state, scale, or 3D structure.

S01 states that raw data are available on request. No request was sent. S09's publisher article was purchase-restricted; its SI was accessible. The bounded search located one relevant Zenodo record and two relevant ACS Figshare records; no additional product-matched loaded 3D support/transport deposit was found. Search scope and limits are logged in `research_data/m17/metadata/search_log.csv`.

## M2/M16 suitability

The current evidence is suitable for experimental design and for checking broad trends. It is not sufficient to calibrate M2 layer-specific constitutive parameters, identify a wet viscoelastic law, or claim experimental validation of an M16 tensorial graph model. Existing compaction results are composite-level and mostly dry; the 3D SW30HR result is PA-focused and unloaded; available transport is not paired with 3D morphology and deformation at a shared state. No independent direction-resolved hydraulic tensor labels or pressure-matched measured graph descriptors were identified.

The detailed gap register is `research_data/m17/metadata/missing_data_register.csv`. The next experiment should acquire same-batch NF270 flat sheet, record coupon and lot identity, and measure pressure-cycle deformation, layer thickness, aqueous flux and salt transport on matched states. The first pilot should include at least five independent coupons, pressure holds and unload/recovery, calibrated pressure and thickness/strain uncertainty, 25°C controlled chemistry, and 3D support imaging at unloaded and selected loaded states. Directional transport and support porosity/connectivity should be measured on paired coupons or the same coupon where the method permits. These data would test M2 calibration and M16 coupling without treating existing synthetic graphs as measured networks.

## Reproduction

Run `python3 research/m17/build_m17_database.py` from the repository root to rebuild the CSV tables and refresh the licensed downloads and checksums. The generated manifest records download timestamps, so its JSON bytes vary by run even when the downloaded file hashes remain stable. The source register and CSV extraction logic are in `research/m17/build_m17_database.py`.
