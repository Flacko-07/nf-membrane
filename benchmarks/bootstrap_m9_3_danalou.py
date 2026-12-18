"""benchmarks/bootstrap_m9_3_danalou.py — extract REAL Danalou 2026 SI data.
Source: es6c02708_si_001.pdf (sha256 483561b2604bf332...). Overwrites danalou2026.csv
with Table S3 + Table S1 conditions + Section S4 model parameters; rewrites
source_register.csv and source_access_log.md.
Merge-safe rows (brow): overrides always replace base keys, never duplicate them.
No value invented; measured / derived / fitted distinguished. Run:
  python3 benchmarks/bootstrap_m9_3_danalou.py
"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; L = ROOT/"research_data/literature"; M = ROOT/"research_data/metadata"
for d in (P, L, M): d.mkdir(parents=True, exist_ok=True)
HDR = ["source_doi","dataset_id","membrane","layer","geometry","pressure_hydraulic_bar","TMP_bar",
       "osmotic_bar","temperature_C","duration_s","quantity","value","unit","uncertainty_SD",
       "sample_count","classification","figure_or_table","pdf_page","extraction_method"]
def g(x): return f"{x:.10g}" if isinstance(x, float) else x
def row(**kw): return [g(kw.get(c, "")) for c in HDR]
def brow(base, **kw):
    d = dict(base); d.update(kw); return row(**d)
def w(name, rows):
    with (P/name).open("w", newline="") as f:
        c = csv.writer(f); c.writerow(HDR); c.writerows(rows)
DD = "10.1021/acs.est.6c02708"; EM = "SI_table_user_uploaded_PDF"
MEM = "Veolia AD seawater TFC"; GEO = "planar"
dan = []
# ---- Table S3: coupled resistance model (0/55/80/100 bar) ----
s3 = [(0,93.14,2.44,0.181,0.76,0.0),(55,39.99,1.71,0.110,0.67,0.305),
      (80,15.7,1.44,0.075,0.60,0.385),(100,9.1,1.24,0.060,0.56,0.446)]
for pb,asc,atfc,eps,K,Q in s3:
    base = dict(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="support",
                geometry=GEO, pressure_hydraulic_bar=pb, figure_or_table="Table S3",
                pdf_page="S19", extraction_method=EM)
    dan.append(brow(base, quantity="support_permeability_strain_corrected", value=asc,
                    unit="LMH/bar", classification="derived_from_measurement"))
    dan.append(brow(base, layer="composite", quantity="TFC_water_permeance_measured", value=atfc,
                    unit="LMH/bar", classification="direct_measurement"))
    dan.append(brow(base, quantity="surface_porosity_eps_s", value=eps, unit="fraction",
                    classification="direct_measurement", figure_or_table="Table S3 / Fig 4B"))
    dan.append(brow(base, quantity="Ramon_Hoek_correction_K", value=K, unit="-",
                    classification="model_derived",
                    figure_or_table="Table S3 / Ramon-Hoek 2012 Fig 4 (H=5)"))
    dan.append(brow(base, quantity="disconnected_nodule_fraction_Q", value=Q, unit="fraction",
                    classification="fitted_not_measured", figure_or_table="Table S3 / Fig S20"))
# ---- Table S1: constant driving force 29.2 bar (423 psi); osmotic in original psi ----
for pb,osm_psi,ppm,MOL in [(55,377,32000,0.5),(80,737.3,59609,1.01),(100,1027.4,79433,1.37),
                           (120,1317.5,98179,1.68),(150,1752.6,123695,2.12)]:
    base = dict(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="composite",
                geometry=GEO, pressure_hydraulic_bar=pb, TMP_bar=29.2, figure_or_table="Table S1",
                pdf_page="S3", extraction_method=EM)
    dan.append(brow(base, quantity="osmotic_pressure", value=osm_psi, unit="psi",
                    classification="derived_from_bulk_concentration"))
    dan.append(brow(base, quantity="feed_NaCl_concentration", value=ppm, unit="ppm",
                    classification="experimental_condition"))
    dan.append(brow(base, quantity="feed_NaCl_molarity", value=MOL, unit="mol/L",
                    classification="experimental_condition"))
dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="composite", geometry=GEO,
    quantity="constant_driving_force", value=29.2, unit="bar", classification="experimental_condition",
    figure_or_table="Table S1", pdf_page="S3", extraction_method=EM))
# ---- Section S4: model parameters ----
s4 = [("intrinsic_PA_permeability_P_PA",4.37e-20,"m^2/(s.Pa)","fitted_to_0bar_ATFC=2.44","S4.3"),
      ("smooth_region_thickness",50e-9,"m","literature_input(Li_et_al)","S4.1"),
      ("smooth_surface_area_index",0.8,"-","literature_input(Li_et_al)","S4.1"),
      ("nodule_wall_thickness",17e-9,"m","literature_input(Li_et_al)","S4.1"),
      ("nodule_surface_area_index",2.5,"-","literature_input(Li_et_al)","S4.1"),
      ("back_side_void_diameter",35e-9,"m","literature_input(Li_et_al)","S4.1"),
      ("back_side_void_fraction",0.20,"fraction","literature_input(Li_et_al)","S4.2"),
      ("nodule_area_multiplication_factor",12.5,"-","derived","S4.2"),
      ("single_nodule_surface_area",1.2e-14,"m^2","derived","S4.2"),
      ("nodules_per_projected_area",2.08e14,"m^-2","derived","S4.5"),
      ("nodule_transport_fraction_uncompacted",0.90,"fraction","derived","S4.1"),
      ("smooth_transport_fraction_uncompacted",0.10,"fraction","derived","S4.1"),
      ("single_nodule_wall_resistance",3.2e25,"Pa.s.m^-3","derived","S4.2"),
      ("single_support_pore_resistance",2.9e22,"Pa.s.m^-3","derived","S4.2"),
      ("uncompacted_support_pore_radius",10.4e-9,"m","direct_measurement","S4.2/S4.4"),
      ("support_skin_thickness_for_pore_resistance",150e-9,"m","literature_input(prior_study)","S4.2"),
      ("aspect_ratio_H_smooth_thickness_over_pore_radius",5,"-","derived","S4.4"),
      ("mean_pore_constriction_after_150bar",0.41,"fraction","direct_measurement","S4.2"),
      ("R_pore_increase_factor_after_constriction",8.4,"-","derived","S4.2"),
      ("R_nodule_over_R_pore_after_constriction",130,"-","derived","S4.2"),
      ("resistance_equivalence_pore_diameter",4e-9,"m","derived","S4.2")]
for q,v,u,cl,sec in s4:
    dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="PA/support",
        geometry=GEO, quantity=q, value=v, unit=u, classification=cl,
        figure_or_table="Section "+sec, pdf_page="S14-S18", extraction_method=EM))
dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="PA/support", geometry=GEO,
    quantity="SOURCE_INCONSISTENCY_resistance_ratio",
    value="S4.2_prints_Rnodule=3.2e25_and_Rpore=2.9e22_but_ratio_paragraph_quotes_2.9e25/3.5e22",
    unit="metadata", classification="discrepancy_flag", figure_or_table="Section S4.2",
    pdf_page="S16", extraction_method="cross_check"))
# ---- main-text endpoint (NOT in Table S3, which stops at 100 bar) ----
dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="composite", geometry=GEO,
    pressure_hydraulic_bar=150, quantity="TFC_water_permeance_150bar_MAIN_TEXT", value=0.96,
    unit="LMH/bar", classification="direct_measurement_main_text", figure_or_table="Abstract/main Fig",
    pdf_page="main", extraction_method="abstract_not_TableS3"))
dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="support", geometry=GEO,
    pressure_hydraulic_bar=150, quantity="support_density", value=0.85, unit="g/cm^3",
    classification="direct_measurement", figure_or_table="Fig S6", pdf_page="S5", extraction_method=EM))
dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane=MEM, layer="support", geometry=GEO,
    quantity="thickness_measurement_count", value=500, unit="count", classification="sample_count",
    figure_or_table="Fig S5 / Section S3", pdf_page="S4/S14", extraction_method=EM))
w("danalou2026.csv", dan)
# ---- source register ----
(L/"source_register.csv").write_text(
"source_id,citation,doi,access_status,full_text_url,membrane,geometry,role,notes\n"
'A,"Davenport DM, et al. J Membr Sci 610:118268 (2020)",10.1016/j.memsci.2020.118268,main_uploaded_SI_missing,https://par.nsf.gov/servlets/purl/10167258,SW30-XLE PA/PSf; Sepro PS20,planar,primary_calibration,"Table1+mechanism+PSD extracted; SI STILL MISSING (Dx_eff/A_int derivation, S2 12h, S3 recovery, S11); Fig1B/5/6 points pending digitisation; sha256 f6473b8a"\n'
'B,"Wu J, et al. Environ Sci Technol 59(17):8856-8866 (2025)",10.1021/acs.est.5c02618,SI_uploaded,https://pubmed.ncbi.nlm.nih.gov/40267220/,TFC RO PA/PSU,planar,independent_validation,"SI conditions extracted; protocol NOT comparable to A/B/C/D; sha256 930b019f"\n'
'C,"Cai Y, et al. Environ Sci Technol 60(7):5853-5866 (2026)",10.1021/acs.est.5c15525,SI_uploaded,https://pubmed.ncbi.nlm.nih.gov/41685610/,LBL (PSS/PAH)/PES HF NF,hollow fiber,transferability_test,"Tables S2-S4 extracted; recovery>initial; Lame params; ERRATUM=affiliation only; sha256 0d5ad037"\n'
'D,"Wijmans JG, Baker RW. J Membr Sci 107(1-2):1-21 (1995)",10.1016/0376-7388(95)00102-I,abstract_only,https://www.sciencedirect.com/science/article/abs/pii/037673889500102I,dense selective layer,n/a,transport_theory,"paywalled"\n'
'E,"Wang L, et al. Sci Adv 9:eadf8488 (2023)",10.1126/sciadv.adf8488,open_full_text,https://pmc.ncbi.nlm.nih.gov/articles/PMC10104469/,SW30XLE PA; CTA,planar+NEMD,transport_theory,"CC BY; pore-flow/solution-friction"\n'
'Xu2024,"Xu C, et al. Environ Sci Technol 58(19):8587-8596 (2024)",10.1021/acs.est.4c01639,main_and_SI_uploaded,https://pmc.ncbi.nlm.nih.gov/articles/PMC11097391/,NF-90/SW-30/EPS2/SWC4/NF-270,planar,competing_model,"Table S1/S3+Fig S5/S6 extracted; recoverable KV confirmed; tau0 discrepancy flagged; sha256 38d01022/b914fd6e"\n'
'Danalou2026,"Zeinali Danalou S, et al. Environ Sci Technol 60(30):21332-21344 (2026)",10.1021/acs.est.6c02708,SI_uploaded,https://pubs.acs.org/doi/10.1021/acs.est.6c02708,Veolia AD seawater TFC,planar,independent_validation,"Table S3 interfacial data (0/55/80/100 bar); Q FITTED/unidentifiable; P_PA=4.37e-20; Ramon-Hoek prior art; sha256 483561b2"\n')
(M/"source_access_log.md").write_text(
"# Source access log — M9.3 (updated after raw archive)\n"
"Raw PDFs archived in research_data/raw/ with SHA-256 in metadata/raw_sha256.txt (6 files).\n"
"Davenport: main uploaded (f6473b8a); SI STILL MISSING -> Dx_eff/A_int derivation, Fig S2(12h)/S3(recovery)/S11 blocked.\n"
"Xu: main+SI uploaded (38d01022/b914fd6e); Table S1/S3, Fig S5/S6 extracted; recoverable KV (SI eq16-17); tau0 discrepancy.\n"
"Wu: SI uploaded (930b019f); protocol conditions extracted; NOT comparable to A/B/C/D.\n"
"Cai: SI uploaded (0d5ad037); Tables S2-S4 + Lame params extracted; erratum=affiliation only.\n"
"Danalou: SI uploaded (483561b2); Table S3 (A_Support,SC/A_TFC/eps_s/K/Q at 0/55/80/100 bar), Table S1/S2, Section S4 extracted.\n"
"  Q is FITTED (not measured); P_PA=4.37e-20 m^2/(s.Pa) fitted to 0-bar; Ramon-Hoek(2012) interlayer model = prior art.\n"
"  S4.2 internal arithmetic inconsistency flagged (3.2e25/2.9e22 vs 2.9e25/3.5e22 in ratio paragraph).\n"
"Wang: open (prior). Wijmans: abstract only.\n"
"Remaining: Davenport SI; Davenport Fig1B/5/6 + Danalou main-text figure numeric points via digitize_figure.py.\n")
if __name__ == "__main__":
    rows = list(csv.reader((P/"danalou2026.csv").open()))
    assert all(len(r) == len(HDR) for r in rows), "column mismatch"
    print(f"OK danalou2026.csv: {len(rows)-1} data rows")
    print("source_register.csv:", sum(1 for _ in csv.reader((L/'source_register.csv').open()))-1, "sources")
    print("Danalou Table S3 + S1 + Section S4 extracted. Q flagged fitted. No value invented.")
