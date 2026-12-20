"""Build the M17 evidence tables and download explicitly licensed public files.

All measurement rows are transcribed from the source locations named in the
CSV. No plot digitization is performed. Repository and SI downloads are
limited to records with explicit CC licences and are hash-checked.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "research_data" / "m17"

SOURCES = [
    ["S01", "Pressure-dependent trends in water and salt permeability of polyamide membranes", "Mor Avidar; Ori Fridman; Liat Birnhack; Viatcheslav Freger; Razi Epsztein", "2026", "10.1016/j.seppur.2026.138301", "https://doi.org/10.1016/j.seppur.2026.138301", "Open access CC BY 4.0; full article inspected", "ScienceDirect article, sections 2.1-2.3, 3.1-3.2; Fig. 3; SI link", "Commercial FilmTec NF270 and SW30 flat sheet; water/salt pressure cycling; no raw data download; data on request"],
    ["S02", "Compaction of Pressure-Driven Water Treatment Membranes: Real-Time Quantification and Analysis", "Weijian Ding; Kexin Ma; Amy E. Childress", "2024", "10.1021/acs.est.4c05865", "https://doi.org/10.1021/acs.est.4c05865", "Open access CC BY-NC-ND 4.0; article inspected; SI separately deposited CC BY-NC 4.0 and downloaded", "Environ. Sci. Technol. 58(41), 18404-18413; methods 2.1-2.4; Figs. 2, 3, 6, 7; Supporting Information", "Commercial NF270 and SP475; dry compressive impedance/strain plus SEM; up to 330 psi"],
    ["S03", "Effects of hypochlorite exposure on morphology and trace organic contaminant rejection by NF/RO membranes", "Alexander Simon; Long D. Nghiem", "2014", "10.12989/mwt.2014.5.4.235", "https://doi.org/10.12989/mwt.2014.5.4.235", "Publisher PDF accessible; no repository raw data located", "Membrane and Water Treatment 5(4), 235-250; Table 2 and membrane characterisation methods", "Same-study comparative transport and morphology for NF270, NF90, ESPA2 and BW30; pressure differs for NF270"],
    ["S04", "Micro-to nano-scale characterisation of polyamide structures of the SW30HR RO membrane using advanced electron microscopy and stain tracers", "M. M. Kłosowski et al.", "2016", "10.1016/j.memsci.2016.07.063", "https://doi.org/10.1016/j.memsci.2016.07.063", "Accepted manuscript accessible from White Rose repository; publisher supplementary/raw 3D volume not located", "J. Membr. Sci. 520, 465-476; FIB-SEM Methods and Table 1; White Rose accepted manuscript", "SW30HR polyamide selective-layer morphology; dried/stained imaging, not loaded-state support morphology"],
    ["S05", "Ionization behavior of nanoporous polyamide membranes", "Cody L. Ritt; Jay R. Werber; Mengyi Wang; Zhongyue Yang; Yumeng Zhao; Heather J. Kulik; Menachem Elimelech", "2020", "10.1073/pnas.2008421117", "https://doi.org/10.1073/pnas.2008421117", "Open article; linked Zenodo record CC BY 4.0 and selected files downloaded", "PNAS 117(48), 30191-30200; Fig. 5 and Data Availability", "Commercial NF270 transport/swelling plus layered lab-made PIP membranes; do not transfer LIP-only measurements to NF270"],
    ["S06", "Ionization behavior of nanoporous polyamide membranes [dataset]", "Cody L. Ritt et al.", "2020", "10.5281/zenodo.3974975", "https://doi.org/10.5281/zenodo.3974975", "Open; CC BY 4.0; record API metadata and selected files downloaded with checksum verification", "Zenodo record 3974975; file-level checksums in downloaded_files.json", "Mixed collection contains both commercial NF270 and separately fabricated LIP specimens; file scope must be checked individually"],
    ["S07", "FilmTec NF270-440 Element Product Data Sheet", "DuPont Water Solutions", "2025", "", "https://www.dupont.com/content/dam/water/amer/us/en/water/public/documents/en/NF-FilmTec-NF270-440-PDS-45-D02827-en.pdf", "Manufacturer-reported specifications; public official product sheet; not independent validation", "Form 45-D02827-en Rev. 2, February 2025, typical properties and test conditions", "Element-level flow/rejection specification; not flat-sheet permeability or mechanical data"],
    ["S08", "FilmTec SW30HRLE-440 Element Product Data Sheet", "DuPont Water Solutions", "2026", "", "https://www.dupont.com/content/dam/water/amer/us/en/water/public/documents/en/RO-FilmTec-SW30HRLE-440-PDS-45-D00969-en.pdf", "Manufacturer-reported specifications; public official product sheet; not independent validation", "Form 45-D00969-en Rev. 5, March 2026, typical properties and standard conditions", "SW30HRLE-440 is not interchangeable with SW30 or SW30HR research specimens"],
    ["S09", "High-Pressure Nanofiltration for Brine Concentration: The Critical Role of Support-Layer Compaction", "Zhixing Yang; Yuanmiaoliang Chen; Menachem Elimelech; Zhangxin Wang", "2026", "10.1021/acs.est.6c05116", "https://doi.org/10.1021/acs.est.6c05116", "Publisher full article marked available to purchase; abstract inspected; supporting information public CC BY-NC 4.0 and downloaded", "Environ. Sci. Technol. 60(31), 22021-22032; abstract and SI Text S1-S7, Table S1-S2, Figures S1-S9", "SI identifies NF90 as PA over PSf and reports experimental NF270 support-layer validation at 20-60 bar, including SEM/porosity. Main article unavailable here; no SI plotted values digitized."],
    ["S10", "FilmTec product pages and published technical specifications (NF270 family)", "DuPont Water Solutions", "2025-2026", "", "https://www.dupont.com/products/filmtecnf270440.html", "Manufacturer-reported; accessed as product source", "Product page and S07 data sheet", "Commercial availability/specification evidence only"],
]

def write_csv(name: str, headers: list[str], rows: list[list[object]]) -> None:
    p = BASE / "processed" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(headers); w.writerows(rows)

def write_json(path: Path, value: object) -> None:
    """Write stable UTF-8/LF JSON across Windows and POSIX hosts."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, ensure_ascii=False)
        f.write("\n")

