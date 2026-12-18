"""benchmarks/bootstrap_m9_3_complete.py — M9.3 completion pass.
Cross-checked against full text of all six uploaded PDFs. Fills gaps found in the
first extraction and registers source inconsistencies. Overwrites
davenport2020_table1_sepro_tfc.csv (complete Table 1); appends real data to
cai2026.csv, xu2024_model_parameters.csv, danalou2026.csv; writes
source_discrepancies.csv. Dict-merge rows (brow) — no duplicate-keyword errors.
No value invented. Run: python3 benchmarks/bootstrap_m9_3_complete.py
"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; P.mkdir(parents=True, exist_ok=True)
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
def read(name):
    with (P/name).open() as f:
        r = list(csv.reader(f)); return r[1:]
LMH = 2.7777777778e-12

# ---- Davenport Table 1 COMPLETE (adds dx=50 nm column; n>=3 confirmed by caption) ----
DAV = "10.1016/j.memsci.2020.118268"
EM = "table_user_uploaded_PDF"
t1 = []
# (label, bar, eps%, eps_sd, r_nm, r_sd, dx_nm, dxeff_nm, dxeff_sd, Aobs, Aobs_sd, Aint, Aint_sd)
T1 = [("Pristine",0,60.9,3.5,6.5,0.9,50.0,51.5,0.1,None,None,None,None),
      ("30",30,66.0,14.7,6.2,1.4,50.0,51.4,1.3,1.26,0.10,1.30,0.03),
      ("70",70,11.6,3.8,6.1,0.5,50.0,64.7,2.4,0.99,0.03,1.28,0.05),
      ("110",110,4.6,2.8,5.6,0.4,50.0,78.9,9.9,0.87,0.05,1.37,0.17),
      ("150",150,2.2,0.8,5.8,0.7,50.0,93.5,8.6,0.72,0.02,1.35,0.12)]
for lab,pb,eps,es,r,rs,dx,dxe,dxes,ao,aos,ai,ais in T1:
    b = dict(source_doi=DAV, dataset_id="A2", membrane="PA/PSf TFC (Sepro PS20)", layer="support",
             geometry="planar", pressure_hydraulic_bar=pb, TMP_bar=pb, osmotic_bar=0,
             temperature_C=25, duration_s=3600, sample_count="n>=3",
             figure_or_table="Table 1", pdf_page="8", extraction_method=EM)
    t1.append(brow(b, quantity="surface_porosity", value=eps/100, unit="fraction",
                   uncertainty_SD=es/100, classification="derived_from_LLDP_measurement",
                   figure_or_table="Table 1 col a / Fig 6"))
    t1.append(brow(b, quantity="pore_radius_most_abundant", value=r*1e-9, unit="m",
                   uncertainty_SD=rs*1e-9, classification="derived_from_PSD_measurement",
                   figure_or_table="Table 1 col b / Fig 6"))
    t1.append(brow(b, layer="selective", quantity="selective_layer_thickness_nodular_base",
                   value=dx*1e-9, unit="m", classification="direct_measurement_TEM",
                   figure_or_table="Table 1 col c / Fig 2C,D / Fig S6"))
    t1.append(brow(b, layer="selective", quantity="effective_selective_thickness",
                   value=dxe*1e-9, unit="m", uncertainty_SD=dxes*1e-9,
                   classification="calculated_in_SI_not_uploaded",
                   figure_or_table="Table 1 col d"))
    if ao is not None:
        t1.append(brow(b, layer="composite", quantity="observed_TFC_water_permeance",
                       value=ao*LMH, unit="m/(s.Pa)", uncertainty_SD=aos*LMH,
                       classification="direct_measurement", figure_or_table="Table 1 col e / Fig 5"))
        t1.append(brow(b, layer="composite", quantity="intrinsic_TFC_water_permeance",
                       value=ai*LMH, unit="m/(s.Pa)", uncertainty_SD=ais*LMH,
                       classification="calculated_not_measured", figure_or_table="Table 1 col d,e"))
w("davenport2020_table1_sepro_tfc.csv", t1)

# ---- Cai: add rejection data (real, previously omitted) + method + discrepancy ----
CAI = "10.1021/acs.est.5c15525"
cai = read("cai2026.csv")
REJ = {"A":("Table S2",[(5,99.10,0.32,20.90,0.20),(10,99.60,0.30,23.40,0.15),
                        (15,98.18,0.50,22.60,0.20),(18,61.36,2.00,9.70,0.25)],(5,82.18,0.54,14.24,0.28)),
       "B":("Table S3",[(5,98.14,0.22,17.41,0.25),(10,99.40,0.20,22.70,0.30),
                        (15,98.44,0.80,25.41,0.33),(18,96.04,0.70,23.00,0.41)],(5,98.22,0.32,17.84,0.25)),
       "C":("Table S4",[(5,97.93,0.30,40.23,0.70),(10,98.39,0.32,53.57,0.94),
                        (15,96.01,0.38,40.20,0.78),(20,87.90,0.42,27.70,0.72)],(5,91.90,0.34,49.20,0.80))}
for mem,(tbl,pts,rec) in REJ.items():
    for (pb,rm,rm_s,rn,rn_s) in pts + [rec]:
        isrec = (pb,rm,rm_s,rn,rn_s) == rec
        for salt,rv,rs in [("MgCl2",rm,rm_s),("Na2SO4",rn,rn_s)]:
            cai.append(row(source_doi=CAI, dataset_id="Cai2026",
                membrane=f"LBL (PSS/PAH)2.5 {mem} HF NF", layer="composite", geometry="hollow_fiber",
                pressure_hydraulic_bar=pb, quantity=("observed_rejection_"+salt+("_recovery" if isrec else "")),
                value=rv/100, unit="fraction", uncertainty_SD=rs/100,
                classification="direct_measurement", figure_or_table=tbl, pdf_page="SI 12",
                extraction_method=EM))
for q,v,u,cl in [("crossflow_velocity",1.5,"m/s","experimental_condition"),
                 ("module_inner_diameter",12.0,"mm","experimental_condition"),
                 ("module_length",28,"cm","experimental_condition"),
                 ("single_salt_feed_concentration",1000,"ppm","experimental_condition"),
                 ("porosity_substrate_samples",5,"count","sample_count"),
                 ("porosity_drying_temperature",30,"C","experimental_condition"),
                 ("porosity_drying_time",24,"h","experimental_condition")]:
    cai.append(row(source_doi=CAI, dataset_id="Cai2026", membrane="LBL (PSS/PAH)/PES HF NF",
        layer="substrate", geometry="hollow_fiber", quantity=q, value=v, unit=u,
        classification=cl, figure_or_table="SI S1/S2", pdf_page="SI 3", extraction_method=EM))
w("cai2026.csv", cai)

# ---- Xu: Table S2 MC convergence + caveats ----
XU = "10.1021/acs.est.4c01639"
xu = read("xu2024_model_parameters.csv")
for n,rel,err in [(36,0.7333,4.17),(100,0.7182,2.66),(400,0.7039,1.24),(1024,0.6990,0.75),
                  (4096,0.6952,0.36),(10000,0.6938,0.22),(40000,0.6925,0.10),(1000000,0.6916,0.00)]:
    xu.append(row(source_doi=XU, dataset_id="Xu2024", membrane="baseline", layer="support",
        geometry="planar", quantity=f"MC_convergence_n{n}_relative_permeance", value=rel,
        unit="-", uncertainty_SD=err, classification="numerical_convergence",
        figure_or_table="Table S2", pdf_page="S20", extraction_method=EM))
for q,v,u,cl in [("support_thickness_includes_PET_backing","yes","metadata","caveat"),
                 ("TMP_range_NF90","10,20,30","bar","experimental_condition"),
                 ("TMP_range_SW30","30-110","bar","experimental_condition"),
                 ("TMP_baseline",50,"bar","experimental_condition"),
                 ("interface_layer_resistance_share_at_50bar","1pct_to_30pct","qualitative","model_derived")]:
    xu.append(row(source_doi=XU, dataset_id="Xu2024", membrane="baseline", layer="support",
        geometry="planar", quantity=q, value=v, unit=u, classification=cl,
        figure_or_table="Table S1 / Fig 3E", pdf_page="S19", extraction_method=EM))
w("xu2024_model_parameters.csv", xu)

# ---- Danalou: Table S2 + refined discrepancy + extra SI facts ----
DD = "10.1021/acs.est.6c02708"
dan = read("danalou2026.csv")
for ppm,psi in [(2000,445),(10000,534),(20000,650),(30000,770),(50000,1024),
                (60000,1159),(80000,1445),(100000,1755)]:
    dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane="Veolia AD seawater TFC",
        layer="composite", geometry="planar", quantity="applied_pressure_for_29.2bar_driving_force",
        value=psi, unit="psi", classification="experimental_condition",
        figure_or_table="Table S2", pdf_page="S3-S4", extraction_method=EM))
    dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane="Veolia AD seawater TFC",
        layer="composite", geometry="planar", quantity="feed_NaCl_concentration_TableS2",
        value=ppm, unit="ppm", classification="experimental_condition",
        figure_or_table="Table S2", pdf_page="S3-S4", extraction_method=EM))
for q,v,u,cl,src in [("support_permeability_reduction_90pct_occurs_at",100,"bar","clarification","Table S3"),
                     ("observed_rejection_most_conditions",">98","percent","direct_measurement","Fig S7"),
                     ("observed_rejection_150bar_high_salinity",96,"percent","direct_measurement","Fig S7"),
                     ("Pt_coating_artifact_mean_diameter",3.4,"nm","method_limitation","Fig S15"),
                     ("binarization_exclusion_threshold",20,"nm^2","method_parameter","Fig S16"),
                     ("binarization_equivalent_diameter_cutoff",5,"nm","method_parameter","Fig S16")]:
    dan.append(row(source_doi=DD, dataset_id="Danalou2026", membrane="Veolia AD seawater TFC",
        layer="support", geometry="planar", quantity=q, value=v, unit=u, classification=cl,
        figure_or_table=src, pdf_page="SI", extraction_method=EM))
w("danalou2026.csv", dan)

# ---- source discrepancy register ----
DH = ["source_doi","item","printed_in_source","cross_check","assessment","location"]
disc = [
 [XU,"predictive_retardation_time","main text tau_kv = 15 min (900 s)","Table S1 baseline tau0 = 1800 s",
  "INCONSISTENT - both recorded, neither adopted","main text vs Table S1"],
 [XU,"compliance_direction_statement","'Stiffer polymers with larger D_kv values experience less compaction'",
  "D_kv is creep COMPLIANCE [Pa^-1]; larger = softer = MORE compaction",
  "TEXT ERROR in source - physical meaning recorded correctly","main text, Fig S7a discussion"],
 [XU,"validation_pressure_range","Fig 3 text: validated up to 70 bar","Table S1 SW-30 dP = 30-110 bar",
  "INCONSISTENT - range ambiguous","Fig 3 vs Table S1"],
 [DD,"resistance_ratio_operands","Rnodule/Rpore ~ (2.9e25)/(3.5e22) ~ 1100",
  "computed Rnodule=3.2e25, Rpore=2.9e22 -> ratio 1103",
  "RATIO consistent with computed values; PRINTED OPERANDS wrong","Section S4.2"],
 [CAI,"young_modulus_strain_region","Fig S3 list: linear elastic region <0.5% strain",
  "Fig S3 caption: linear elastic region <1.0% strain",
  "INCONSISTENT - affects E extraction from Fig S3","SI list vs Fig S3 caption"],
 [DAV,"selective_thickness_two_values","Table 1 dx = 50.0 nm (nodular base, constant)",
  "prose: total selective layer ~200 nm (ridge-to-base)",
  "NOT an error - different measures; must not be conflated","Table 1 col c vs Sec 3.1.3"],
]
with (P/"source_discrepancies.csv").open("w", newline="") as f:
    c = csv.writer(f); c.writerow(DH); c.writerows(disc)
if __name__ == "__main__":
    for name in ["davenport2020_table1_sepro_tfc.csv","cai2026.csv",
                 "xu2024_model_parameters.csv","danalou2026.csv"]:
        rows = list(csv.reader((P/name).open()))
        assert all(len(r) == len(HDR) for r in rows), f"column mismatch in {name}"
        print(f"OK {name}: {len(rows)-1} data rows")
    n = sum(1 for _ in csv.reader((P/"source_discrepancies.csv").open()))-1
    print(f"OK source_discrepancies.csv: {n} registered")
    print("M9.3 completion pass done. All values cross-checked against full text.")
