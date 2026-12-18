"""benchmarks/digitize_figure.py — reproducible figure digitisation (M9.3).
Does NOT invent data points. Converts USER-supplied pixel coordinates (e.g. from
WebPlotDigitizer) to physical values via axis calibration; archives the source PDF
and records SHA-256; propagates digitisation uncertainty; writes a provenance CSV.
Usage:
  python3 benchmarks/digitize_figure.py --selftest
  python3 benchmarks/digitize_figure.py --pdf fig.pdf --pixels px.csv --cal cal.json --out out.csv [--plot out.png]
cal.json: {"x":[{"px":p1,"val":v1},{"px":p2,"val":v2}],"x_log":false,
           "y":[{"px":p1,"val":v1},{"px":p2,"val":v2}],"y_log":false,
           "px_uncertainty":1.0,"figure":"Fig 1B","pdf_page":5,"source_doi":"...",
           "dataset_id":"A1","quantity":"...","unit":"..."}
Experimental SD is kept SEPARATE from digitisation uncertainty. No interpolation.
"""
import argparse, csv, hashlib, json, math, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()
def calibrate(pts, log):
    (p1, v1), (p2, v2) = pts
    if p1 == p2: raise ValueError("calibration pixels must differ")
    y1 = math.log10(v1) if log else v1; y2 = math.log10(v2) if log else v2
    a = (y2 - y1) / (p2 - p1); return a, y1 - a * p1
def to_phys(a, b, px, log):
    y = a * px + b; return (10.0 ** y) if log else y
def digitise(pdf, pixels, cal, out, plot=None):
    raw = ROOT / "research_data" / "raw"; raw.mkdir(parents=True, exist_ok=True)
    archived = raw / pathlib.Path(pdf).name
    if pathlib.Path(pdf).resolve() != archived.resolve(): shutil.copy2(pdf, archived)
    digest = sha256(archived)
    ax, bx = calibrate([(p["px"], p["val"]) for p in cal["x"]], cal.get("x_log", False))
    ay, by = calibrate([(p["px"], p["val"]) for p in cal["y"]], cal.get("y_log", False))
    pxu = float(cal.get("px_uncertainty", 1.0)); rows = []
    with open(pixels) as f:
        for r in csv.DictReader(f):
            pxx, pxy = float(r["pixel_x"]), float(r["pixel_y"])
            xv = to_phys(ax, bx, pxx, cal.get("x_log", False)); yv = to_phys(ay, by, pxy, cal.get("y_log", False))
            xu = abs(xv) * math.log(10) * abs(ax) * pxu if cal.get("x_log", False) else abs(ax) * pxu
            yu = abs(yv) * math.log(10) * abs(ay) * pxu if cal.get("y_log", False) else abs(ay) * pxu
            rows.append([cal.get("source_doi",""), cal.get("dataset_id",""), cal.get("figure",""), cal.get("pdf_page",""),
                         r.get("label",""), pxx, pxy, xv, yv, xu, yu, cal.get("quantity",""), cal.get("unit",""), "digitised", digest])
    hdr = ["source_doi","dataset_id","figure","pdf_page","label","pixel_x","pixel_y","x_physical","y_physical",
           "x_digitisation_uncertainty","y_digitisation_uncertainty","quantity","unit","classification","pdf_sha256"]
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
    print(f"archived {archived.name} sha256={digest[:16]}...; wrote {len(rows)} points -> {out}")
    if plot:
        try:
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
            plt.errorbar([r[7] for r in rows],[r[8] for r in rows],xerr=[r[9] for r in rows],yerr=[r[10] for r in rows],fmt="o",capsize=3)
            plt.xlabel(cal.get("x_label","x")); plt.ylabel(cal.get("y_label","y"))
            plt.title(f"{cal.get('figure','')} (digitised; sha256 {digest[:8]})"); plt.tight_layout(); plt.savefig(plot, dpi=150)
            print(f"verification plot -> {plot}")
        except ImportError: print("matplotlib absent; plot skipped (CSV written)")
    return digest
def selftest():
    ax,bx = calibrate([(0,0),(100,10)], False); ay,by = calibrate([(0,0),(200,4)], False)
    assert abs(to_phys(ax,bx,50,False)-5.0) < 1e-12 and abs(to_phys(ay,by,100,False)-2.0) < 1e-12
    aL,bL = calibrate([(0,1),(100,100)], True); assert abs(to_phys(aL,bL,50,True)-10.0) < 1e-9
    print("selftest PASS: affine + log calibration correct (synthetic tool test, NOT data)")
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf"); ap.add_argument("--pixels"); ap.add_argument("--cal"); ap.add_argument("--out")
    ap.add_argument("--plot"); ap.add_argument("--selftest", action="store_true"); a = ap.parse_args()
    if a.selftest: selftest(); sys.exit(0)
    if not all([a.pdf, a.pixels, a.cal, a.out]): ap.error("--pdf --pixels --cal --out required (or --selftest)")
    digitise(a.pdf, a.pixels, json.load(open(a.cal)), a.out, a.plot)
