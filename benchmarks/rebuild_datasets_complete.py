"""benchmarks/rebuild_datasets_complete.py — IDEMPOTENT complete rebuild.
Overwrites cai2026.csv, wu2025.csv, xu2024_model_parameters.csv from scratch with
ALL text-available real data (no appending to uncertain state). Audits completeness.
Run: python3 benchmarks/rebuild_datasets_complete.py"""
import csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; P.mkdir(parents=True, exist_ok=True)
HDR = ["source_doi","dataset_id","membrane","layer","geometry","pressure_hydraulic_bar","TMP_bar",
       "osmotic_bar","temperature_C","duration_s","quantity","value","unit","uncertainty_SD",
       "sample_count","classification","figure_or_table","pdf_page","extraction_method"]
def g(x): return f"{x:.10g}" if isinstance(x,float) else x
def row(**kw): return [g(kw.get(c,"")) for c in HDR]
def w(name, rows):
    with (P/name).open("w",newline="") as f:
        c=csv.writer(f); c.writerow(HDR); c.writerows(rows)
EM="direct_table_user_uploaded_PDF"
CAI="10.1021/acs.est.5c15525"; WU="10.1021/acs.est.5c02618"; XU="10.1021/acs.est.4c01639"

# ===== CAI: Tables S2/S3/S4 complete (water flux, salt fluxes, rejections, permeance) =====
# (bar, is_recovery, water, wsd, MgFlux, Mgsd, NaFlux, Nasd, rejMg, rejMgsd, rejNa, rejNasd, perm, psd)
CT = {
 "A": ("Table S2", [
  (5,0,20.33,0.10,19.75,0.30,25.75,0.90,99.10,0.32,20.90,0.20,4.07,0.02),
  (10,0,43.12,0.29,46.8,1.40,56.8,1.00,99.60,0.30,23.40,0.15,4.31,0.03),
  (15,0,123.32,1.21,127.51,1.70,138.24,1.20,98.18,0.50,22.60,0.20,8.22,0.08),
  (18,0,226.97,2.00,198.85,4.5,208.89,3.00,61.36,2.00,9.70,0.25,12.61,0.11),
  (5,1,48.67,0.50,33.87,1.00,45.54,0.45,82.18,0.54,14.24,0.28,9.73,0.10)]),
 "B": ("Table S3", [
  (5,0,25.36,0.10,23.98,0.05,25.89,0.53,98.14,0.22,17.41,0.25,5.07,0.02),
  (10,0,48.99,0.30,48.01,0.28,48.64,0.33,99.40,0.20,22.70,0.30,4.90,0.03),
  (15,0,81.49,0.60,79.64,0.36,79.22,0.70,98.44,0.80,25.41,0.33,5.43,0.04),
  (18,0,120.27,1.45,99.92,2.00,112.94,2.21,96.04,0.70,23.00,0.41,6.68,0.08),
  (5,1,30.50,0.23,28.50,0.09,30.20,0.44,98.22,0.32,17.84,0.25,6.10,0.04)]),
 "C": ("Table S4", [
  (5,0,31.75,0.67,25.20,0.76,35.05,0.95,97.93,0.30,40.23,0.70,6.35,0.13),
  (10,0,71.5,1.70,69.30,1.00,73.30,1.40,98.39,0.32,53.57,0.94,7.15,0.17),
  (15,0,127.8,4.50,112.50,2.38,115.95,5.00,96.01,0.38,40.20,0.78,8.52,0.30),
  (20,0,182.4,7.08,171.20,5.00,190.6,6.11,87.90,0.42,27.70,0.72,9.12,0.35),
  (5,1,40.7,1.09,35.25,0.60,40.9,0.80,91.90,0.34,49.20,0.80,8.14,0.22)])}
cai=[]
for mem,(tbl,pts) in CT.items():
    for (pb,rec,wf,ws,mg,mgs,na,nas,rm,rms,rn,rns,pm,pms) in pts:
        sfx="_recovery" if rec else ""
        b=dict(source_doi=CAI,dataset_id="Cai2026",membrane=f"LBL (PSS/PAH)2.5 {mem} HF NF",
               layer="composite",geometry="hollow_fiber",pressure_hydraulic_bar=pb,
               figure_or_table=tbl,pdf_page="SI 12",extraction_method=EM,
               classification="direct_measurement")
        for q,v,sd,u in [("water_flux"+sfx,wf,ws,"LMH"),
                         ("saltwater_flux_MgCl2"+sfx,mg,mgs,"LMH"),
                         ("saltwater_flux_Na2SO4"+sfx,na,nas,"LMH"),
                         ("rejection_MgCl2"+sfx,rm/100,rms/100,"fraction"),
                         ("rejection_Na2SO4"+sfx,rn/100,rns/100,"fraction"),
                         ("water_permeance"+sfx,pm,pms,"LMH/bar")]:
            cai.append(row(**b,quantity=q,value=v,unit=u,uncertainty_SD=sd))
