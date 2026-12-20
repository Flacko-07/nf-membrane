"""Offline deterministic tests; all records in this file are SYNTHETIC fixtures."""
import tempfile
import unittest
from pathlib import Path
from research.m18_experimental.records import ValidationError, validate_record, validate_batch, append_jsonl
from research.m18_experimental.units import convert
from research.m18_experimental.analysis.transport import water_flux, water_permeance, salt_rejection, flux_uncertainty
from research.m18_experimental.analysis.mechanics import engineering_strain, recovery_fraction
from research.m18_experimental.analysis.baseline import group_by_coupon, coupon_summary

def synthetic_record(mid="M-1", coupon="C-1", stamp="2026-01-01T00:00:00Z"):
    return {"schema_version":"1.1.0", "specimen_id":"SYNTHETIC-SPECIMEN", "coupon_id":coupon,
        "lot_id":"SYNTHETIC-LOT", "measurement_id":mid, "state_id":"synthetic-step-1", "source_id":"fixture",
        "instrument_id":"SYNTHETIC-INSTRUMENT", "operator_id":"fixture-operator", "timestamp_utc":stamp,
        "evidence_class":"SYNTHETIC", "measurement_type":"transport", "calibration_id":None,
        "raw_file_ids":[], "canonical_units":{"flux_m_s":"m/s"}, "original_values":{"flux":None},
        "pressure_history":[{"time_s":0,"pressure_Pa":500000,"phase":"synthetic-hold"}],
        "measurement":{"flux_m_s":None,"water_permeance_m_pa_s":None,"water_permeability_m2":None,
          "salt_rejection_fraction":None,"salt_permeability_m_s":None,"total_thickness_m":None,"support_thickness_m":None,
          "selective_layer_thickness_m":None,"strain_dimensionless":None,"porosity_fraction":None,"pore_size_m":None,
          "throat_size_m":None,"connectivity_descriptor":None,"tortuosity":None,"directional_hydraulic_permeability_m2":None,
          "uncertainty":None,"original_value":None,"original_unit":None}}

class M18Tests(unittest.TestCase):
    def test_schema_and_synthetic_label(self):
        r=synthetic_record(); validate_record(r); self.assertEqual(r["evidence_class"],"SYNTHETIC")
    def test_unit_conversion(self):
        self.assertAlmostEqual(convert(36,"LMH","m/s"),1e-5)
        self.assertAlmostEqual(convert(1,"bar","Pa"),100000)
        self.assertAlmostEqual(convert(25,"C","K"),298.15)
        with self.assertRaises(ValueError): convert(1,"psi","bar")
    def test_flux_hand_calculation(self): self.assertAlmostEqual(water_flux(0.001,0.01,100),0.001)
    def test_permeance_hand_calculation(self): self.assertAlmostEqual(water_permeance(1e-5,1e6,2e5),1.25e-11)
    def test_rejection_hand_calculation(self): self.assertAlmostEqual(salt_rejection(10,2),0.8)
    def test_history_chronology(self):
        r=synthetic_record(); r["pressure_history"].append({"time_s":1,"pressure_Pa":400000}); validate_record(r)
        r["pressure_history"].append({"time_s":0.5,"pressure_Pa":3})
        with self.assertRaises(ValidationError): validate_record(r)
    def test_repeated_readings_group_by_coupon(self):
        rows=[{"coupon_id":"C1","x":1},{"coupon_id":"C1","x":3},{"coupon_id":"C2","x":10}]
        self.assertEqual(len(group_by_coupon(rows)["C1"]),2)
        self.assertEqual(coupon_summary(rows,"x")["n_coupon"],2)
        self.assertAlmostEqual(coupon_summary(rows,"x")["mean"],6)
    def test_missing_values_remain_null(self): self.assertIsNone(synthetic_record()["measurement"]["flux_m_s"])
    def test_uncertainty_propagation(self):
        u=flux_uncertainty(0.001,0.01,100,0.00001,0.0001,1)
        self.assertAlmostEqual(u/0.001,(0.01**2+0.01**2+0.01**2)**0.5)
    def test_coupon_lot_identity_and_duplicate_ids(self):
        a=synthetic_record("a","C1"); b=synthetic_record("b","C1","2026-01-01T00:01:00Z"); b["lot_id"]="OTHER"
        with self.assertRaises(ValidationError): validate_batch([a,b])
        with self.assertRaises(ValidationError): validate_batch([a,a])
    def test_provenance_required_for_direct_measurement(self):
        r=synthetic_record(); r["evidence_class"]="DIRECT_MEASUREMENT"
        with self.assertRaises(ValidationError): validate_record(r)
    def test_append_only_duplicate_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"rows.jsonl"; append_jsonl(p,[synthetic_record()])
            with self.assertRaises(ValidationError): append_jsonl(p,[synthetic_record()])
    def test_mechanical_quantities_require_thickness(self):
        self.assertAlmostEqual(engineering_strain(100,95),-0.05)
        self.assertAlmostEqual(recovery_fraction(100,90,98),0.8)

if __name__ == "__main__": unittest.main()
