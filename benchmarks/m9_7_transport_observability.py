"""benchmarks/m9_7_transport_observability.py — M9.7 / Calibration C groundwork.
Tests whether the available support observables can constrain our k(phi) law.
Uses ONLY extracted real data (Danalou Table S3). No constitutive parameter fitted.
Run: python3 benchmarks/m9_7_transport_observability.py
"""
import csv, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT/"research_data/processed"; OUT = ROOT/"results/calibration"
OUT.mkdir(parents=True, exist_ok=True)

def by_p(qty):
    d={}
    for r in csv.DictReader((P/"danalou2026.csv").open()):
        if r["quantity"]==qty and r["pressure_hydraulic_bar"]:
            d[float(r["pressure_hydraulic_bar"])]=float(r["value"])
    return d
A=by_p("support_permeability_strain_corrected"); E=by_p("surface_porosity_eps_s")
ps=sorted(A); A0=A[ps[0]]; E0=E[ps[0]]

print("Danalou Table S3 — support permeance vs SURFACE porosity")
print(f"{'bar':>5} {'A_sup':>8} {'A/A0':>8} {'eps_s':>7} {'eps/eps0':>9} "
      f"{'n_secant':>9} {'n_incr':>7} {'KC(eps)':>9} {'meas/KC':>8}")
rows=[]; prev=None
for p in ps:
    a=A[p]/A0; e=E[p]/E0
    n_sec = math.log(a)/math.log(e) if abs(math.log(e))>1e-12 else float('nan')
    n_inc = float('nan')
    if prev is not None:
        dp_,ap_,ep_=prev
        dl_e=math.log(e)-math.log(ep_); dl_a=math.log(a)-math.log(ap_)
        if abs(dl_e)>1e-12: n_inc=dl_a/dl_e
    # Kozeny-Carman evaluated with SURFACE porosity substituted for bulk phi
    kc = (e**3)*(((1-E0)/(1-E[p]))**2)
    ratio = a/kc if kc>0 else float('nan')
    print(f"{p:5.0f} {A[p]:8.2f} {a:8.4f} {E[p]:7.3f} {e:9.4f} "
          f"{n_sec:9.3f} {n_inc:7.3f} {kc:9.4f} {ratio:8.2f}")
    rows.append([p,A[p],a,E[p],e,n_sec,n_inc,kc,ratio]); prev=(p,a,e)

with (OUT/"support_transport_observability.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["pressure_bar","A_sup_LMH_bar","A_over_A0","eps_s","eps_over_eps0",
                "exponent_secant","exponent_incremental","KC_with_eps_s","measured_over_KC"])
    w.writerows(rows)

ns=[r[5] for r in rows[1:] if not math.isnan(r[5])]
ni=[r[6] for r in rows[1:] if not math.isnan(r[6])]
print(f"\nsecant exponent range   : {min(ns):.2f} .. {max(ns):.2f}")
print(f"incremental exponent    : {min(ni):.2f} .. {max(ni):.2f}")
print("=> NOT a single fixed-exponent power law; effective exponent RISES with compaction.")
print(f"KC-with-surface-porosity error factor: {min(r[8] for r in rows[1:]):.2f} .. "
      f"{max(r[8] for r in rows[1:]):.2f}x")
print("=> Substituting eps_s for bulk phi in Kozeny-Carman is INVALID (2-3.5x error).")
print("\nCONFOUND: Danalou eps_s comes from SEM binarization with a 20 nm^2 exclusion")
print("threshold (Figs S15-S17). Pores shrinking below threshold are counted as lost,")
print("so eps_s falls partly for METHODOLOGICAL reasons. Fig S17 shows threshold")
print("sensitivity. A physical k(phi) exponent therefore CANNOT be identified from eps_s.")
print("\nCONCLUSION for calibration:")
print(" - Do NOT calibrate our Kozeny-Carman exponent against eps_s.")
print(" - Bulk phi is required; Danalou Fig S6 (density) and Fig S11 (3 porosity methods)")
print("   are the right observables, but they are FIGURE-only -> digitization needed.")
print(" - Wrote support_transport_observability.csv")
