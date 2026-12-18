"""benchmarks/calibration/a2_mechanism_tier1.py — A2 self-contained mechanism study.

A2 = laboratory PA/PSf TFC on Sepro PS20 (Davenport 2020 Table 1).
Enforced: ONLY explicitly A2-labelled datasets are eligible. No A1 data enter the maths.
No fitted coefficient. No cross-dataset transfer.

Tier 1a: is calculated A_int = A_obs*(dx_eff/dx) approximately constant?
Tier 1b: can REPORTED A_int be reconciled with the calculated values?
Tier 2 : BLOCKED — independent derivation of dx_eff from measured eps_s, r, dx.
Mechanism validation: NOT ESTABLISHED by Tier 1 (dx_eff is itself calculated).

Run: python3 benchmarks/calibration/a2_mechanism_tier1.py
"""
import csv, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT/"research_data/processed"
OUT = ROOT/"results/calibration"; OUT.mkdir(parents=True, exist_ok=True)

def decimals(s):
    s = (s or "").strip()
    return len(s.split(".")[1]) if "." in s else 0
def half_last(s):
    return 0.5*10.0**(-decimals(s))

print("="*78)
print(" A2 MECHANISM STUDY — Tier 1 (A2-only enforced; no fitted bridge)")
print("="*78)

# ---- 1. Inventory with explicit provenance ----
print("\n[1] Inventory of research_data/processed/")
cands = []
for f in sorted(P.glob("*.csv")):
    with f.open(newline="", encoding="utf-8") as h:
        rd = csv.DictReader(h); cols = rd.fieldnames or []; rows = list(rd)
    ids = sorted({(r.get("dataset_id") or "").strip() for r in rows} - {""})
    if any(i.startswith("A1") for i in ids):      tag = "A1"
    elif any(i.startswith("A2") for i in ids):    tag = "A2"
    else:                                          tag = "unlabelled"
    print(f"  {f.name}  rows={len(rows)}  tag={tag}")
    print(f"      dataset_id: {ids if ids else '(none)'}")
    print(f"      cols: {cols}")
    cands.append((f, cols, rows, tag, ids))

# ---- 2. A2-ONLY selection; dx required ----
def find(cols, *pats):
    for c in cols:
        lc = c.strip().lower()
        if all(p in lc for p in pats): return c
    return None

need = {"pressure": ("pressure",), "A_obs": ("a_obs",), "dx_eff": ("dx_eff",),
        "A_int": ("a_int",), "eps_s": ("eps_s",)}
chosen = None
for f, cols, rows, tag, ids in cands:
    if tag != "A2":                       # unlabelled stays BLOCKED
        continue
    m = {k: find(cols, *p) for k, p in need.items()}
    m["dx"] = next((c for c in cols
                    if c.strip().lower() in {"dx","dx_nm","delta_x_nm"}), None)
    m["r"]  = next((c for c in cols
                    if c.strip().lower() in {"r","r_nm","radius_nm","pore_radius_nm"}), None)
    if all(m.get(k) for k in ("pressure","A_obs","dx_eff","dx")):
        chosen = (f, m, rows, ids); break

if chosen is None:
    print("\n[2] TIER 1 BLOCKED — no explicitly A2-labelled table carries")
    print("    pressure + A_obs + dx_eff + dx.")
    print("    Unlabelled files are NOT eligible until A2 provenance is established.")
    print("    Required source: Davenport 2020 Table 1 (A2, Sepro PS20 TFC).")
    sys.exit(1)

f, m, rows, ids = chosen
print(f"\n[2] Selected A2 source: {f.name}")
print(f"    dataset_id: {ids}")
for k, v in m.items(): print(f"      {k:9s} -> {v}")

# ---- 3. Complete-row validation ----
def raw(r, key):
    c = m.get(key)
    return (r.get(c) or "").strip() if c else ""
def num(r, key):
    s = raw(r, key)
    try: return float(s)
    except (TypeError, ValueError): return None

