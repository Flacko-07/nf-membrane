"""benchmarks/validate_digitized.py — quality checks on digitized Davenport series.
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
