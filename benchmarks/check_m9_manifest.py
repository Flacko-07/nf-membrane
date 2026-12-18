"""benchmarks/check_m9_manifest.py — verify the M9 record is complete.
Missing artifact => NOT PRESENT (failure). Never a silent pass.
Run: python3 benchmarks/check_m9_manifest.py
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ["docs/FINAL_RESEARCH_REPORT.md","docs/SOURCE_TRACEABILITY.md",
        "docs/REBUILD_CHANGE_LEDGER.json","docs/M9_EQUATION_AUDIT.md",
        "docs/M9_CONTRACT_AMENDMENTS.md","docs/M9_FINAL_REPORT.md",
        "docs/M9_10_DATASET_PAIRING_AUDIT.md","docs/FOAM_PLASTICITY_DERIVATION.md",
        "docs/MULTIPLICATIVE_STRESS_DERIVATION.md","docs/PLASTIC_CONJUGACY_DERIVATION.md",
        "docs/MAXWELL_EVOLUTION_DERIVATION.md"]
SCRIPTS = ["benchmarks/m9_constitutive_audit.py","benchmarks/m9_audit_closeout.py",
           "benchmarks/m9_audit_final.py","benchmarks/calibration/compare_foam_models.py",
           "benchmarks/calibration/foam_kappa_d_profile.py",
           "benchmarks/calibration/m9_13_nested_discrimination.py",
           "benchmarks/calibration/a1_coupled_transport.py",
           "core/foam_plasticity_diagnostic.py",
           "tests/verify_viscoelastic.py","tests/verify_compaction.py",
           "benchmarks/calibration/a2_tier2_integration.py",
           "benchmarks/calibration/a2_tier2_assessment.py",
           "benchmarks/calibration/a2_predictive_test.py",
           "benchmarks/calibration/a2_null_comparison.py",
           "benchmarks/build_davenport_canonical.py"]
RECORDS = ["results/audit/m9_constitutive_audit.json","results/audit/m9_audit_closeout.json",
           "results/audit/m9_audit_final.json","results/audit/m9_conjugacy_admissible_path.csv",
           "results/calibration/foam_model_comparison.csv",
           "results/calibration/foam_kappa_d_profile.csv",
           "results/calibration/m9_13_nested_discrimination.csv",
           "results/calibration/a2_tier2_ramon_hoek_integration.csv",
           "results/calibration/a2_tier2_assessment.csv",
           "results/calibration/a2_predictive_test.csv",
           "results/calibration/a2_null_comparison.csv"]
DATA = ["research_data/processed/davenport_fig1b_thickness_wpd.csv",
        "research_data/processed/davenport_fig1b_permeance_wpd.csv",
        "research_data/processed/davenport_fig5_support_permeability_wpd.csv",
        "research_data/processed/a2_table1_source.csv",
        "research_data/processed/davenport2020_canonical.csv",
        "research_data/metadata/digitisation_log.md"]
QUAR = ["prototype/quarantine/README.md",
        "prototype/quarantine/foam_plasticity_rejected.py",
        "prototype/quarantine/verify_foam_plasticity_rejected.py",
        "prototype/quarantine/foam_visco_compaction.py",
        "prototype/quarantine/verify_foam_visco_compaction.py"]
missing = []
print("="*72); print(" M9 RECORD MANIFEST CHECK"); print("="*72)
for label, group in [("DOC",DOCS),("SCRIPT",SCRIPTS),("RECORD",RECORDS),
                     ("DATA",DATA),("QUARANTINE",QUAR)]:
    print(f"\n[{label}]")
    for rel in group:
        p = ROOT/rel
        if p.is_file():
            print(f"  PRESENT      {rel}  ({p.stat().st_size} B)")
        else:
            print(f"  NOT PRESENT  {rel}")
            missing.append(rel)
print("\n"+"="*72)
if missing:
    print(f" INCOMPLETE: {len(missing)} artifact(s) absent.")
    for m in missing: print(f"   - {m}")
    print(" Do not claim M9 closure until the record is complete.")
    sys.exit(1)
print(" M9 record complete.")
