"""benchmarks/calibration/a2_tier2_assessment.py — Tier-2 statistical assessment.
Reads only A2 Table 1 source. No fitted coefficient. No A1 data.
Quantifies test power, sign systematics, and chi^2 for A_int constancy.
Run: python3 benchmarks/calibration/a2_tier2_assessment.py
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
    v=(row.get(k) or "").strip()
    return float(v) if v else None

rows=list(csv.DictReader(SRC.open()))
comp=[]; pristine=None
for row in rows:
    e=f(row,"surface_porosity_mean_pct")/100; se=f(row,"surface_porosity_sd_pct")/100
    r=f(row,"modal_pore_radius_mean_nm"); sr=f(row,"modal_pore_radius_sd_nm")
    dx=f(row,"selective_layer_thickness_nm")
    d_rep=f(row,"reported_effective_thickness_nm"); d_sd=f(row,"reported_effective_thickness_sd_nm")
    d_rh=deff(dx,e,r); s_rh=sig_deff(e,se,r,sr)
    ao=f(row,"observed_TFC_permeance_LMH_bar"); ao_sd=f(row,"observed_TFC_permeance_sd_LMH_bar")
    rec=dict(state=row["state"],P=f(row,"compaction_pressure_bar"),e=e,r=r,dx=dx,
             d_rh=d_rh,d_rep=d_rep,d_sd=d_sd,s_rh=s_rh,
             rel_sd=d_sd/d_rep, ratio=d_rh/dx,
             diff_sd=(d_rh-d_rep)/d_sd, rel_diff=(d_rh-d_rep)/d_rep)
    if ao is not None:
        ai=ao*d_rh/dx
        rel=math.hypot(ao_sd/ao, s_rh/d_rh)
        rec.update(ai=ai, s_ai=ai*rel,
                   ai_rep=f(row,"reported_intrinsic_TFC_permeance_LMH_bar"),
                   ai_rep_sd=f(row,"reported_intrinsic_TFC_permeance_sd_LMH_bar"))
        comp.append(rec)
    else: pristine=rec
allr=([pristine] if pristine else [])+comp

print("="*78); print(" A2 TIER-2 ASSESSMENT — power, systematics, chi^2"); print("="*78)
print(f"\n{'state':<10}{'dx_eff/dx':>10}{'rep rel SD':>12}{'RH rel diff':>13}{'diff/SD':>10}")
for d in allr:
    print(f"{d['state']:<10}{d['ratio']:10.4f}{100*d['rel_sd']:11.2f}%"
          f"{100*d['rel_diff']:12.2f}%{d['diff_sd']:+10.3f}")

print("\n[1] Sign systematics (compacted rows)")
sg=[d["diff_sd"] for d in comp]
neg=sum(1 for x in sg if x<0)
print(f"  negative {neg}/{len(sg)}; all-same-sign probability under independence = {0.5**len(sg):.4f}")
print(f"  max relative under-prediction = {100*min(d['rel_diff'] for d in comp):.2f}%")
print("  Direction is systematic. Not a falsification (<=0.31 SD), but record it.")
print("  Candidate cause: R1=modal-radius mapping, or un-eliminated Eqs.5-6. SI not held.")

print("\n[2] Test power — where does the data constrain the geometry?")
lo=min(d["rel_sd"] for d in allr); hi=max(d["rel_sd"] for d in comp)
print(f"  tightest relative SD = {100*lo:.2f}%  (pristine)")
print(f"  loosest relative SD  = {100*hi:.2f}%  (high compaction)")
print(f"  constraint loosens by {hi/lo:.1f}x while dx_eff/dx grows "
      f"{max(d['ratio'] for d in comp)/min(d['ratio'] for d in allr):.2f}x")
for d in comp:
    print(f"    P={d['P']:.0f}: passes any model in "
          f"[{d['d_rep']-d['d_sd']:.1f}, {d['d_rep']+d['d_sd']:.1f}] nm")
print("  => discrimination is weakest where the path-lengthening effect is largest.")

print("\n[3] chi^2 for pressure-independent A_int (propagated uncertainties)")
w=[1/d["s_ai"]**2 for d in comp]; W=sum(w)
wm=sum(d["ai"]*wi for d,wi in zip(comp,w))/W
chi=sum(((d["ai"]-wm)/d["s_ai"])**2 for d in comp); dof=len(comp)-1
print(f"{'P':>5}{'A_int_RH':>11}{'sigma':>10}{'A_int_rep':>11}{'rep SD':>9}")
for d in comp:
    print(f"{d['P']:5.0f}{d['ai']:11.4f}{d['s_ai']:10.4f}{d['ai_rep']:11.2f}{d['ai_rep_sd']:9.2f}")
print(f"\n  weighted mean = {wm:.4f} LMH/bar")
print(f"  chi^2 = {chi:.4f}  dof = {dof}  chi^2/dof = {chi/dof:.4f}")
vals=[d["ai"] for d in comp]; m=sum(vals)/len(vals)
sd=math.sqrt(sum((v-m)**2 for v in vals)/dof)
print(f"  unweighted mean {m:.4f}, sample SD {sd:.4f}, CV {100*sd/m:.2f}%")
print(f"  typical sigma / observed scatter = {(sum(d['s_ai'] for d in comp)/len(comp))/sd:.1f}x")
print("  => CONSISTENT with constant A_int, but LOW-POWER: propagated uncertainties")
print("     greatly exceed the observed scatter. Not strong confirmation.")

with (OUT/"a2_tier2_assessment.csv").open("w",newline="") as h:
    wr=csv.writer(h)
    wr.writerow(["state","pressure_bar","dx_eff_over_dx","reported_rel_sd",
                 "RH_rel_diff","diff_in_reported_SD","A_int_RH","sigma_A_int",
                 "A_int_reported","reported_A_int_SD"])
    for d in allr:
        wr.writerow([d["state"],d["P"] if d["P"] is not None else "",d["ratio"],
                     d["rel_sd"],d["rel_diff"],d["diff_sd"],
                     d.get("ai",""),d.get("s_ai",""),d.get("ai_rep",""),d.get("ai_rep_sd","")])
    wr.writerow([]); wr.writerow(["weighted_mean",wm,"chi2",chi,"dof",dof,"chi2_per_dof",chi/dof])
print(f"\nWrote {(OUT/'a2_tier2_assessment.csv').relative_to(ROOT)}")