for sol,mw,sr in [("ethylene_glycol",62,2.0),("glycerol",92,2.6),("xylose",150,3.2),
                  ("glucose",180,3.6),("sucrose",342,4.6),("raffinose",504,5.7),
                  ("alpha_cyclodextrin",991,7.7)]:
    for q,v,u in [("MW_"+sol,mw,"g/mol"),("Stokes_radius_"+sol,sr*1e-10,"m")]:
        cai.append(row(source_doi=CAI,dataset_id="Cai2026",membrane="solute reference",
            layer="n/a",geometry="n/a",quantity=q,value=v,unit=u,
            classification="literature_reference",figure_or_table="Table S1",
            pdf_page="SI 11",extraction_method=EM))
for q,v,u,cl,loc in [("crossflow_velocity",1.5,"m/s","experimental_condition","SI S2"),
    ("module_inner_diameter",12.0,"mm","experimental_condition","SI S2"),
    ("module_length",28,"cm","experimental_condition","SI S2"),
    ("single_salt_feed_concentration",1000,"ppm","experimental_condition","SI S2"),
    ("neutral_solute_feed_concentration",100,"ppm","experimental_condition","SI S3"),
    ("porosity_substrate_samples",5,"count","sample_count","SI S1"),
    ("porosity_sample_length",60,"mm","experimental_condition","SI S1"),
    ("porosity_drying_temperature",30,"C","experimental_condition","SI S1"),
    ("porosity_drying_time",24,"h","experimental_condition","SI S1"),
    ("PES_polymer_density",1350,"kg/m^3","literature_input","SI S1"),
    ("PES_substrate_poisson_ratio",0.4,"-","literature_input","SI S4"),
    ("PSSPAH_skin_poisson_ratio",0.5,"-","literature_input","SI S4"),
    ("PSSPAH_skin_Young_modulus",300e6,"Pa","literature_input","SI S4"),
    ("skin_layer_thickness",20e-9,"m","literature_input","SI S4"),
    ("substrateA_Young_modulus_range","70-110","MPa","model_input","SI S5"),
    ("circumferential_strain_vs_E","6.39pct@70MPa_to_4.07pct@110MPa","qualitative","model_derived","Fig S4c"),
    ("A_vs_B_interface_circumferential_stress","18.8_vs_11.2_MPa","qualitative","model_derived","Fig S4a"),
    ("A_vs_B_interface_circumferential_strain","6.6_vs_4.0_pct","qualitative","model_derived","Fig S4b"),
    ("critical_tensile_strain_skin",0.05,"fraction","literature_input_Fruh","SI S5"),
    ("internal_pressure_modelled",18,"bar","experimental_condition","SI S5")]:
    cai.append(row(source_doi=CAI,dataset_id="Cai2026",membrane="LBL (PSS/PAH)/PES HF NF",
        layer="substrate",geometry="hollow_fiber_radial",quantity=q,value=v,unit=u,
        classification=cl,figure_or_table=loc,pdf_page="SI",extraction_method=EM))
cai.append(row(source_doi="10.1021/acs.est.6c05387",dataset_id="Cai2026_erratum",
    membrane="LBL (PSS/PAH)/PES HF NF",layer="n/a",geometry="hollow_fiber",
    quantity="erratum_scope",value="affiliation_only_UCAS_no_data_change",unit="metadata",
    classification="metadata",figure_or_table="Erratum",extraction_method="open_erratum_PDF"))
cai.append(row(source_doi=CAI,dataset_id="Cai2026",membrane="LBL (PSS/PAH)/PES HF NF",
    layer="composite",geometry="hollow_fiber",quantity="OBSERVATION_recovery_permeance_exceeds_initial",
    value="A_4.07to9.73_B_5.07to6.10_C_6.35to8.14_LMH_per_bar",unit="qualitative",
    classification="observation_not_smoothed",figure_or_table="Tables S2-S4",
    pdf_page="SI 12",extraction_method=EM))
