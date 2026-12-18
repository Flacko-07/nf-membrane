"""benchmarks/calibration/a1_coupled_transport.py — M9.13 A1-Only Audit.
Reads A1 composite permeance (Fig 1B red), A1 support thickness (Fig 1B blue),
and checks the provenance of the support permeability data (Fig 5).
Run: python3 benchmarks/calibration/a1_coupled_transport.py
"""
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / "research_data/processed"
OUT = ROOT / "results/calibration"
OUT.mkdir(parents=True, exist_ok=True)

def load_csv(name):
    path = P / name
    if not path.exists():
        print(f"ERROR: {name} not found.")
        sys.exit(1)
    return list(csv.DictReader(open(path)))

print("="*70)
print(" M9.13 A1-ONLY COUPLED MECHANICS-TRANSPORT AUDIT")
print("="*70)

thk = load_csv("davenport_fig1b_thickness_wpd.csv")
perm = load_csv("davenport_fig1b_permeance_wpd.csv")
sup = load_csv("davenport_fig5_support_permeability_wpd.csv")

a1_thk = [r for r in thk if float(r['compaction_pressure_bar']) > 0]
a1_perm = [r for r in perm if float(r['compaction_pressure_bar']) > 0]

print(f"\n1. A1 (SW30-XLE) Data Inventory:")
print(f"   - Support thickness (Fig 1B blue): {len(a1_thk)} points")
print(f"   - Composite permeance (Fig 1B red): {len(a1_perm)} points")

print(f"\n2. Support Transport Data Provenance Check:")
fig5_ids = set(r['dataset_id'] for r in sup)
print(f"   - Fig 5 Support Permeability dataset_id: {fig5_ids}")

if "A2_related_PSF_support_not_A1" in fig5_ids:
    print("\n" + "!"*70)
    print(" CRITICAL FINDING: A1 TRANSPORT VALIDATION IS BLOCKED")
    print("!"*70)
    print("\nThe support permeability data (Fig 5) and surface porosity data (Table 1)")
    print("belong EXCLUSIVELY to dataset A2 (Sepro PS20 fabricated TFCs).")
    print("Davenport 2020 explicitly synthesized TFCs on Sepro PS20 to measure support")
    print("properties independently, because commercial SW30 supports could not be")
    print("isolated and tested without the selective layer at high pressures.")
    print("\nConsequence for M9.13:")
    print("- We CANNOT use A2 support permeability to explain A1 composite permeance.")
    print("- We CANNOT use A2 surface porosity to calculate A1 effective thickness.")
    print("- Doing so would violate the strict A1/A2 separation rule and repeat the")
    print("  M9.10 dataset pairing error.")
    print("\nConclusion:")
    print("The A1 dataset is INSUFFICIENT to validate the mechanics-to-transport")
    print("coupling hypothesis. The hypothesis can only be tested on the A2 dataset,")
    print("which will be the subject of an independent subsequent study.")
    
    with open(OUT / "a1_audit_result.txt", "w") as f:
        f.write("A1 transport validation BLOCKED due to lack of A1 support transport data.\n")
        f.write("Fig 5 and Table 1 belong to A2 (Sepro PS20).\n")
else:
    print("   - Support data belongs to A1. Proceeding with transport validation...")

print("\n" + "="*70)
print(" M9.13 AUDIT COMPLETE")
print("="*70)