def fetch_bytes(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": "NF-Membrane-M17-evidence-collector/1.0"})
    with urlopen(req, timeout=60) as response:
        return response.read()

def validate_download(data: bytes, expected_md5: str, expected_size: int) -> tuple[str, str]:
    """Validate bytes against repository metadata and return MD5/SHA-256."""
    md5 = hashlib.md5(data).hexdigest()
    sha = hashlib.sha256(data).hexdigest()
    if len(data) != expected_size or md5.lower() != expected_md5.lower():
        raise ValueError("download size or MD5 does not match repository metadata")
    return md5, sha

def store_verified_download(dest: Path, data: bytes, expected_md5: str,
                            expected_size: int) -> tuple[bytes, str, str, str]:
    """Store only verified bytes; preserve an existing file or fail closed."""
    if dest.exists():
        existing = dest.read_bytes()
        try:
            md5, sha = validate_download(existing, expected_md5, expected_size)
        except ValueError as exc:
            raise RuntimeError(f"Refusing to overwrite existing file with different/corrupt bytes: {dest}") from exc
        return existing, md5, sha, "EXISTING_FILE_HASH_VERIFY_PASS"
    md5, sha = validate_download(data, expected_md5, expected_size)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return data, md5, sha, "DOWNLOAD_AND_HASH_VERIFY_PASS"

def main() -> None:
    (BASE / "raw" / "literature").mkdir(parents=True, exist_ok=True)
    (BASE / "raw" / "supplementary").mkdir(parents=True, exist_ok=True)
    (BASE / "raw" / "manufacturer").mkdir(parents=True, exist_ok=True)
    (BASE / "raw" / "datasets").mkdir(parents=True, exist_ok=True)
    (BASE / "metadata").mkdir(parents=True, exist_ok=True)

    source_headers = ["source_id", "title", "authors", "year", "doi", "stable_url", "access_license_status", "evidence_location", "scope_and_caveat"]
    write_csv("../metadata/source_register.csv", source_headers, SOURCES)

    candidates = [
      ["DuPont FilmTec NF270", "DuPont Water Solutions", "NF", "Piperazine-based semi-aromatic PA (manufacturer calls polypiperazine TFC)", "PSf support; polyester backing reported for exact NF270", 3, 3, 3, 3, 3, 2, 1, "Best evidence depth: product-specific compaction, aqueous pressure-dependent transport, public NF270-labelled dataset and manufacturer PDS. No loaded 3D support graph or matched same-state 3D transport labels. Commercial product is identified, but research-coupon source/lot procurement was not verified."],
      ["DuPont FilmTec NF90", "DuPont Water Solutions", "NF", "Aromatic PA (reported in comparative literature)", "PSf explicitly reported in 2026 supporting information", 2, 1, 3, 3, 3, 1, 1, "2026 SI includes NF90 support-layer analysis, pressure-compaction conditions, PEG rejection before/after, and fitted parameters; main article is purchase-restricted and no raw series was retrieved. Research-coupon source/lot procurement was not verified."],
      ["DuPont FilmTec BW30", "DuPont Water Solutions", "RO", "Aromatic PA TFC", "PSf support reported for product class; exact variant requires confirmation", 3, 1, 1, 2, 1, 1, 1, "Comparative transport data are available, but morphology and matched mechanical history are sparse. BW30 variants must not be conflated; research-coupon source/lot procurement was not verified."],
      ["DuPont FilmTec SW30HR", "DuPont Water Solutions", "RO", "Aromatic PA", "PSf support reported for SW30HR TFC", 2, 3, 1, 2, 1, 1, 1, "Strong selective-layer 3D FIB-SEM evidence and supporting morphology data; not loaded-state and not matched to transport. SW30 and SW30HRLE are distinct product identities; research-coupon source/lot procurement was not verified."],
      ["Hydranautics ESPA2", "Hydranautics / Nitto", "RO", "Aromatic PA TFC (comparative paper reports PA; detailed chemistry unknown)", "Not established from audited product-specific source", 2, 1, 0, 1, 0, 1, 1, "Same-study transport comparison exists; public evidence for support mechanics and pressure-conditioned morphology was not found in this search. Research-coupon source/lot procurement was not verified."],
      ["SUEZ SP475", "SUEZ / Veolia (as identified by 2024 study)", "RO", "PA TFC", "PSf support with PE backing (2024 study)", 1, 1, 3, 3, 2, 1, 1, "Strong compaction/creep evidence but weak public product-specific transport and morphology linkage; check present-day availability and exact product identity."],
    ]
    write_csv("membrane_candidates.csv", ["candidate", "manufacturer", "type", "pa_chemistry", "support", "transport_evidence_0to3", "morphology_evidence_0to3", "mechanical_evidence_0to3", "pressure_experiment_evidence_0to3", "supplementary_data_evidence_0to3", "cross_source_compatibility_evidence_0to3", "same_product_purchaseability_evidence_0to3", "assessment"], candidates)

    # Values are transcribed from tables, figure annotations, or article text;
    # unit conversions are formula-driven and do not infer membrane thickness.
    transport = []
    for name, val in [("NF270",12.1),("NF90",6.2),("ESPA2",3.7),("BW30",2.9)]:
        transport.append([name,"independent study permeance (paper calls it permeability)",str(val),"L m^-2 h^-1 bar^-1",f"{val*2.777777777777778e-12:.8g}","m Pa^-1 s^-1","DIRECT_MEASUREMENT","S03","Table 2", "20 mM NaCl + 1 mM CaCl2; pH 8; NF270 at 5 bar, other membranes at 10 bar; temperature/flow/sample n not stated in extracted Table 2; no SD shown", "No membrane-thickness normalization; treat as permeance despite source label 'permeability'."])
    transport.extend([
      ["NF270","NaCl rejection", "45.0", "%", "45.0", "%", "DIRECT_MEASUREMENT","S03","Table 2", "20 mM NaCl + 1 mM CaCl2; pH 8; 5 bar; sample n/SD not reported in table", "Not comparable to manufacturer MgSO4 element rejection."],
      ["NF90","NaCl rejection", "85.0", "%", "85.0", "%", "DIRECT_MEASUREMENT","S03","Table 2", "20 mM NaCl + 1 mM CaCl2; pH 8; 10 bar; sample n/SD not reported in table", "Different pressure from NF270 row."],
      ["ESPA2","NaCl rejection", "96.5", "%", "96.5", "%", "DIRECT_MEASUREMENT","S03","Table 2", "20 mM NaCl + 1 mM CaCl2; pH 8; 10 bar; sample n/SD not reported in table", "Specific product identity/lot not reported."],
      ["BW30","NaCl rejection", "97.7", "%", "97.7", "%", "DIRECT_MEASUREMENT","S03","Table 2", "20 mM NaCl + 1 mM CaCl2; pH 8; 10 bar; sample n/SD not reported in table", "Specific product variant/lot not reported."],
      ["NF270-440 element","permeate flow rate", "13,750", "US gal day^-1", "52", "m^3 day^-1", "MANUFACTURER_REPORTED","S07","Typical Properties table", "2,000 mg/L MgSO4; 70 psi (4.8 bar); 25 C; 15% recovery; 41 m2 element active area", "Element specification, not coupon flux/permeance; DuPont sales variation note applies."],
      ["SW30HRLE-440 element","permeate flow rate", "8,000", "US gal day^-1", "30.2", "m^3 day^-1", "MANUFACTURER_REPORTED","S08","Typical Properties table", "32,000 ppm NaCl + 5 ppm boron; 800 psi (55 bar); 25 C; pH 8; 8% recovery; 41 m2 active area", "Element flow, not coupon flux/permeance; distinct from SW30 and SW30HR."],
      ["SW30HRLE-440 element","stabilized salt rejection", "99.8", "% NaCl", "99.8", "% NaCl", "MANUFACTURER_REPORTED","S08","Typical Properties table", "32,000 ppm NaCl + 5 ppm boron; 800 psi (55 bar); 25 C; pH 8; 8% recovery; stabilized after 24-48 h", "Manufacturer specification, not independent validation."],
      ["NF270","irreversible water-permeability loss after compaction/cycling", "approximately 43", "% loss", "approximately 43", "% loss", "DERIVED_FROM_MEASUREMENTS","S01","Section 3.2, discussion of Fig. 3c; also abstract", "DI water transport study; overnight 40 bar compaction; pressure cycles; 25 C, pH 7, crossflow 0.266 m/s; specific independent coupon n not stated in inspected text", "Loss is reported from before/after pressure-conditioning permeability; not a direct mechanical strain."],
      ["SW30","irreversible water-permeability loss after compaction/cycling", "approximately 20", "% loss", "approximately 20", "% loss", "DERIVED_FROM_MEASUREMENTS","S01","Section 3.2, discussion of Fig. 3d; also abstract", "DI water transport study; overnight 40 bar compaction; pressure cycles; 25 C, pH 7, crossflow 0.266 m/s; specific independent coupon n not stated in inspected text", "SW30 is not automatically SW30HR or SW30HRLE."],
    ])
    write_csv("transport_measurements.csv", ["membrane_identity", "quantity", "original_value", "original_unit", "standardized_value", "standardized_unit", "evidence_class", "source_id", "location", "conditions_and_uncertainty", "notes"], transport)

    morph=[]
    for identity, state, total, total_sd, psf, pressure in [
      ("NF270","pristine",138,5,46,"1 psi preload / un-compacted SEM state"),
      ("NF270","compressed_80psi",116,2,41,"80 psi"),
      ("NF270","compressed_300psi",109,2,40,"300 psi"),
      ("SP475","pristine",133,2,50,"1 psi preload / un-compacted SEM state"),
      ("SP475","compressed_80psi",118,3,46,"80 psi"),
      ("SP475","compressed_300psi",104,4,43,"300 psi"),
    ]:
        morph.append([identity,"total composite thickness",state,str(total),"um",str(total),"um",str(total_sd),"um","DIRECT_MEASUREMENT","S02","NF270 Fig. 2d-f; SP475/RO Fig. 3d-f",pressure,"Thickness by ImageJ from SEM; six locations per sample, two extra images for representativeness; article does not state n for displayed SEM sample", "Figure reported values; dry tested membrane; do not interpret as hydrated operating thickness."])
        morph.append([identity,"polysulfone support-layer thickness",state,str(psf),"um",str(psf),"um","","","DIRECT_MEASUREMENT","S02","NF270 Fig. 2d-f; SP475/RO Fig. 3d-f",pressure,"Six SEM locations per sample; sample count for displayed cross section not reported", "PE backing and air-pocket contributions are separately shown; exact PA thickness is not separately resolved from the green PA+PSf band in reported relative bars."])
    for identity, value, pressure, figure in [("NF270",14,80,"Fig. 7a; impedance-compression comparison"),("SP475",19,300,"Fig. 7b; impedance-compression comparison")]:
        morph.append([identity,"whole-composite short-term compressive compaction",f"{pressure} psi, average",str(value),"%",str(value),"%","","","DIRECT_MEASUREMENT","S02",figure,f"{pressure} psi; 25 C; dry clamp measurement; 5 min figure trace (short-term method used 10 min pressure exposure)","4 repeated short-term experiments; source reports average; variance not tabulated for this figure", "Impedance-derived compaction proxy validated against mechanical strain/SEM; not wet hydraulic-state deformation."])
    write_csv("morphology_measurements.csv", ["membrane_identity","quantity","state","original_value","original_unit","standardized_value","standardized_unit","reported_sd","sd_unit","evidence_class","source_id","location","conditions","sample_count_and_uncertainty","notes"], morph)

    mechanics = [
      ["NF270","whole composite compaction","15.0","%","DIRECT_MEASUREMENT","S02","Fig. 4a / section 3.2.1", "First of 7 creep-recovery cycles; 80 psi; 24 h cycle; dry impedance method; sample-specific mean, number of independent samples not stated in inspected excerpt", "Cycle 1; 10.8% recovery and 4.2% irrevocable difference reported; not a constitutive modulus."],
      ["NF270","whole composite recovery","10.8","%","DIRECT_MEASUREMENT","S02","Fig. 4a / section 3.2.1", "First of 7 creep-recovery cycles; 80 psi; 24 h cycle; dry impedance method; independent n not stated", "Reported as recovered portion; keep separate from compaction."],
      ["NF270","irrevocable compaction","4.2","%","DERIVED_FROM_MEASUREMENTS","S02","Fig. 4a / section 3.2.1", "Difference after first cycle; 80 psi; dry impedance method; independent n not stated", "Reported as compaction minus recovery."],
      ["NF270","average irrevocable compaction","3","%","DERIVED_FROM_MEASUREMENTS","S02","Fig. 6a / section 3.2.2", "Stepwise 10-80 psi, 8 steps of 1 h; dry clamp, 25 C; sample count not stated", "Article reports average irrevocable compaction over incremental pressure sequence."],
      ["SP475","average irrevocable compaction","10","%","DERIVED_FROM_MEASUREMENTS","S02","Fig. 6b / section 3.2.2", "Steps 1-8 from 80-150 psi, then 200 and 250 psi; 1 h per step; dry clamp, 25 C; n not stated", "Article identifies RO as SP475 in methods; sample count not stated."],
      ["NF270","hysteresis maximum strain","2.7","%","DIRECT_MEASUREMENT","S02","SI Fig. S1, discussed p. 18411", "10 ramp/buckle cycles to 80 psi; dry mechanical analyzer; sample count not stated", "Average maximum strain, not tensile-derived modulus."],
      ["NF270","hysteresis irrevocable strain","2.2","%","DIRECT_MEASUREMENT","S02","SI Fig. S1, discussed p. 18411", "10 ramp/buckle cycles to 80 psi; dry mechanical analyzer; sample count not stated", "Average final residual strain."],
      ["SP475","hysteresis irrevocable strain","7.8","%","DIRECT_MEASUREMENT","S02","SI Fig. S2, discussed p. 18411", "10 ramp/buckle cycles to 200 psi; dry mechanical analyzer; sample count not stated", "Average final residual strain; pressure protocol differs from NF270."],
    ]
    write_csv("mechanical_measurements.csv", ["membrane_identity","quantity","original_value","original_unit","evidence_class","source_id","location","conditions_and_uncertainty","notes"], mechanics)

    conditions = [
      ["NF270; NF90; ESPA2; BW30","transport","20 mM NaCl + 1 mM CaCl2","pH 8","NF270 5 bar; NF90/ESPA2/BW30 10 bar","temperature not stated in extracted table","crossflow membrane filtration","S03 Table 2","same study but different pressures; no pressure matching across four products"],
      ["NF270","compaction SEM","dry specimen","25 C","80 and 300 psi","10 min pressure exposure in short-term test; SEM at six locations per sample","compression clamp + impedance; cryo-snap SEM","S02 methods/Fig. 2","independent sample count for SEM graph not stated"],
      ["SP475","compaction SEM","dry specimen","25 C","80 and 300 psi","10 min pressure exposure; SEM at six locations per sample","compression clamp + impedance; cryo-snap SEM","S02 methods/Fig. 3","SP475 identified as PA-PSf-PE; no wet transport paired at this same state"],
      ["NF270","pressure-cycle transport","DI water and 1 mM NaCl in NF-specific salt tests","25 C, pH 7","40 bar overnight compaction; 5-40 bar pressure steps","stabilize >=40 min at each step","custom crossflow cell, area 15.4 cm2, crossflow 0.266 m/s","S01 methods/Fig. 1/Fig. 3","raw observations on request, uncertainty shown as figure SD; n not stated in inspected text"],
      ["SW30","pressure-cycle transport","DI water and 50 mM NaCl in RO-specific salt tests","25 C, pH 7","40 bar overnight compaction; 5-40 bar pressure steps","stabilize >=40 min at each step","custom crossflow cell, area 15.4 cm2, crossflow 0.266 m/s","S01 methods/Fig. 1/Fig. 3","SW30 identity; do not transfer to SW30HR/HRLE"],
      ["NF270","high-pressure compaction / support morphology","DI water for compaction; PEG (200, 300, 400, 600 Da) for pore-size test","main article unavailable; exact SI test pH not confirmed","SI Figure S7: operating pressures 20-60 bar; SI Text S1 pore-size tests at 5 bar after 1 h DI-water precompaction","sampled after stable water flux in SI Text S1","custom crossflow system; details in SI; no raw points exposed as table","S09 supporting information Text S1 and Figure S7","Supporting-information results are public; plotted NF270 values not digitized; cannot infer exact coupon n from retrieved SI"],
      ["NF90","high-pressure compaction / support morphology","DI water compaction; PEG 200-600 Da rejection before/after compaction","main article unavailable; exact SI test pH not confirmed","SI Table S1 lists post-compaction salt tests after 20, 40, and 60 bar DI compaction; SI Fig. S4 includes 60 bar for 16 h and 24 h wet zero-pressure rest","SI gives 16 h compaction and 24 h rest protocol for irreversibility test","custom crossflow; NF90 TFC PA active layer over porous PSf support in SI Text S2","S09 supporting information Text S1-S2, Table S1, Figs. S3-S5","SI only; no raw data table for pressure-dependent support-thickness series inspected"],
      ["NF270-440","manufacturer element test","2,000 mg/L MgSO4","25 C","70 psi / 4.8 bar","15% recovery","spiral-wound element test specification","S07 Typical Properties","manufacturer-reported; no independently reported uncertainty"],
      ["SW30HRLE-440","manufacturer element test","32,000 ppm NaCl + 5 ppm boron; pH 8","25 C","800 psi / 55 bar","8% recovery","spiral-wound element test specification","S08 Typical Properties","manufacturer-reported; do not compare to coupon results as equivalent"],
    ]
    write_csv("experimental_conditions.csv", ["membrane_identity","test_type","feed","pH","pressure","temperature_duration","configuration","source_location","limitations"], conditions)

    source_map={row[0]:row for row in SOURCES}
    provenance=[]
    for fname in ("transport_measurements.csv","morphology_measurements.csv","mechanical_measurements.csv"):
        with (BASE/"processed"/fname).open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                sid=row.get("source_id",""); src=source_map.get(sid,[sid,"","","","","","","",""])
                provenance.append([fname,row.get("membrane_identity",""),row.get("quantity",""),sid,src[1],src[2],src[3],src[4],src[5],row.get("location",""),row.get("evidence_class",""),"Transcribed from the source table/figure/text. No graph digitization; conversions use the stated identity only."])
    write_csv("../metadata/measurement_provenance.csv", ["table","membrane_identity","quantity","source_id","source_title","authors","year","doi","stable_url","source_location","evidence_class","extraction_procedure"], provenance)

    missing = [
      ["M2 constitutive calibration","NF270; SP475; all candidates","Independent layer-resolved wet mechanical stress-strain curve and Poisson response","Not found; dry whole-composite compression does not identify M2 constituent moduli", "Critical"],
      ["Viscoelastic relaxation","NF270; SP475","Long-hold pressure/deformation histories paired with same-state water flux and recovery","Some dry creep/recovery evidence for NF270/SP475, but no wet transport coupling or identified layer parameters", "High"],
      ["Irreversible compaction","NF270; SP475; NF270/SW30 transport studies","Residual thickness and permeability after controlled unload/reload on the same coupon/lot","Partial evidence exists but states and methods differ across sources", "High"],
      ["Graph reconstruction","NF270; SW30HR","Pressure-matched 3D pore/support volume, segmentation uncertainty, connected network and interface","NF270 Zenodo contains labelled 2D/raw files; SW30HR has PA-layer FIB-SEM. No pressure-matched 3D support graph found", "Critical"],
      ["Tensorial GNN labels","All candidates","Directional aqueous K tensor measured on same morphology and deformation state","No independent directional tensor labels found", "Critical"],
      ["Continuum coupling","NF270 primary","F, loaded-state pore morphology, pressure and aqueous transport measured together","No single source combines all observables at same state", "Critical"],
      ["Experimental uncertainty/replication","All candidates","Independent coupons and lots, calibrated pressure/thickness/flux uncertainty, sample identifiers","Several papers do not report exact independent sample n or lot; manufacturer specs are not validation", "High"],
      ["Polyamide-support interface","NF270; SW30HR","Wet pressure-state interface/accessibility and morphology","No compatible measurement found", "High"],
      ["Pore size/porosity/connectivity/tortuosity","NF270; SW30HR","Same-state 3D support distributions, not PA-only or unrelated synthetic material","Only partial or method-specific morphology; no complete measured graph descriptors", "Critical"],
    ]
    write_csv("../metadata/missing_data_register.csv", ["requirement","candidate","needed_evidence","current_gap","priority"], missing)

    quality = [
      ["S01","A","Primary peer-reviewed full text, exact membrane identity, methods and conditions, error bars; raw data on request", "Strong pressure-dependent transport; weak direct layer attribution"],
      ["S02","A-","Primary peer-reviewed paper, exact NF270/SP475 identity, pressure/time, independent methods; some n absent", "Strong dry compaction/creep and layer SEM; no coupled wet transport"],
      ["S03","B+","Primary paper and table; same setup across four candidates; table pressure differs by candidate and uncertainty absent", "Useful candidate transport comparison; old and not pressure matched"],
      ["S04","A-","Primary microscopy paper with imaging resolutions and 3D PA reconstruction; not loaded state and support is not graph-labeled", "Strong SW30HR PA morphology, not hydraulic support graph"],
      ["S06","A repository / B+ model fit","CC BY dataset and file-level checksums; mixed commercial and LIP product scope", "Raw NF270-labelled images and tables; inspect each workbook/metadata before deriving product measurements"],
      ["S07-S08","C for independent validation","Official manufacturer product specifications with explicit standard test conditions", "Use for product selection and operating bounds only"],
      ["S09","B for abstract claims / A for SI provenance","Peer-reviewed ACS article; main paper purchase restricted; public CC BY-NC SI", "Abstract claims allowed; do not treat inaccessible full text as inspected"],
    ]
    write_csv("../metadata/data_quality_assessment.csv", ["source_id","grade","basis","scope_limit"], quality)

    dataset_audit = [
      ["zenodo_3974975", "NF270 - wet.bmp", "BMP image, 7.3 MB", "NF270-labeled wet image in S06 record", "Downloaded, hash verified; no pressure/state metadata in filename", "Not quantitatively interpreted or converted to graph"],
      ["zenodo_3974975", "NF270.tif", "TIFF image, 377 kB", "NF270-labeled microscopy/image file in S06 record", "Downloaded, hash verified; exact imaging modality/scale cannot be inferred from filename alone", "Not treated as 3D or loaded-state morphology"],
      ["zenodo_3974975", "NF Membrane Pore Size - NF270.xls", "XLS workbook", "File name labels an NF270 pore-size dataset; workbook has five tabs including MWCO data", "Downloaded, hash verified; per-tab specimen/protocol/figure mapping not confirmed", "No pore-size values copied into canonical measurement CSV"],
      ["zenodo_3974975", "Permselectivity of NF270.xlsx", "XLSX workbook; NF270 sheet", "Contains 2 mM and 20 mM labels, pH, rejection, pressure, osmotic pressure, flux and derived columns", "Downloaded and inspected; workbook rows list ΔP=10.3425 bar and Jw about 110-170 LMH, while S05 Fig. 5 salt tests describe fixed Jw=10 LMH. Difference is unresolved.", "Preserved as raw evidence; not merged into canonical CSV until the test identity is resolved"],
      ["figshare_27161529", "es4c05865_si_001.pdf", "PDF, 313010 bytes", "2024 NF270/SP475 supporting information", "Public CC BY-NC 4.0; MD5 and SHA-256 verified", "Hysteresis strain/impedance and SEM validation figures retained"],
      ["figshare_33086962", "es6c05116_si_001.pdf", "PDF, 1538456 bytes", "2026 NF90/NF270 support-compaction supporting information", "Public CC BY-NC 4.0; MD5 and SHA-256 verified", "SI only; main article remains purchase-restricted in this search"],
    ]
    write_csv("../metadata/raw_dataset_audit.csv", ["record_id","filename","format_size","recorded_scope","access_and_provenance_check","interpretation_status"], dataset_audit)

    search_log = [
      ["2026-12-20","Publisher and DOI searches","NF270 NF90 BW30 ESPA2 SW30HR SP475 commercial transport morphology compaction support layer","10 primary/official source records registered; candidate variants kept distinct"],
      ["2026-12-20","ACS/ScienceDirect/PubMed/open repository pages","NF270 pressure cycling; NF270/SP475 compaction; SW30HR FIB-SEM","Full texts and SI inspected where publicly accessible; no abstract treated as full-text evidence"],
      ["2026-12-20","Zenodo record API","record 3974975, DOI 10.5281/zenodo.3974975","License CC BY 4.0; selected files and checksums verified"],
      ["2026-12-20","ACS Figshare public API","10.1021/acs.est.4c05865.s001; 10.1021/acs.est.6c05116.s001","Two public supporting PDFs, CC BY-NC 4.0; hashes verified"],
      ["2026-12-20","Crossref API","DOI metadata checks","Requests rate-limited (HTTP 429); DOI/authors/year cross-checked on publisher pages; no Crossref API data downloaded"],
      ["2026-12-20","Scientific repository search","Zenodo, Figshare, Dryad, Mendeley Data, Dataverse, public GitHub","One relevant Zenodo record and two ACS Figshare records located; no additional product-matched 3D loaded morphology/transport deposit located in this bounded search"],
    ]
    write_csv("../metadata/search_log.csv", ["date_utc","channel","query_or_target","result"], search_log)

    # Public downloadable files: explicit repository/publisher license metadata
    # is retrieved live; MD5 from the public API is checked; SHA-256 is stored.
    downloads = []
    records = [("zenodo", "https://zenodo.org/api/records/3974975", "datasets/zenodo_3974975"),
               ("figshare", "https://api.figshare.com/v2/articles/27161529", "supplementary/figshare_27161529"),
               ("figshare", "https://api.figshare.com/v2/articles/33086962", "supplementary/figshare_33086962")]
    selections = {"zenodo": {"NF Membrane Pore Size - NF270.xls", "Permselectivity of NF270.xlsx", "NF270.tif", "NF270 - wet.bmp"}}
    for kind, api, rel in records:
        metadata = json.loads(urlopen(api, timeout=30).read().decode("utf-8"))
        if kind == "zenodo":
            items = metadata["files"]
            license_name = metadata.get("metadata", {}).get("license", {}).get("id")
            license_url = "https://creativecommons.org/licenses/by/4.0/"
            selected = selections[kind]
            files = [(x["key"], x["links"]["self"], x["checksum"].split(":")[-1], x["size"]) for x in items if x["key"] in selected]
            record_title = metadata["title"]
            record_doi = metadata["doi"]
        else:
            items = metadata["files"]
            license_name = metadata.get("license", {}).get("name")
            license_url = metadata.get("license", {}).get("url", "")
            files = [(x["name"], x["download_url"], x["computed_md5"], x["size"]) for x in items]
            record_title = metadata["title"]
            record_doi = metadata.get("doi", "")
        meta_path = BASE / "metadata" / ("zenodo_3974975_api_metadata.json" if kind == "zenodo" else f"figshare_{metadata['id']}_api_metadata.json")
        write_json(meta_path, metadata)
        if not files:
            raise RuntimeError(f"No files selected for {record_doi}")
        if not license_name or not license_url:
            raise RuntimeError(f"Missing explicit reuse-license metadata for {record_doi}; refusing download")
        for filename, url, expected_md5, expected_size in files:
            dest = BASE / "raw" / rel / filename
            data = dest.read_bytes() if dest.exists() else fetch_bytes(url)
            data, md5, sha, status = store_verified_download(dest, data, expected_md5, expected_size)
            downloads.append({"record_title":record_title,"record_doi":record_doi,"license":license_name,"license_url":license_url,
                "filename":str(dest.relative_to(BASE)).replace("\\","/"),"source_url":url,"size_bytes":len(data),
                "md5":md5,"sha256":sha,"verified_utc":datetime.now(timezone.utc).isoformat(),"status":status})
    (BASE/"manifests"/"downloaded_files.json").parent.mkdir(parents=True,exist_ok=True)
    write_json(BASE/"manifests"/"downloaded_files.json", downloads)
    with (BASE/"manifests"/"checksums.sha256").open("w",encoding="utf-8",newline="\n") as f:
        for x in downloads: f.write(f"{x['sha256']}  {x['filename']}\n")
    print(json.dumps({"sources":len(SOURCES),"candidates":len(candidates),"downloads":len(downloads),"database":str(BASE)},indent=2))

if __name__ == "__main__":
    main()