cai.append(row(source_doi=CAI,dataset_id="Cai2026",membrane="LBL (PSS/PAH)/PES HF NF",
    layer="substrate",geometry="hollow_fiber",quantity="SOURCE_INCONSISTENCY_modulus_strain_region",
    value="FigS3_list_lt0.5pct_vs_FigS3_caption_lt1.0pct",unit="metadata",
    classification="discrepancy_flag",figure_or_table="SI list vs Fig S3 caption",
    pdf_page="SI 2 / SI 9",extraction_method="cross_check"))
w("cai2026.csv",cai)

# ===== WU: SI conditions + abstract findings + NEMD =====
wu=[]
for q,v,u,cl,loc in [
    ("feed_hydraulic_pressure",60,"bar","experimental_condition","SI 1.1"),
    ("temperature",23,"C","experimental_condition","SI 1.1"),
    ("temperature_tolerance",1,"C","experimental_condition","SI 1.1"),
    ("crossflow_rate",3,"L/min","experimental_condition","SI 1.1"),
    ("cell_width",5,"cm","apparatus","SI 1.1"),("cell_length",8.5,"cm","apparatus","SI 1.1"),
    ("channel_height",1,"mm","apparatus","SI 1.1"),
    ("active_area_per_cell",42.5,"cm^2","apparatus","SI 1.1"),
    ("number_of_cells",3,"count","apparatus","SI 1.1"),
    ("precompaction_pressure",60,"bar","experimental_condition","SI 1.1"),
    ("precompaction_duration",7200,"s","experimental_condition","SI 1.1"),
    ("precompaction_fluid","DI_water","metadata","experimental_condition","SI 1.1"),
    ("TMP10_feed_salinity",61.11,"g/L","experimental_condition","SI 1.1"),
    ("TMP30_feed_salinity",37.84,"g/L","experimental_condition","SI 1.1"),
    ("TMP50_feed_salinity",13.01,"g/L","experimental_condition","SI 1.1"),
    ("TMP10_osmotic_pressure",50,"bar","derived_from_concentration","SI 1.1"),
    ("TMP30_osmotic_pressure",30,"bar","derived_from_concentration","SI 1.1"),
    ("TMP50_osmotic_pressure",10,"bar","derived_from_concentration","SI 1.1"),
    ("testing_sequences","high-to-low_TMP_and_low-to-high_TMP","protocol","experimental_condition","SI 1.1"),
    ("flush_pressure",10,"bar","experimental_condition","SI 1.1"),
    ("flush_duration",1800,"s","experimental_condition","SI 1.1"),
    ("flush_conductivity_target",10,"uS/cm","experimental_condition","SI 1.1"),
    ("SEM_measurements_per_image",5,"count","sample_count","SI 1.2"),
    ("MD_PA_thickness",15e-9,"m","MD_input","SI 2.1.1"),
    ("MD_crosslink_degree",0.87,"fraction","MD_input","SI 2.1.1"),
    ("MD_target_water_content",23,"wt_pct","MD_input","SI 2.1.2"),
    ("MD_graphene_piston_size",5e-9,"m","MD_input","SI 2.1.2"),
    ("MD_feed_reservoir_distance",6e-9,"m","MD_input","SI 2.1.2"),
    ("MD_permeate_reservoir_distance",3e-9,"m","MD_input","SI 2.1.2"),
    ("MD_feed_salinity",32,"g/L","MD_input","SI 2.1.3"),
    ("MD_target_water_density",1000,"kg/m^3","MD_input","SI 2.1.3"),
    ("PSD_probe_diameter",2.8e-10,"m","MD_input","SI 2.2.4"),
    ("EMD_duration",50e-9,"s","MD_input","SI 2.2.4"),
    ("NEMD_duration",150e-9,"s","MD_input","SI 2.2.4"),
    ("MD_equilibration_protocol","21-step","metadata","MD_input","SI 2.2.5"),
    ("MD_NVT_relaxation",500e-12,"s","MD_input","SI 2.2.5"),
    ("MD_temperature",300,"K","MD_input","SI 2.2.5"),
    ("MD_timestep",0.2e-15,"s","MD_input","SI 2.2.5"),
    ("MD_compressive_strain_target",0.30,"fraction","MD_input","SI 2.2.5"),
    ("MD_strain_rate_as_printed","10x8 s^-1 (ambiguous typography; likely 1e8)","metadata",
     "discrepancy_flag","SI 2.2.5"),
    ("compaction_at_50bar_TMP","up_to_0.30","fraction","direct_measurement","Abstract"),
    ("compaction_at_10bar_TMP","<0.10","fraction","direct_measurement","Abstract"),
    ("pressure_transition_effect","no_notable_change","qualitative","direct_measurement","Abstract"),
    ("irreversibility","PSU_irreversible_PA_recovers","qualitative","direct_measurement","Abstract"),
    ("flux_friction","contributes_to_deformation_of_both_layers","qualitative","direct_measurement","Abstract"),
    ("PROTOCOL_COMPARABILITY","NOT_equivalent_to_A/B/C/D:_TMP_via_osmotic_at_fixed_60bar_hydraulic",
     "metadata","comparability_note","SI 1.1")]:
    wu.append(row(source_doi=WU,dataset_id="Wu2025",membrane="TFC RO PA/PSU (BWRO,SWRO,handcast)",
        layer="composite/PA/PSU",geometry="planar",quantity=q,value=v,unit=u,
        classification=cl,figure_or_table=loc,pdf_page="SI",extraction_method="SI_user_uploaded_PDF"))
