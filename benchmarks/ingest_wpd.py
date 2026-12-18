"""benchmarks/ingest_wpd.py — ingest ALREADY-CALIBRATED WebPlotDigitizer values.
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