recs, skipped = [], 0
for r in rows:
    p, ao, dxe, dx = num(r,"pressure"), num(r,"A_obs"), num(r,"dx_eff"), num(r,"dx")
    if any(v is None for v in (p, ao, dxe, dx)) or dx <= 0:
        skipped += 1; continue
    recs.append(dict(P=p, A_obs=ao, dx_eff=dxe, dx=dx,
                     A_int_rep=num(r,"A_int"), eps_s=num(r,"eps_s"), r=num(r,"r"),
                     s_ao=raw(r,"A_obs"), s_dxe=raw(r,"dx_eff"), s_dx=raw(r,"dx")))
recs.sort(key=lambda d: d["P"])
print(f"\n[3] Complete rows: {len(recs)}   skipped (incomplete/dx<=0): {skipped}")
if len(recs) < 3:
    print(f"    TIER 1 BLOCKED: only {len(recs)} complete A2 rows; need >=3.")
    sys.exit(1)

# ---- 4. Tier 1a: A_int constancy + rounding propagation ----
print("\n[4] Tier 1a — A_int = A_obs * (dx_eff / dx), with rounding propagation")
print(f"    {'P(bar)':>7} {'A_obs':>8} {'dx':>7} {'dx_eff':>8} {'A_int_calc':>11} "
      f"{'A_int_rep':>10} {'diff':>9} {'round_rel%':>11}")
vals, out_rows, round_rels = [], [], []
for d in recs:
    ai = d["A_obs"]*d["dx_eff"]/d["dx"]
    vals.append(ai)
    rel = math.sqrt((half_last(d["s_ao"])/d["A_obs"])**2
                   + (half_last(d["s_dxe"])/d["dx_eff"])**2
                   + (half_last(d["s_dx"])/d["dx"])**2)
    round_rels.append(rel)
    rep = d["A_int_rep"]
    diff = (ai-rep) if rep is not None else None
    print(f"    {d['P']:7.0f} {d['A_obs']:8.4f} {d['dx']:7.2f} {d['dx_eff']:8.2f} "
          f"{ai:11.4f} " + (f"{rep:10.4f} {diff:+9.4f}" if rep is not None
                            else f"{'n/a':>10} {'n/a':>9}")
          + f" {100*rel:11.3f}")
    out_rows.append([d["P"], d["A_obs"], d["dx"], d["dx_eff"], ai,
                     rep if rep is not None else "",
                     d["eps_s"] if d["eps_s"] is not None else "",
                     d["r"] if d["r"] is not None else "", 100*rel])

n = len(vals); mean = sum(vals)/n
sd = math.sqrt(sum((v-mean)**2 for v in vals)/(n-1))
cv = 100*sd/mean
round_pct = 100*sum(round_rels)/n
print(f"\n    A_int calculated = {mean:.4f} +/- {sd:.4f} LMH/bar   CV = {cv:.2f}%   n = {n}")
print(f"    mean half-last-digit rounding uncertainty in A_int = {round_pct:.2f}% relative")
print(f"    (dx precision taken as reported; if dx is a nominal reference, this is an upper bound)")

# ---- 5. Tier 1b: reported vs calculated reconciliation ----
print("\n[5] Tier 1b — reconciliation of REPORTED A_int with calculated values")
reps = [(d["A_int_rep"], d["A_obs"]*d["dx_eff"]/d["dx"], rr)
        for d, rr in zip(recs, round_rels) if d["A_int_rep"] is not None]
if not reps:
    print("    No reported A_int column values — reconciliation NOT PERFORMED.")
else:
    worst = max(abs(a-b) for a,b,_ in reps)
    within = sum(1 for a,b,rr in reps if abs(a-b) <= 2*rr*max(abs(a),abs(b)))
    print(f"    rows compared: {len(reps)}   max |calc - reported| = {worst:.4f} LMH/bar")
    print(f"    within 2x propagated rounding: {within}/{len(reps)}")
    print("    Agreement supports that the reported column is the same derived quantity;")
    print("    it is NOT independent evidence for the geometric mechanism.")

