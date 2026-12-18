"""benchmarks/bootstrap_m9_3.py — regenerate M9.3 data artifacts robustly.
Writes the canonical M9.3 processed CSVs + source register + logs from inline data
(dict-based rows; no raw-CSV heredocs). Migrates obsolete M9.2 processed files to
_superseded_m9_2/ and verifies ONLY the canonical set (legacy schemas cannot break it).
Run: python3 benchmarks/bootstrap_m9_3.py
Does NOT touch the constitutive engine or benchmarks. No experimental value invented.
"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; L = ROOT/"research_data/literature"; M = ROOT/"research_data/metadata"
for d in (P, L, M, ROOT/"research_data/raw"): d.mkdir(parents=True, exist_ok=True)
LMH = 2.7777777778e-12
HDR = ["source_doi","dataset_id","membrane","layer","geometry","pressure_hydraulic_bar","TMP_bar",
       "osmotic_bar","temperature_C","duration_s","quantity","value","unit","uncertainty_SD",
       "sample_count","classification","figure_or_table","pdf_page","extraction_method"]
CANON = ["davenport2020_sw30_fig1a.csv","davenport2020_sw30_fig1b.csv","davenport2020_table1_sepro_tfc.csv",
         "davenport2020_fig5_support_transport.csv","davenport2020_fig6_psd.csv","wu2025.csv","cai2026.csv",
         "danalou2026.csv","xu2024_model_parameters.csv"]
def g(x): return f"{x:.10g}" if isinstance(x, float) else x
def row(**kw): return [g(kw.get(c, "")) for c in HDR]
def w(name, rows):
    with (P/name).open("w", newline="") as f:
        c = csv.writer(f); c.writerow(HDR); c.writerows(rows)
DOI = "10.1016/j.memsci.2020.118268"
def t1row(pb, q, v, u, sd, cl):
    return row(source_doi=DOI, dataset_id="A2", membrane="PA/PSf TFC (Sepro PS20)", layer="support",
               geometry="planar", pressure_hydraulic_bar=pb, TMP_bar=pb, osmotic_bar=0, temperature_C=25,
               duration_s=3600, quantity=q, value=v, unit=u, uncertainty_SD=sd,
               sample_count="see_Table1_caption", classification=cl, figure_or_table="Table 1",
               pdf_page="pending", extraction_method="transcribed_user_provided_verify_PDF")
t1 = []
for pb,eps,eps_s,r,r_s,deff,deff_s,obs,obs_s,intr,intr_s in [
    (0,60.9,3.5,6.5,0.9,51.5,0.1,None,None,None,None),
    (30,66.0,14.7,6.2,1.4,51.4,1.3,1.26,0.10,1.30,0.03),
    (70,11.6,3.8,6.1,0.5,64.7,2.4,0.99,0.03,1.28,0.05),
    (110,4.6,2.8,5.6,0.4,78.9,9.9,0.87,0.05,1.37,0.17),
    (150,2.2,0.8,5.8,0.7,93.5,8.6,0.72,0.02,1.35,0.12)]:
    t1 += [t1row(pb,"surface_porosity",eps/100,"fraction",eps_s/100,"derived_from_PSD_measurement"),
           t1row(pb,"pore_radius_mode",r*1e-9,"m",r_s*1e-9,"derived_from_PSD_measurement"),
           t1row(pb,"effective_selective_thickness",deff*1e-9,"m",deff_s*1e-9,"derived_calculated")]
    if obs is not None:
        t1 += [t1row(pb,"observed_TFC_permeance",obs*LMH,"m/(s.Pa)",obs_s*LMH,"direct_measurement"),
               t1row(pb,"intrinsic_TFC_permeance",intr*LMH,"m/(s.Pa)",intr_s*LMH,"calculated_not_measured")]
w("davenport2020_table1_sepro_tfc.csv", t1)
def a1(layer, pb, q, v, u, sd, n, fig):
    return row(source_doi=DOI, dataset_id="A1", membrane="SW30-XLE PA/PSf", layer=layer, geometry="planar",
               pressure_hydraulic_bar=pb, TMP_bar=pb, osmotic_bar=0, temperature_C=25,
               duration_s=(3600 if pb else 0), quantity=q, value=v, unit=u, uncertainty_SD=sd,
               sample_count=n, classification="direct_measurement", figure_or_table=fig,
               pdf_page="pending", extraction_method="prose_open_manuscript")
w("davenport2020_sw30_fig1b.csv", [
    a1("composite",70,"steady_water_permeance",2.0*LMH,"m/(s.Pa)","SD_error_bars","n>=3","Fig 1B + Abstract"),
    a1("composite",150,"steady_water_permeance",1.3*LMH,"m/(s.Pa)","SD_error_bars","n>=3","Fig 1B + Abstract"),
    a1("support",0,"cross_section_thickness",63e-6,"m","","","Fig 1C; Sec 3.1.2"),
    a1("support",150,"cross_section_thickness",26e-6,"m","","","Fig 1G; Sec 3.1.2")])
for nm in ["davenport2020_sw30_fig1a.csv","davenport2020_fig5_support_transport.csv","davenport2020_fig6_psd.csv"]:
    w(nm, [])
X = "10.1021/acs.est.4c01639"
def xrow(mem, q, v, u, cl, fig):
    return row(source_doi=X, dataset_id="Xu2024", membrane=mem, layer="support", geometry="planar",
               quantity=q, value=v, unit=u, classification=cl, figure_or_table=fig,
               pdf_page="pending", extraction_method="prose_open_PMC")
xu = []
for mem,Dkv,tau0 in [("NF-90",6.4e-8,1500),("SW-30",3.3e-8,200)]:
    xu += [xrow(mem,"fitted_creep_compliance_Dkv",Dkv,"Pa^-1","fitted","Fig 3"),
           xrow(mem,"fitted_response_time_tau0",tau0,"s","fitted","Fig 3")]
for q,v,u in [("baseline_rp0",10e-6,"m"),("baseline_phi_cp0",0.1,"fraction"),("baseline_phi_f0",0.6,"fraction"),
              ("baseline_L0",200e-6,"m"),("baseline_pore_density",320e6,"m^-2"),("predictive_Dkv",5.0e-8,"Pa^-1"),
              ("predictive_tau_kv",900,"s"),("optimal_phi_f0",0.73,"fraction"),("MC_cell_size",28e-6,"m"),
              ("MC_probes",10000,"count"),("interface_layer_thickness",400e-9,"m")]:
    xu.append(xrow("baseline",q,v,u,"structural_input","Fig 2-4/Table S1"))
w("xu2024_model_parameters.csv", xu)
DD = "10.1021/acs.est.6c02708"
def drow(q, v, u, cl):
    return row(source_doi=DD, dataset_id="Danalou2026", membrane="Veolia AD seawater TFC",
               layer="composite/support", geometry="planar", pressure_hydraulic_bar=150,
               quantity=q, value=v, unit=u, classification=cl, figure_or_table="Abstract",
               pdf_page="pending", extraction_method="abstract_ACS_SI_free")
w("danalou2026.csv", [
    drow("composite_permeance_initial",2.44*LMH,"m/(s.Pa)","direct_measurement"),
    drow("composite_permeance_150bar",0.96*LMH,"m/(s.Pa)","direct_measurement"),
    drow("composite_permeability_reduction",0.61,"fraction","derived_from_measurement"),
    drow("support_permeability_reduction",0.90,"fraction","direct_measurement"),
    drow("bulk_support_share_of_decline",0.32,"fraction","model_derived"),
    drow("elastic_deformation_range","0.20-0.30","fraction","direct_measurement"),
    drow("surface_pore_diameter_reduction",0.41,"fraction","direct_measurement"),
    drow("residual_loss_at_100bar",0.57,"fraction","model_derived")])
W = "10.1021/acs.est.5c02618"
def wrow(layer, pb, tmp, q, v, u, cl):
    return row(source_doi=W, dataset_id="Wu2025", membrane="TFC RO PA/PSU", layer=layer, geometry="planar",
               pressure_hydraulic_bar=pb, TMP_bar=tmp, quantity=q, value=v, unit=u, classification=cl,
               figure_or_table="Abstract", pdf_page="pending", extraction_method="abstract_pubmed")
w("wu2025.csv", [
    wrow("composite",60,"","constant_feed_pressure_TMP_via_osmotic",60,"bar","experimental_condition"),
    wrow("support","",50,"compaction_at_50bar_TMP","up_to_0.30","fraction","direct_measurement"),
    wrow("support","",10,"compaction_at_10bar_TMP","<0.10","fraction","direct_measurement"),
    wrow("composite","","","pressure_transition_effect","no_notable_change","qualitative","direct_measurement"),
    wrow("support","","","irreversibility","PSU_irreversible_PA_recovers","qualitative","direct_measurement"),
    wrow("composite","","","flux_friction","contributes_to_deformation","qualitative","direct_measurement")])
C = "10.1021/acs.est.5c15525"
w("cai2026.csv", [
    row(source_doi=C, dataset_id="Cai2026", membrane="LBL (PSS/PAH)/PES HF NF", layer="substrate",
        geometry="hollow_fiber_radial", pressure_hydraulic_bar=18, quantity="internal_pressure_radial_compaction",
        value=18, unit="bar", classification="experimental_condition", figure_or_table="Abstract",
        pdf_page="pending", extraction_method="abstract_acs"),
    row(source_doi=C, dataset_id="Cai2026", membrane="LBL (PSS/PAH)/PES HF NF", layer="substrate",
        geometry="hollow_fiber_radial", quantity="deformation_mode", value="radial_compaction+circumferential_expansion",
        unit="qualitative", classification="direct_measurement", figure_or_table="Abstract",
        pdf_page="pending", extraction_method="abstract_acs"),
    row(source_doi="10.1021/acs.est.6c05387", dataset_id="Cai2026_erratum", membrane="LBL (PSS/PAH)/PES HF NF",
        layer="n/a", geometry="hollow_fiber", quantity="erratum_scope", value="affiliation_only_UCAS_no_data_change",
        unit="metadata", classification="metadata", figure_or_table="Erratum", pdf_page="pending",
        extraction_method="open_erratum_PDF")])
sup = P/"_superseded_m9_2"; sup.mkdir(exist_ok=True)
for f in P.glob("*.csv"):
    if f.name not in CANON:
        f.rename(sup/f.name); print(f"migrated legacy {f.name} -> _superseded_m9_2/")
(L/"source_register.csv").write_text(
"source_id,citation,doi,access_status,full_text_url,membrane,geometry,role,notes\n"
'A,"Davenport DM, et al. Thin film composite membrane compaction in high-pressure reverse osmosis. J Membr Sci 610:118268 (2020)",10.1016/j.memsci.2020.118268,open_manuscript,https://par.nsf.gov/servlets/purl/10167258,SW30-XLE PA/PSf; Sepro PS20 PSf,planar,primary_calibration,"Table 1 transcribed; SI not accessed; figures pending digitisation"\n'
'B,"Wu J, et al. Role of Transmembrane Pressure and Water Flux in RO Composite Membrane Compaction and Performance. Environ Sci Technol 59(17):8856-8866 (2025)",10.1021/acs.est.5c02618,abstract_only,https://pubmed.ncbi.nlm.nih.gov/40267220/,TFC RO PA/PSU,planar,independent_validation,"full text paywalled; transitions != our A/B/C/D protocols"\n'
'C,"Cai Y, et al. Deformation in Layer-by-Layer Hollow Fiber Nanofiltration Membranes: Compaction-Expansion Model. Environ Sci Technol 60(7):5853-5866 (2026)",10.1021/acs.est.5c15525,abstract_only,https://pubmed.ncbi.nlm.nih.gov/41685610/,LBL (PSS/PAH)/PES HF NF,hollow fiber,transferability_test,"ERRATUM 10.1021/acs.est.6c05387 = affiliation only (UCAS), no data change"\n'
'D,"Wijmans JG, Baker RW. The solution-diffusion model: a review. J Membr Sci 107(1-2):1-21 (1995)",10.1016/0376-7388(95)00102-I,abstract_only,https://www.sciencedirect.com/science/article/abs/pii/037673889500102I,dense selective layer,n/a,transport_theory,"paywalled; SD derivation"\n'
'E,"Wang L, et al. Water transport in reverse osmosis membranes is governed by pore flow, not a solution-diffusion mechanism. Sci Adv 9:eadf8488 (2023)",10.1126/sciadv.adf8488,open_full_text,https://pmc.ncbi.nlm.nih.gov/articles/PMC10104469/,SW30XLE PA; CTA,planar+NEMD,transport_theory,"CC BY; solution-friction/pore-flow"\n'
'Xu2024,"Xu C, Wang Z, Hu Y, Chen Y. Thin-Film Composite Membrane Compaction: Interplay among Support Compressive Modulus, Structural Characteristics, and Overall Transport Efficiency. Environ Sci Technol 58(19):8587-8596 (2024)",10.1021/acs.est.4c01639,open_full_text,https://pmc.ncbi.nlm.nih.gov/articles/PMC11097391/,NF-90/SW-30 PA/PSf TFC,planar,competing_model,"CC BY; Kelvin-Voigt + Monte Carlo MRTP; fitted Dkv/tau0 extracted"\n'
'Danalou2026,"Zeinali Danalou S, et al. Increased Support Layer Hydraulic Resistance Partially Explains Permeability Loss in High-Pressure Reverse Osmosis. Environ Sci Technol 60(30):21332-21344 (2026)",10.1021/acs.est.6c02708,abstract_plus_free_SI,https://pubs.acs.org/doi/10.1021/acs.est.6c02708,Veolia AD seawater TFC,planar,independent_validation,"article paywalled; SI FREE (20pp,3 tables,20 figs); interfacial resistance"\n')
(M/"source_access_log.md").write_text(
"# Source access log — M9.3\n"
"Davenport SI: Elsevier DOI page paywalled (View Open Manuscript -> PAR); web search found no direct SI link. BLOCKER: Figs S2/S3/S8/S11 + derivations need publisher SI or author copy.\n"
"Xu 2024: PMC11097391 open full text retrieved; model + Fig 3 fitted params + Fig 4 baseline extracted.\n"
"Danalou 2026: ACS abstract + FREE SI list captured (Tables S1-S3; Figs S5/S6/S11/S13/S14/S18/S19/S20); article paywalled; SI PDF download next.\n"
"Cai erratum 10.1021/acs.est.6c05387: OPEN; correction = UCAS affiliation only, no data/model change.\n"
"Wu 2025 / Cai 2026: PubMed abstracts; ACS full text paywalled. Wang 2023: PMC open.\n"
"No PDF archived yet (assistant sandbox has no external download); archive + SHA-256 on user host via digitize_figure.py.\n")
(M/"digitisation_log.md").write_text(
"# Digitisation log — M9.3 (reproducible; NO invented points)\n"
"Tool: benchmarks/digitize_figure.py (affine/log calibration, SHA-256 archiving, uncertainty).\n"
"Manual method: WebPlotDigitizer exporting pixel coords. Per figure: archive PDF + SHA-256; record page/figure;\n"
">=2 calibration points/axis; convert pixels->physical; digitisation uncertainty from pixel resolution + calibration;\n"
"compare with reported tables; write CSV + verification plot. Experimental SD kept SEPARATE. No interpolation.\n"
"Status: NO figure digitised yet (figure images not reliably accessible; earlier automated table reconstructions rejected).\n"
"A1 Fig1A/1B intermediate, A3 Fig5, A4 Fig6, SI S2/S3 PENDING user-host digitisation. Table 1 (A2) transcribed directly.\n")
(M/"extraction_log.md").write_text(
"# Extraction log — M9.2/M9.3\n"
"Rule: record ONLY prose-stated numbers; reject automated figure-to-table reconstructions.\n"
"Davenport Table 1 transcribed (user-provided; verify vs archived PDF); A1 prose endpoints; Xu fitted params; Danalou abstract numbers; Cai erratum (affiliation only).\n"
"Missing values remain empty; provenance columns populated. Raw PDFs to archive under research_data/raw/ when obtained.\n")
if __name__ == "__main__":
    for name in CANON:
        rows = list(csv.reader((P/name).open()))
        assert all(len(r) == len(HDR) for r in rows), f"column mismatch in {name}"
        print(f"OK {name}: {len(rows)-1} data rows")
    print("source_register.csv:", sum(1 for _ in csv.reader((L/'source_register.csv').open()))-1, "sources")
    print("M9.3 data artifacts regenerated. NO engine/benchmark modified.")
