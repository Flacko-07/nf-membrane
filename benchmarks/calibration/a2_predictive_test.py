"""benchmarks/calibration/a2_predictive_test.py — A2 non-circular predictive test.

Calibrate A_int from ONE pressure via Ramon-Hoek Eq.7 geometry, then PREDICT A_obs
at the remaining pressures from measured eps_s(P), r(P) only.
Zero free parameters at prediction time. Zero fitted geometric coefficients.
A2 only. No A1 data. No cross-dataset transfer.
Run: python3 benchmarks/calibration/a2_predictive_test.py
"""
import csv, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT/"research_data/processed/a2_table1_source.csv"
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)
if not SRC.exists(): raise SystemExit(f"BLOCKED: {SRC} absent")

def deff(dx,e,r): return dx + (1-e)*r*(math.sqrt(math.pi/(2*e))-1)
def sig_deff(e,se,r,sr):
    q=math.sqrt(math.pi/(2*e))
    return math.hypot(r*(-(q-1)-(1-e)*q/(2*e))*se, (1-e)*(q-1)*sr)
def f(row,k):
    v=(row.get(k) or "").strip(); return float(v) if v else None

rows=[]
for row in csv.DictReader(SRC.open()):
    ao=f(row,"observed_TFC_permeance_LMH_bar")
    if ao is None: continue                      # pristine has no A_obs
    e=f(row,"surface_porosity_mean_pct")/100; se=f(row,"surface_porosity_sd_pct")/100
    r=f(row,"modal_pore_radius_mean_nm");    sr=f(row,"modal_pore_radius_sd_nm")
    dx=f(row,"selective_layer_thickness_nm")
    rows.append(dict(P=f(row,"compaction_pressure_bar"), dx=dx, e=e, r=r,
                     d=deff(dx,e,r), sd=sig_deff(e,se,r,sr),
                     ao=ao, ao_sd=f(row,"observed_TFC_permeance_sd_LMH_bar")))
rows.sort(key=lambda d:d["P"])
if len(rows)<3: raise SystemExit(f"BLOCKED: only {len(rows)} usable A2 rows")

decline = max(d["ao"] for d in rows) - min(d["ao"] for d in rows)
print("="*78); print(" A2 PREDICTIVE TEST — one calibration point, rest predicted"); print("="*78)
print(f"Observed decline across A2 rows: {decline:.4f} LMH/bar")
print("Geometry: Ramon-Hoek Eq.7 from measured eps_s, r, dx. No fitted coefficient.")

summary=[]; allrows=[]
for c in rows:
    ai   = c["ao"]*c["d"]/c["dx"]
    s_ai = ai*math.hypot(c["ao_sd"]/c["ao"], c["sd"]/c["d"])
    print(f"\n--- calibrate at P={c['P']:.0f} bar: A_int = {ai:.4f} +/- {s_ai:.4f} LMH/bar")
    print(f"    {'P':>5} {'pred':>9} {'sig_pred':>9} {'meas':>8} {'sig_meas':>9} "
          f"{'diff':>9} {'diff/combSD':>12}")
    errs=[]; chi=0.0
    for t in rows:
        if t is c: continue
        pred = ai*t["dx"]/t["d"]
        s_p  = pred*math.hypot(s_ai/ai, t["sd"]/t["d"])
        comb = math.hypot(s_p, t["ao_sd"])
        diff = pred - t["ao"]; z = diff/comb
        errs.append(diff); chi += z*z
        print(f"    {t['P']:5.0f} {pred:9.4f} {s_p:9.4f} {t['ao']:8.2f} "
              f"{t['ao_sd']:9.2f} {diff:+9.4f} {z:+12.3f}")
        allrows.append([c["P"],t["P"],ai,s_ai,pred,s_p,t["ao"],t["ao_sd"],diff,z])
    rmse=math.sqrt(sum(e*e for e in errs)/len(errs))
    dof=len(errs)   # no free parameter at prediction time
    print(f"    RMSE = {rmse:.4f} LMH/bar = {100*rmse/decline:.1f}% of the observed decline")
    print(f"    chi^2 = {chi:.4f}  dof = {dof}  chi^2/dof = {chi/dof:.4f}")
    summary.append([c["P"],ai,s_ai,rmse,100*rmse/decline,chi,dof,chi/dof])

print("\n"+"="*78)
print(" ROBUSTNESS ACROSS CALIBRATION CHOICE")
print(f" {'cal P':>6} {'A_int':>9} {'RMSE':>9} {'% decline':>10} {'chi2/dof':>9}")
for s in summary:
    print(f" {s[0]:6.0f} {s[1]:9.4f} {s[3]:9.4f} {s[4]:9.1f}% {s[7]:9.4f}")
best=min(s[3] for s in summary); worst=max(s[3] for s in summary)
print(f"\n RMSE range {best:.4f}..{worst:.4f} LMH/bar "
      f"({100*best/decline:.1f}..{100*worst/decline:.1f}% of decline)")
print("\n INTERPRETATION")
print(" This is a PREDICTION, not a consistency check: A_int is fixed from one row,")
print(" the remaining permeances follow from measured porosity/radius geometry.")
print(" CAVEAT: propagated uncertainties are large at low eps_s, so chi^2/dof << 1")
print(" means LOW POWER, not strong confirmation. Report point accuracy AND weakness.")
print(" CAVEAT: Ramon-Hoek Eq.7 is a simplified square-array approximation; R1=modal")
print(" radius is a mapping assumption. A2 only; no A1 transfer; no fitted coefficient.")

with (OUT/"a2_predictive_test.csv").open("w",newline="") as h:
    w=csv.writer(h)
    w.writerow(["cal_pressure_bar","pred_pressure_bar","A_int_cal","sigma_A_int",
                "A_obs_pred","sigma_pred","A_obs_meas","sigma_meas","diff","diff_over_combSD"])
    w.writerows(allrows); w.writerow([])
    w.writerow(["cal_pressure_bar","A_int","sigma_A_int","RMSE","pct_of_decline",
                "chi2","dof","chi2_per_dof"])
    w.writerows(summary)
print(f"\nWrote {(OUT/'a2_predictive_test.csv').relative_to(ROOT)}")
