"""benchmarks/m9_7_pore_closure_check.py — M9.7 / Calibration C.
Cross-checks Hagen-Poiseuille + surface-porosity closure against the INDEPENDENTLY
measured 41% pore constriction (Danalou SI S4.2). Reads only extracted real data.
No parameter fitted. Run: python3 benchmarks/m9_7_pore_closure_check.py
"""
import csv, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; OUT = ROOT/"results/calibration"
OUT.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader((P/"danalou2026.csv").open()))
def by_p(q):
    return {float(r["pressure_hydraulic_bar"]): float(r["value"])
            for r in rows if r["quantity"]==q and r["pressure_hydraulic_bar"]}
def scal(q):
    for r in rows:
        if r["quantity"]==q and r["value"]: return float(r["value"])
    raise KeyError(q)
A=by_p("support_permeability_strain_corrected"); E=by_p("surface_porosity_eps_s")
r0=scal("uncompacted_support_pore_radius"); c150=scal("mean_pore_constriction_after_150bar")
Rp_fac=scal("R_pore_increase_factor_after_constriction")
ps=sorted(A); A0=A[ps[0]]; E0=E[ps[0]]

print("=== check 1: is the 41% constriction consistent with the 8.4x Rpore increase? ===")
pred=(1.0/(1.0-c150))**4
print(f"  R_pore ~ r^-4  =>  (1/(1-{c150:.2f}))^4 = {pred:.2f}   published = {Rp_fac:.2f}")
ok1 = abs(pred-Rp_fac)/Rp_fac < 0.05
print(f"  {'CONSISTENT' if ok1 else 'INCONSISTENT'} (rel diff {abs(pred-Rp_fac)/Rp_fac:.3f})")

print("\n=== check 2: constriction INFERRED from A_SC and eps_s (k = eps_s*r^2/8) ===")
print(f"{'bar':>5} {'A/A0':>8} {'eps/eps0':>9} {'(r/r0)^2':>9} {'r/r0':>7} "
      f"{'constriction%':>13} {'r_inferred_nm':>13}")
out=[]; inferred={}
for p in ps:
    a=A[p]/A0; e=E[p]/E0; rr2=a/e; rr=math.sqrt(rr2); c=1-rr
    inferred[p]=c
    print(f"{p:5.0f} {a:8.4f} {e:9.4f} {rr2:9.4f} {rr:7.4f} {100*c:13.2f} {1e9*r0*rr:13.2f}")
    out.append([p,a,e,rr2,rr,100*c,1e9*r0*rr])

print("\n=== check 3: monotonicity vs the independent 150-bar measurement ===")
c100=inferred[max(p for p in ps if p<150)] if any(p<150 for p in ps) else None
print(f"  inferred constriction at {max(ps):.0f} bar = {100*inferred[max(ps)]:.2f}%")
print(f"  MEASURED constriction at 150 bar        = {100*c150:.2f}%")
bad = inferred[max(ps)] > c150
if bad:
    print("  *** PHYSICALLY INCONSISTENT: inferred constriction at LOWER pressure")
    print("      EXCEEDS the directly measured constriction at HIGHER pressure.")
    print("      => eps_s over-reports pore-area loss. Direction matches the known")
    print("         20 nm^2 binarization exclusion artifact (Figs S15-S17).")
else:
    print("  consistent ordering.")

with (OUT/"pore_closure_check.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["pressure_bar","A_over_A0","eps_over_eps0","r_over_r0_squared",
                "r_over_r0","inferred_constriction_pct","inferred_radius_nm"])
    w.writerows(out)
    w.writerow([150,"","", (1-c150)**2, 1-c150, 100*c150, 1e9*r0*(1-c150)])
print("\nWrote pore_closure_check.csv (last row = independent 150-bar measurement)")

# corrected identifiability data-budget statement
f=OUT/"identifiability_summary.csv"
existing=list(csv.reader(f.open())) if f.exists() else [["parameter","identifiable","reason"]]
existing += [
 ["DATA_BUDGET_correction","5 eps_s points (Davenport Table 1) + 4 A_sup points (Danalou Table S3)",
  "multi-point curves EXIST without digitization; earlier '2 endpoints only' was wrong"],
 ["k(phi)_exponent","NO_from_eps_s",
  "eps_s is SURFACE porosity; KC-with-eps_s errs 2.26-3.53x; inferred constriction "
  "contradicts measured 41%; binarization threshold confound"],
 ["bulk_phi","REQUIRES_FIGURE_DIGITIZATION",
  "Danalou Fig S6 (density) / Fig S11 (3 methods) + a solid-polymer density value"],
]
with f.open("w",newline="") as fh: csv.writer(fh).writerows(existing)
print("Updated identifiability_summary.csv with corrected data budget.")