for pr in [10,20,30,60,90,120,150]:
    wu.append(row(source_doi=WU,dataset_id="Wu2025",membrane="MD PA film",layer="PA",
        geometry="NEMD",quantity="NEMD_applied_pressure",value=pr,unit="MPa",
        classification="MD_input",figure_or_table="SI 2.2.1",pdf_page="S4",
        extraction_method="SI_user_uploaded_PDF"))
w("wu2025.csv",wu)

# ===== XU: Table S1 (all params x 3 membranes) + S2 + S3 + Fig S5/S6 =====
xu=[]
S1=[("phi_cp0",0.10,0.10,0.10,"fraction","structural_input"),
    ("r_avg_cylindrical_pore",10e-6,10e-6,10e-6,"m","structural_input"),
    ("phi_f0_foam_porosity",0.60,0.60,0.60,"fraction","structural_input"),
    ("phi_t0_total_porosity",0.64,0.64,0.64,"fraction","structural_input"),
    ("foam_cell_diameter_d0",100e-9,100e-9,100e-9,"m","structural_input_estimated"),
    ("support_thickness_L_incl_PET",200e-6,200e-6,200e-6,"m","structural_input"),
    ("poisson_ratio_nu",0.050,0.050,0.050,"-","structural_input"),
    ("active_layer_thickness_h",200e-9,200e-9,200e-9,"m","structural_input"),
    ("creep_compliance_Dkv",6.40e-8,3.30e-8,5.0e-8,"Pa^-1","fitted"),
    ("response_time_tau0",1500,200,1800,"s","fitted"),
    ("foam_density_modulus_C1",1,1,1,"-","structural_input"),
    ("active_layer_permeance_Pa_over_h",6.0,1.32,1.0,"LMH/bar","input"),
    ("foam_permeability_coeff_Afp",1,1,1,"-","estimated")]
for q,nf,sw,bs,u,cl in S1:
    for mem,v in [("NF-90",nf),("SW-30",sw),("baseline",bs)]:
        xu.append(row(source_doi=XU,dataset_id="Xu2024",membrane=mem,layer="support",
            geometry="planar",quantity=q,value=v,unit=u,classification=cl,
            figure_or_table="Table S1",pdf_page="S18",extraction_method=EM))
for n,rel,err in [(36,0.7333,4.17),(100,0.7182,2.66),(400,0.7039,1.24),(1024,0.6990,0.75),
                  (4096,0.6952,0.36),(10000,0.6938,0.22),(40000,0.6925,0.10),(1000000,0.6916,0.00)]:
    xu.append(row(source_doi=XU,dataset_id="Xu2024",membrane="baseline",layer="support",
        geometry="planar",quantity=f"MC_convergence_n{n}_relative_permeance",value=rel,unit="-",
        uncertainty_SD=err,classification="numerical_convergence",figure_or_table="Table S2",
        pdf_page="S19",extraction_method=EM))
for q,v,note in [("P_cp_cylindrical_pore","50 to 1.3e5","Hagen-Poiseuille r^2/8mu; r=1-50um"),
                 ("P_fp_foam_polymer","7.8e-6 to 7.8e-2","Brace A_fp d^2 phi^3; d=10-5000nm"),
                 ("P_a_active_layer","2e-7 to 1e-6","PALS <=1nm/nonporous; Pa=permeance*h, h=200nm")]:
    xu.append(row(source_doi=XU,dataset_id="Xu2024",membrane="TFC generic",layer="support/active",
        geometry="planar",quantity=q,value=v,unit="L m^-1 h^-1 bar^-1",classification="derived_range",
        figure_or_table="Table S3",pdf_page="S20",extraction_method=EM))