# ---- 6. Pristine reference and monotonicity ----
print("\n[6] Surface-porosity behaviour")
pristine = [d for d in recs if d["P"] == 0 and d["eps_s"] is not None]
series   = [d for d in recs if d["P"] > 0 and d["eps_s"] is not None]
if pristine:
    e0 = pristine[0]["eps_s"]
    print(f"    pristine eps_s (read from dataset) = {e0:.4f}")
    if series:
        e1 = series[0]
        rel = (e1["eps_s"]-e0)/e0
        print(f"    lowest-pressure row P={e1['P']:.0f} bar eps_s={e1['eps_s']:.4f} "
              f"(change {100*rel:+.1f}%)")
        if e1["eps_s"] > e0:
            print("    OBSERVATION: eps_s INCREASES from pristine to the first compaction step.")
            print("    This is inconsistent with a simple monotone compaction->porosity map.")
            print("    Significance NOT established: requires uncertainty on eps_s, which is")
            print("    not asserted here. Do not conclude physical anomaly vs measurement variability.")
else:
    print("    Pristine row absent from the selected dataset — pristine comparison NOT PERFORMED.")
    print("    The project record cites eps_s,pristine = 0.609 (A2 Table 1); that value must be")
    print("    verified against the source before use. It is NOT inserted here.")
if len(series) >= 2:
    viol = [(series[i], series[i+1]) for i in range(len(series)-1)
            if series[i+1]["eps_s"] > series[i]["eps_s"]]
    print(f"    within-series monotonicity: " + ("NON-MONOTONE" if viol else "monotone non-increasing"))
    for a,b in viol:
        print(f"      P={a['P']:.0f} eps_s={a['eps_s']:.4f} -> P={b['P']:.0f} eps_s={b['eps_s']:.4f}")
else:
    print("    insufficient eps_s rows for a within-series monotonicity check.")

# ---- 7. Verdict (deliberately restrained) ----
print("\n"+"="*78)
SCREEN = 5.0
print(f" TIER 1a: CV = {cv:.2f}%  (provisional screening threshold {SCREEN}%; NOT a")
print("          physical law and NOT a statistical significance test)")
if cv < SCREEN:
    print("  Result: CONSISTENT WITH pressure-independent intrinsic permeance at the")
    print("          reported precision. Scatter is of the same order as the propagated")
    print(f"          reporting rounding ({round_pct:.2f}%).")
else:
    print("  Result: calculated A_int is NOT approximately constant at the reported precision.")
print("\n TIER 2: BLOCKED. dx_eff is a CALCULATED quantity in Table 1. Independent")
print("  reproduction from measured eps_s, r, dx requires the published geometric relation")
print("  (Davenport SI, or Ramon-Hoek 2012 doi 10.1016/j.memsci.2012.05.013). Neither held.")
print("  Do NOT fit a coefficient to dx_eff to close this gap.")
print("\n MECHANISM VALIDATION: NOT ESTABLISHED. Tier 1 tests internal consistency of a")
print("  table whose dx_eff is itself derived. It does not independently validate the")
print("  geometric path-lengthening mechanism.")
print("\n A2-only enforced. No A1 data read. No fitted bridge. No cross-dataset transfer.")

with (OUT/"a2_tier1_effective_thickness.csv").open("w", newline="", encoding="utf-8") as h:
    w = csv.writer(h)
    w.writerow(["pressure_bar","A_obs_LMH_bar","dx_nm","dx_eff_nm","A_int_calculated",
                "A_int_reported","eps_s","pore_radius_nm","rounding_rel_pct"])
    w.writerows(out_rows)
    w.writerow([])
    w.writerow(["A_int_mean",mean,"A_int_sd",sd,"CV_pct",cv,"n",n,
                "mean_rounding_rel_pct",round_pct])
    w.writerow(["source_file",f.name,"dataset_id",";".join(ids)])
print(f"\nWrote {(OUT/'a2_tier1_effective_thickness.csv').relative_to(ROOT)}")
