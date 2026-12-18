"""benchmarks/bootstrap_m9_3_textextract.py — extract remaining TEXT-available data.
Adds: Cai Table S1 + salt fluxes; full Xu/Danalou equation registers; Wu exact NEMD
pressures; Davenport apparatus/method constants. NO figure-only values are generated.
Run: python3 benchmarks/bootstrap_m9_3_textextract.py"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; P.mkdir(parents=True, exist_ok=True)
HDR = ["source_doi","dataset_id","membrane","layer","geometry","pressure_hydraulic_bar","TMP_bar",
       "osmotic_bar","temperature_C","duration_s","quantity","value","unit","uncertainty_SD",
       "sample_count","classification","figure_or_table","pdf_page","extraction_method"]
def g(x): return f"{x:.10g}" if isinstance(x,float) else x
def row(**kw): return [g(kw.get(c,"")) for c in HDR]
def read(n):
    with (P/n).open() as f: return list(csv.reader(f))[1:]
def w(n, rows):
    with (P/n).open("w",newline="") as f:
        c=csv.writer(f); c.writerow(HDR); c.writerows(rows)
EM="direct_table_user_uploaded_PDF"
CAI="10.1021/acs.est.5c15525"; XU="10.1021/acs.est.4c01639"
DD="10.1021/acs.est.6c02708"; WU="10.1021/acs.est.5c02618"
DAV="10.1016/j.memsci.2020.118268"

# ---- Cai: saltwater fluxes (Tables S2-S4) ----
cai = read("cai2026.csv")
SALT = {"A":("Table S2",[(5,19.75,0.30,25.75,0.90),(10,46.8,1.40,56.8,1.00),
                         (15,127.51,1.70,138.24,1.20),(18,198.85,4.5,208.89,3.00)],
                        (5,33.87,1.00,45.54,0.45)),
        "B":("Table S3",[(5,23.98,0.05,25.89,0.53),(10,48.01,0.28,48.64,0.33),
                         (15,79.64,0.36,79.22,0.70),(18,99.92,2.00,112.94,2.21)],
                        (5,28.50,0.09,30.20,0.44)),
        "C":("Table S4",[(5,25.20,0.76,35.05,0.95),(10,69.30,1.00,73.30,1.40),
                         (15,112.50,2.38,115.95,5.00),(20,171.20,5.00,190.6,6.11)],
                        (5,35.25,0.60,40.9,0.80))}
for mem,(tbl,pts,rec) in SALT.items():
    for (pb,mg,mgs,na,nas) in pts+[rec]:
        isrec = (pb,mg,mgs,na,nas)==rec
        for salt,v,s in [("MgCl2",mg,mgs),("Na2SO4",na,nas)]:
            cai.append(row(source_doi=CAI,dataset_id="Cai2026",
                membrane=f"LBL (PSS/PAH)2.5 {mem} HF NF",layer="composite",geometry="hollow_fiber",
                pressure_hydraulic_bar=pb,
                quantity="saltwater_flux_"+salt+("_recovery" if isrec else ""),
                value=v,unit="LMH",uncertainty_SD=s,classification="direct_measurement",
                figure_or_table=tbl,pdf_page="SI 12",extraction_method=EM))
for sol,mw,sr in [("ethylene_glycol",62,2.0),("glycerol",92,2.6),("xylose",150,3.2),
                  ("glucose",180,3.6),("sucrose",342,4.6),("raffinose",504,5.7),
                  ("alpha_cyclodextrin",991,7.7)]:
    cai.append(row(source_doi=CAI,dataset_id="Cai2026",membrane="solute reference",layer="n/a",
        geometry="n/a",quantity="MW_"+sol,value=mw,unit="g/mol",classification="literature_reference",
        figure_or_table="Table S1",pdf_page="SI 11",extraction_method=EM))
    cai.append(row(source_doi=CAI,dataset_id="Cai2026",membrane="solute reference",layer="n/a",
        geometry="n/a",quantity="Stokes_radius_"+sol,value=sr*1e-10,unit="m",
        classification="literature_reference",figure_or_table="Table S1",pdf_page="SI 11",
        extraction_method=EM))
w("cai2026.csv", cai)

# ---- Wu: exact NEMD pressure list ----
wu = read("wu2025.csv")
for p in [10,20,30,60,90,120,150]:
    wu.append(row(source_doi=WU,dataset_id="Wu2025",membrane="MD PA film",layer="PA",
        geometry="NEMD",quantity="NEMD_applied_pressure",value=p,unit="MPa",
        classification="MD_input",figure_or_table="SI 2.2.1",pdf_page="S4",
        extraction_method="SI_user_uploaded_PDF"))
w("wu2025.csv", wu)

# ---- Davenport apparatus / method constants (prose only) ----
dav=[]
for q,v,u,cl,loc in [
    ("crossflow_velocity",0.33,"m/s","experimental_condition","Sec 2.2.1"),
    ("temperature",25,"C","experimental_condition","Sec 2.2.1"),
    ("pressurization_rate",10,"bar/s","experimental_condition","Sec 2.2.2"),
    ("compaction_duration",3600,"s","experimental_condition","Sec 2.2.2"),
    ("feed_channel_length",0.077,"m","apparatus","Sec 2.2.1"),
    ("feed_channel_width",0.025,"m","apparatus","Sec 2.2.1"),
    ("feed_channel_height",0.003,"m","apparatus","Sec 2.2.1"),
    ("support_flux_at_150bar_approx",1500,"LMH","reported_approximate","Sec 2.2.2"),
    ("support_permeability_measurement_pressure",10,"bar","experimental_condition","Sec 2.2.2"),
    ("LLDP_interfacial_tension",1.7e-3,"N/m","method_parameter","Sec 2.6 Eq 1"),
    ("LLDP_max_pressure",6.9,"bar","method_parameter","Sec 2.6"),
    ("LLDP_lower_radius_limit",5.3e-9,"m","method_limitation","Fig 6 caption"),
    ("PA_density_PALS",1260,"kg/m^3","literature_input","Sec 2.4"),
    ("PALS_implantation_energy",1.0,"keV","method_parameter","Sec 2.4"),
    ("PALS_mean_implantation_depth",25e-9,"m","method_parameter","Sec 2.4"),
    ("pristine_free_volume_radius",0.246e-9,"m","direct_measurement","Sec 3.1.3"),
    ("selective_total_thickness_approx",200e-9,"m","direct_measurement_TEM","Sec 3.1.3"),
    ("nodular_base_thickness_approx",50e-9,"m","direct_measurement_TEM","Sec 3.1.3"),
    ("SEM_iridium_coating_thickness",8e-9,"m","method_parameter","Sec 2.3"),
    ("TEM_section_thickness",50e-9,"m","method_parameter","Sec 2.3"),
    ("recovery_bound_after_depressurization",0.2,"LMH/bar","reported_bound","Sec 3.1.2 / Fig S3"),
    ("time_to_steady_state_upper",3600,"s","reported_bound","Sec 3.1.1"),
    ("observation_window_no_creep",43200,"s","reported_bound","Sec 3.1.1 / Fig S2"),
    ("foam_modulus_scaling","E*/Es=(rho*/rho_s)^2","relation","model_Gibson_Ashby","Eq 4"),
    ("stacked_PSf_on_SW30_support_permeability","unchanged_after_compaction","qualitative",
     "direct_experiment","Fig 4B"),
    ("two_SW30_face_to_face","bottom_compacted_more","qualitative","direct_experiment","Fig 4A"),
]:
    dav.append(row(source_doi=DAV,dataset_id="A1/A3",membrane="SW30-XLE / Sepro PS20",
        layer="composite/support",geometry="planar",quantity=q,value=v,unit=u,
        classification=cl,figure_or_table=loc,pdf_page="main",
        extraction_method="prose_user_uploaded_PDF"))
w("davenport2020_constants.csv", dav)

# ---- Equation register: exact competing-model mathematics (for M9.6) ----
EQH=["source_doi","model","eq_id","expression_ascii","meaning","classification","location"]
eqs=[
 [XU,"Xu2024_KV","12","1-phi_f(t)=[1-phi_f(0)]/[1-eps(t)]^(1-2nu)","foam porosity vs strain","derived","SI eq 12"],
 [XU,"Xu2024_KV","16","D_sp(t)=D0+D_KV[1-exp(-t/tau)]+t/eta0","full solid-polymer creep compliance","constitutive","SI eq 16"],
 [XU,"Xu2024_KV","17","D_sp(t)=D_KV[1-exp(-t/tau)]","D0 and dashpot DROPPED -> pure Kelvin-Voigt","constitutive_assumption","SI eq 17"],
 [XU,"Xu2024_KV","18","E_fp/E_sp=C1*(rho_fp/rho_sp)^2","Gibson-Ashby foam modulus scaling","constitutive","SI eq 18"],
 [XU,"Xu2024_KV","20","D_fp(t)=D_sp(t)[1-phi_f(0)]^-2[1-eps(t)]^(2-4nu)","foam compliance","derived","SI eq 20"],
 [XU,"Xu2024_KV","22","eps(t)/sigma=D_sp(t)[1-phi_f(0)]^-2[1-eps(t)]^(2-4nu)","implicit strain equation","governing","SI eq 22"],
 [XU,"Xu2024_KV","27","D_m=D_fp/[1-phi_cp(0)(tau_m-1)/tau_m]","Handge tortuosity correction","constitutive","SI eq 27"],
 [XU,"Xu2024_KV","28","phi_cp(t)=1-[1-phi_cp(0)][1-D_fp*sigma]^(1-2nu)/[1-D_m*sigma]","cylindrical pore fraction","governing","SI eq 28"],
 [XU,"Xu2024_KV","force_balance","sigma=dP/(1-phi_cp)","support stress amplification","derived","SI S1.2"],
 [XU,"Xu2024_KV","29","P_cp,i=r_i^2/(8mu)","Hagen-Poiseuille cylindrical pore","transport","SI eq 29"],
 [XU,"Xu2024_KV","30","P_fp=A_fp*d_fp^2*phi_f^3","Brace foam permeability","transport","SI eq 30"],
 [XU,"Xu2024_KV","34","R_Wi=h_Ai/P_Ai+h_Fi/P_Fi+h_CPi/P_CPi","resistance in series along MRTP","transport","SI eq 34"],
 [XU,"Xu2024_KV","42","J_W=(1/n)*sum(J_Wi)","Monte Carlo flux average","transport","SI eq 42"],
 [XU,"Xu2024_KV","RECOVERABILITY","sigma->0 => eps->0 => phi_f->phi_f(0), phi_cp->phi_cp(0)",
  "NO permanent set: model fully recovers on unloading","derived_check","eqs 12,22,28"],
 [DD,"Danalou2026_coupled","S8","Permeance ~ S/delta","area-index over thickness scaling","transport","SI S4.1"],
 [DD,"Danalou2026_coupled","S9","R_nodule=delta_wall/(P_PA*S_nodule_1)","single nodule wall resistance","transport","SI S4.2"],
 [DD,"Danalou2026_coupled","S10","R_pore=8*mu*L/(pi*r_p^4)","single support pore resistance","transport","SI S4.2"],
 [DD,"Danalou2026_coupled","S12","A_smooth=(P_PA/delta_smooth)*S_smooth*K(eps_s)","smooth path w/ Ramon-Hoek penalty","transport","SI S4.3"],
 [DD,"Danalou2026_coupled","S13","A_nodule=(P_PA/delta_wall)*S_nodule","nodule path, NO K penalty","transport","SI S4.3"],
 [DD,"Danalou2026_coupled","S14","1/A_TFC=1/A_PA+1/A_Support_SC","series composite","transport","SI S4.3"],
 [DD,"Danalou2026_coupled","S15","1/A_closed1=1/A_nodule1+1/A_smoothbase1","disconnected nodule series path","transport","SI S4.5"],
 [DD,"Danalou2026_coupled","S18","N_nodules=S_nodule/S_nodule_1","nodule number density","derived","SI S4.5"],
 [DD,"Danalou2026_coupled","S19","A_PA_eff=A_smooth+N[(1-Q)A_nodule1+Q*A_closed1]","Q-weighted PA permeance","transport","SI S4.5"],
 [DD,"Danalou2026_coupled","S20","1/A_TFC_Q=1/A_PA_eff+1/A_Support_SC","composite with disconnection","transport","SI S4.5"],
]
with (P/"model_equations_register.csv").open("w",newline="") as f:
    c=csv.writer(f); c.writerow(EQH); c.writerows(eqs)

if __name__=="__main__":
    for n in ["cai2026.csv","wu2025.csv","davenport2020_constants.csv"]:
        rows=list(csv.reader((P/n).open()))
        assert all(len(r)==len(HDR) for r in rows), n
        print(f"OK {n}: {len(rows)-1} rows")
    ne=sum(1 for _ in csv.reader((P/"model_equations_register.csv").open()))-1
    print(f"OK model_equations_register.csv: {ne} equations")
    print("NOTE: figure-only values (Dav Fig1B intermediate / Fig5 blue / Fig6 PSD) NOT generated.")