for mem,dkv,tau,extra in [("EPS2",2.5e-8,36000,"phi_cp=0.189;L=27.5um;permeance=3.72"),
                          ("SWC4",2.5e-8,36000,"phi_cp=0.128;L=40um;permeance=1.42"),
                          ("NF-270",5.0e-8,600,"15bar;tau0=10min")]:
    for q,v,u in [("fitted_creep_compliance_Dkv",dkv,"Pa^-1"),("fitted_response_time_tau0",tau,"s")]:
        xu.append(row(source_doi=XU,dataset_id="Xu2024",membrane=mem,layer="support",geometry="planar",
            quantity=q,value=v,unit=u,classification="fitted",figure_or_table="Fig S5/S6c",
            pdf_page="S22-S23",extraction_method=EM))
    xu.append(row(source_doi=XU,dataset_id="Xu2024",membrane=mem,layer="support",geometry="planar",
        quantity="source_structural_params",value=extra,unit="metadata",
        classification="structural_input",figure_or_table="Fig S5/S6c",pdf_page="S22-S23",
        extraction_method=EM))
for q,v,cl in [("TMP_range_NF90","10,20,30","experimental_condition"),
               ("TMP_range_SW30","30-110","experimental_condition"),
               ("TMP_baseline",50,"experimental_condition"),
               ("interface_layer_thickness","<2h ~400nm","model_derived"),
               ("interface_layer_resistance_share_at_50bar","1pct_to_30pct","model_derived"),
               ("optimal_phi_f0",0.73,"model_derived"),
               ("MODEL_FORM_kelvin_voigt_recoverable",
                "SI_eq16-17_drop_D0_and_dashpot;sigma->0_gives_eps->0_and_porosity_recovery_NO_permanent_set",
                "model_form_verified"),
               ("DISCREPANCY_tau0_baseline","main_text_15min(900s)_vs_TableS1_1800s","discrepancy_flag"),
               ("SOURCE_ERROR_compliance_direction",
                "text_says_stiffer_with_larger_Dkv;Dkv_is_compliance_so_larger=softer","discrepancy_flag"),
               ("DISCREPANCY_validation_range","Fig3_text_70bar_vs_TableS1_SW30_30-110bar","discrepancy_flag")]:
    xu.append(row(source_doi=XU,dataset_id="Xu2024",membrane="baseline",layer="support",
        geometry="planar",quantity=q,value=v,unit="metadata" if cl!="experimental_condition" else "bar",
        classification=cl,figure_or_table="Table S1 / Fig 3 / SI eq16-17",pdf_page="S18",
        extraction_method=EM))
w("xu2024_model_parameters.csv",xu)

# ===== completeness audit =====
def quantities(name):
    return {r["quantity"] for r in csv.DictReader((P/name).open())}
fail=[]
qc=quantities("cai2026.csv")
for m in ["A","B","C"]:
    for q in ["water_flux","water_permeance","water_flux_recovery","water_permeance_recovery",
              "rejection_MgCl2","saltwater_flux_Na2SO4"]:
        if q not in qc: fail.append(f"cai missing {q}")
for q in ["PES_substrate_poisson_ratio","PSSPAH_skin_Young_modulus","critical_tensile_strain_skin"]:
    if q not in qc: fail.append(f"cai missing {q}")
qw=quantities("wu2025.csv")
for q in ["feed_hydraulic_pressure","TMP10_feed_salinity","precompaction_duration",
          "PROTOCOL_COMPARABILITY","NEMD_applied_pressure","MD_crosslink_degree"]:
    if q not in qw: fail.append(f"wu missing {q}")
qx=quantities("xu2024_model_parameters.csv")
for q in ["creep_compliance_Dkv","response_time_tau0","phi_f0_foam_porosity",
          "MC_convergence_n10000_relative_permeance","P_a_active_layer",
          "MODEL_FORM_kelvin_voigt_recoverable"]:
    if q not in qx: fail.append(f"xu missing {q}")
for n in ["cai2026.csv","wu2025.csv","xu2024_model_parameters.csv"]:
    rows=list(csv.reader((P/n).open()))
    assert all(len(r)==len(HDR) for r in rows), n
    print(f"OK {n}: {len(rows)-1} rows")
if fail:
    print("COMPLETENESS FAILED:"); [print("  "+f) for f in fail]; sys.exit(1)
print("COMPLETENESS AUDIT PASS — all required quantities present.")
