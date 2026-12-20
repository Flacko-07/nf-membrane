"""Validate the M17.1 JSON Schema and an all-missing structural fixture.

Run with a Python environment containing jsonschema. The fixture is structural
software input only; it is not an experimental observation.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "research_data/m17_1/schema/nf270_experimental_schema.json"
TEMPLATE_PATH = ROOT / "research_data/m17_1/templates/nf270_coupon_template.csv"

schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
jsonschema.Draft202012Validator.check_schema(schema)
record = {
    "schema_version": "1.0.0", "specimen_id": "software-fixture", "lot_id": None,
    "membrane_product_id": "software-fixture", "coupon_id": "software-fixture",
    "measurement_id": "software-fixture", "state_id": "software-fixture",
    "source_id": None, "instrument_id": None, "evidence_class": "UNKNOWN",
    "measurement_type": "other", "time_s": None, "temperature_K": None,
    "pressure_Pa": None, "pressure_history": None,
    "feed_composition_mol_m3": None, "pH": None,
    "measurement": {key: None for key in schema["$defs"]["measurement"]["required"]},
}
jsonschema.validate(record, schema)

with TEMPLATE_PATH.open(encoding="utf-8-sig", newline="") as stream:
    header = next(csv.reader(stream))
assert len(header) == len(set(header)), "template column names must be unique"
assert "measurement_id" in header and "directional_hydraulic_permeability_m2_json" in header
assert "pressure_history_json" in header and "feed_composition_mol_m3_json" in header
print(f"PASS: Draft 2020-12 schema valid; null-only structural fixture valid; {len(header)} unique CSV columns")
