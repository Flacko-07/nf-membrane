"""benchmarks/bootstrap_digitization.py — (re)build digitization manifests, input
templates, and the FIXED ingest/validate tools. Run: python3 benchmarks/bootstrap_digitization.py
Fixes: missing WPD tar no longer crashes; blank input writes nothing; validator
never reports PASS when data is absent."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
MD = ROOT/'research_data/metadata/digitization'; MD.mkdir(parents=True, exist_ok=True)
(ROOT/'research_data/raw/literature/davenport2020').mkdir(parents=True, exist_ok=True)

MAN = {
 'fig1b_permeance': {"figure":"Davenport_2020_Fig1B","dataset":"A1_SW30","pdf_page":5,
   "quantity":"SW30_steady_state_water_permeance",
   "x_axis":{"scale":"linear","unit":"bar","anchor_values":[50,150]},
   "y_axis":{"scale":"linear","side":"left","unit":"LMH/bar","anchor_values":[0,2.5]},
   "expected_pressure_bar":[30,70,110,150],"pristine_is_separate_category":True,
   "series_color":"red","extract_error_bars":True},
 'fig1b_thickness': {"figure":"Davenport_2020_Fig1B","dataset":"A1_SW30","pdf_page":5,
   "quantity":"PSf_support_cross_sectional_thickness",
   "x_axis":{"scale":"linear","unit":"bar","anchor_values":[50,150]},
   "y_axis":{"scale":"linear","side":"right","unit":"um","anchor_values":[0,80]},
   "expected_pressure_bar":[30,70,110,150],"pristine_is_separate_category":True,
   "series_color":"blue","extract_error_bars":True},
 'fig5_support': {"figure":"Davenport_2020_Fig5","dataset":"A3_PSF_SUPPORT","pdf_page":7,
   "quantity":"support_layer_steady_state_water_permeability_coefficient",
   "measurement_pressure_bar":10,"compaction_duration_hours":1,
   "x_axis":{"scale":"linear","unit":"bar","anchor_values":[0,150]},
   "y_axis":{"scale":"linear","side":"right","unit":"LMH/bar","anchor_values":[0,400]},
   "expected_pressure_bar":[30,70,110,150],"series_color":"blue","extract_error_bars":True},
}
for k, v in MAN.items():
    (MD/(k+'.cal.json')).write_text(json.dumps(v, indent=2)+'\n')
    lines = ["pressure_bar,mean_value,upper_error,lower_error,label"]
    lines += [f"{p},,,," for p in v["expected_pressure_bar"]]
    if v.get("pristine_is_separate_category"): lines.append(",,,,pristine")
    (MD/(k+'.input.csv')).write_text("\n".join(lines)+"\n")

INGEST = '''"""benchmarks/ingest_wpd.py — ingest ALREADY-CALIBRATED WebPlotDigitizer values.
No re-calibration. Records provenance; separates pristine; symmetric SD only.
Exit: 0 ok, 2 no digitized data, 1 error."""
import argparse, csv, hashlib, json, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
HDR = ["pressure_bar","mean_value","upper_error","lower_error","plotted_SD",
       "error_bar_asymmetry","digitization_uncertainty","source_figure","source_page",
       "quantity","unit","series_color","measurement_pressure_bar",
       "compaction_duration_hours","classification","source_doi","pdf_sha256","wpd_tar_sha256"]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(65536), b""): h.update(c)
    return h.hexdigest()
def num(s):
    s = (s or "").strip()
    return float(s) if s else None
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True); ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--tar")
    ap.add_argument("--unc", type=float, default=0.05)
    ap.add_argument("--pdf", default=str(ROOT/"research_data/raw/10167258.pdf"))
    a = ap.parse_args()
    m = json.load(open(a.manifest))
    pdf_sha = sha(a.pdf) if pathlib.Path(a.pdf).exists() else "PDF_NOT_ARCHIVED"
    tar_sha = "NOT_PROVIDED"
    if a.tar:
        src = pathlib.Path(a.tar)
        dst = ROOT/"research_data/raw/literature/davenport2020"/src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists():
            if src.resolve() != dst.resolve(): shutil.copy2(src, dst)
            tar_sha = sha(dst)
        else:
            tar_sha = "WPD_TAR_NOT_ARCHIVED"
            print("WARNING: WPD project tar not found:", src)
            print("         recorded as WPD_TAR_NOT_ARCHIVED; archive it before publication.")
    rows = []; nblank = 0
    for r in csv.DictReader(open(a.input)):
        mean = num(r.get("mean_value"))
        if mean is None:
            nblank += 1; continue
        up = num(r.get("upper_error")); lo = num(r.get("lower_error"))
        label = (r.get("label") or "").strip(); pb = (r.get("pressure_bar") or "").strip()
        sd = ""; asym = ""
        if up is not None and lo is not None:
            asym = abs((up - mean) - (mean - lo))
            sd = (up - lo)/2 if asym <= 0.1*max(1e-9, (up - lo)) else ""
        cls = "pristine_reference" if label == "pristine" else "compacted_digitized"
        rows.append([pb, mean, up if up is not None else "", lo if lo is not None else "",
                     sd, asym, a.unc, m["figure"], m["pdf_page"], m["quantity"],
                     m["y_axis"]["unit"], m.get("series_color",""),
                     m.get("measurement_pressure_bar",""), m.get("compaction_duration_hours",""),
                     cls, "10.1016/j.memsci.2020.118268", pdf_sha, tar_sha])
    if not rows:
        print("NO DIGITIZED DATA in " + str(a.input) + " (" + str(nblank) + " blank rows). Nothing written.")
        print("Fill mean_value (and error caps) from WebPlotDigitizer first.")
        sys.exit(2)
    out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(HDR); w.writerows(rows)
    print("ingested " + str(len(rows)) + " rows -> " + out.name)
    print("  pdf_sha=" + pdf_sha[:8] + " tar_sha=" + tar_sha[:8] + " unc=" + str(a.unc))
if __name__ == "__main__": main()
'''

VALIDATE = '''"""benchmarks/validate_digitized.py — quality checks on digitized Davenport series.
SKIP IS NOT PASS. Exit 0 only if all three series exist AND every check passes.
Exit 2 = NOT READY (data absent). Exit 1 = checks failed."""
import argparse, csv, pathlib, sys
P = pathlib.Path(__file__).resolve().parents[1]/"research_data/processed"
SERIES = {
 "Fig1B permeance": "davenport2020_sw30_fig1b_permeance_digitized.csv",
 "Fig1B thickness": "davenport2020_sw30_fig1b_thickness_digitized.csv",
 "Fig5 support":    "davenport2020_fig5_support_permeance_digitized.csv",
}
ap = argparse.ArgumentParser(); ap.add_argument("--allow-partial", action="store_true")
A = ap.parse_args()
missing = []; failed = []; npass = 0
def check(name, cond, msg):
    global npass
    print(("PASS " if cond else "FAIL ") + name + "  " + str(msg))
    if cond: npass += 1
    else: failed.append(name)
def load(fn):
    p = P/fn
    if not p.exists(): return None
    rows = list(csv.DictReader(open(p)))
    return rows if rows else None
def at(rows, pb):
    for r in rows:
        if r["pressure_bar"] and abs(float(r["pressure_bar"]) - pb) < 1e-6:
            return float(r["mean_value"])
    return None
def series_pts(rows):
    v = [(float(r["pressure_bar"]), float(r["mean_value"])) for r in rows if r["pressure_bar"]]
    return sorted(v)
def decreasing(vals): return all(vals[i] > vals[i+1] for i in range(len(vals)-1))
data = {}
for name, fn in SERIES.items():
    r = load(fn)
    if r is None:
        missing.append(name); print("NOT READY  " + name + "  (no digitized data)")
    else: data[name] = r
if "Fig1B permeance" in data:
    r = data["Fig1B permeance"]; pts = series_pts(r); ys = [v for _, v in pts]
    check("perm 70bar~2.0", at(r,70) is not None and abs(at(r,70)-2.0) <= 0.1, at(r,70))
    check("perm 150bar~1.3", at(r,150) is not None and abs(at(r,150)-1.3) <= 0.1, at(r,150))
    check("perm decreasing", decreasing(ys), ys)
    check("perm within axis 0-2.5", all(0 < v <= 2.5 for v in ys), ys)
if "Fig1B thickness" in data:
    r = data["Fig1B thickness"]; pts = series_pts(r); ys = [v for _, v in pts]
    pr = [float(x["mean_value"]) for x in r if x["classification"] == "pristine_reference"]
    check("thickness pristine~63", bool(pr) and abs(pr[0]-63) <= 2, pr)
    check("thickness 150bar~26", at(r,150) is not None and abs(at(r,150)-26) <= 2, at(r,150))
    check("thickness decreasing", decreasing(ys), ys)
    check("thickness within axis 0-80", all(0 < v <= 80 for v in ys), ys)
if "Fig5 support" in data:
    r = data["Fig5 support"]; pts = series_pts(r); ys = [v for _, v in pts]
    check("Fig5 pressures 30/70/110/150", [p for p,_ in pts] == [30,70,110,150], [p for p,_ in pts])
    check("Fig5 decreasing", decreasing(ys), ys)
    check("Fig5 within axis 0-400", all(0 < v <= 400 for v in ys), ys)
print("")
print("checks passed: " + str(npass) + ", failed: " + str(len(failed)) + ", series missing: " + str(len(missing)))
if missing and not A.allow_partial:
    print("NOT READY — missing series: " + ", ".join(missing))
    print("Digitize in WebPlotDigitizer, fill the .input.csv, then ingest. M9.6 is BLOCKED.")
    sys.exit(2)
if failed:
    print("CHECKS FAILED: " + ", ".join(failed)); sys.exit(1)
print("ALL CHECKS PASS (" + str(len(data)) + "/3 series)" + (" [PARTIAL]" if missing else ""))
sys.exit(0)
'''
(ROOT/'benchmarks/ingest_wpd.py').write_text(INGEST)
(ROOT/'benchmarks/validate_digitized.py').write_text(VALIDATE)
if __name__ == "__main__":
    import py_compile
    for f in ('benchmarks/ingest_wpd.py','benchmarks/validate_digitized.py'):
        py_compile.compile(str(ROOT/f), doraise=True)
    for k in MAN:
        json.load(open(MD/(k+'.cal.json')))
        n = sum(1 for _ in open(MD/(k+'.input.csv'))) - 1
        print("OK " + k + ": manifest valid, input template " + str(n) + " rows")
    print("OK ingest_wpd.py + validate_digitized.py compile")
