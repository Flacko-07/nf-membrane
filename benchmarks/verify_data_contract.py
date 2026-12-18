"""Check canonical Davenport data identities and provenance without fitting data."""
from __future__ import annotations

import csv
import hashlib
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research_data" / "processed" / "davenport2020_canonical.csv"
EXPECTED_DATASETS = {"A1_SW30", "A2"}
EXPECTED_COUNTS = {"A1_SW30": 9, "A2": 28}
EXPECTED_SHA = "f6473b8a316a449932a0c200436d292bb1e6d7a44dd400e92b368ad4cd64566b"
SOURCE_PDF = ROOT / "research_data" / "raw" / "10167258.pdf"
SHA_MANIFEST = ROOT / "research_data" / "metadata" / "raw_sha256.txt"

EXPECTED_UNITS = {
    ("A1_SW30", "support_layer_thickness"): "um",
    ("A1_SW30", "composite_water_permeance"): "LMH/bar",
    ("A2", "surface_porosity"): "fraction",
    ("A2", "pore_radius_most_abundant"): "m",
    ("A2", "selective_layer_thickness_nodular_base"): "m",
    ("A2", "effective_selective_thickness"): "m",
    ("A2", "observed_TFC_water_permeance"): "m/(s.Pa)",
    ("A2", "intrinsic_TFC_water_permeance"): "m/(s.Pa)",
}


def verify() -> dict[str, object]:
    with DATA.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("canonical dataset is empty")

    counts = Counter(row["dataset_id"] for row in rows)
    if set(counts) != EXPECTED_DATASETS:
        raise ValueError(f"unexpected dataset groups: {dict(counts)}")
    if dict(counts) != EXPECTED_COUNTS or len(rows) != 37:
        raise ValueError(f"expected 37 rows split A1_SW30=9, A2=28; found {dict(counts)}")

    seen = set()
    for line, row in enumerate(rows, start=2):
        group = row["dataset_id"]
        identity = row["sample_id"].lower()
        if group == "A1_SW30" and "sepro" in identity:
            raise ValueError(f"line {line}: A2 sample appears in A1")
        if group == "A2" and "sw30" in identity:
            raise ValueError(f"line {line}: A1 sample appears in A2")
        if row["source_doi"] != "10.1016/j.memsci.2020.118268":
            raise ValueError(f"line {line}: unexpected source DOI")
        if row["source_pdf_sha256"] != EXPECTED_SHA:
            raise ValueError(f"line {line}: source PDF checksum is missing or changed")
        for field in ("sample_id", "pressure_basis", "measurement_state", "quantity",
                      "value", "unit", "classification", "source_location",
                      "extraction_method"):
            if not row.get(field, "").strip():
                raise ValueError(f"line {line}: missing {field}")
        try:
            pressure = float(row["pressure_bar"])
            value = float(row["value"])
        except ValueError as exc:
            raise ValueError(f"line {line}: pressure and value must be numeric") from exc
        if not math.isfinite(pressure) or pressure < 0.0:
            raise ValueError(f"line {line}: pressure must be finite and non-negative")
        if not math.isfinite(value) or value < 0.0:
            raise ValueError(f"line {line}: value must be finite and non-negative")
        expected_unit = EXPECTED_UNITS.get((group, row["quantity"]))
        if expected_unit is None or row["unit"] != expected_unit:
            raise ValueError(f"line {line}: invalid unit for {group}/{row['quantity']}: {row['unit']!r}")
        for field in ("uncertainty_value", "digitization_uncertainty_value"):
            raw = row.get(field, "").strip()
            if raw:
                try:
                    uncertainty = float(raw)
                except ValueError as exc:
                    raise ValueError(f"line {line}: {field} must be numeric when supplied") from exc
                if not math.isfinite(uncertainty) or uncertainty < 0.0:
                    raise ValueError(f"line {line}: {field} must be finite and non-negative")
        uncertainty_unit = row.get("uncertainty_unit", "").strip()
        if row.get("uncertainty_value", "").strip() and uncertainty_unit != expected_unit:
            raise ValueError(f"line {line}: uncertainty unit must match measurement unit")
        key = (group, row["sample_id"], row["pressure_bar"],
               row["measurement_state"], row["quantity"])
        if key in seen:
            raise ValueError(f"line {line}: duplicate observation key {key}")
        seen.add(key)

    a1 = [r for r in rows if r["dataset_id"] == "A1_SW30"]
    a2 = [r for r in rows if r["dataset_id"] == "A2"]
    a1_quantities = {r["quantity"] for r in a1}
    if "surface_porosity" in a1_quantities or "support_permeability" in a1_quantities:
        raise ValueError("A1 contains A2-only support/morphology quantities")
    if not any("residual" in r["measurement_state"].lower() for r in a1):
        raise ValueError("A1 residual post-unloading measurements were lost")
    if not any("under applied" in r["measurement_state"].lower() for r in a1):
        raise ValueError("A1 loaded permeance state was lost")
    if not any("surface_porosity" in r["quantity"] for r in a2):
        raise ValueError("A2 surface porosity measurements were lost")

    thickness_states = {r["measurement_state"] for r in a1
                        if r["quantity"] == "support_layer_thickness"}
    permeance_states = {r["measurement_state"] for r in a1
                         if r["quantity"] == "composite_water_permeance"}
    if thickness_states != {"residual post-unloading"}:
        raise ValueError(f"A1 thickness state changed: {thickness_states}")
    if permeance_states != {"under applied hydraulic pressure"}:
        raise ValueError(f"A1 permeance state changed: {permeance_states}")

    # Keep three claims distinct: hash strings in the CSV, the hash manifest, and
    # an independently recomputed digest of the actual source file if available.
    manifest_hash = None
    for line in SHA_MANIFEST.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[-1] == SOURCE_PDF.name:
            manifest_hash = fields[0]
            break
    if manifest_hash != EXPECTED_SHA:
        raise ValueError("raw_sha256.txt does not contain the expected PDF hash record")
    actual_pdf_hash = None
    if SOURCE_PDF.is_file():
        digest = hashlib.sha256()
        with SOURCE_PDF.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        actual_pdf_hash = digest.hexdigest()
        if actual_pdf_hash != EXPECTED_SHA:
            raise ValueError("actual source PDF checksum does not match the recorded SHA-256")

    return {
        "counts": dict(counts),
        "csv_recorded_hashes": sorted({row["source_pdf_sha256"] for row in rows}),
        "manifest_recorded_hash": manifest_hash,
        "actual_pdf_rechecked": actual_pdf_hash is not None,
        "actual_pdf_sha256": actual_pdf_hash,
    }


if __name__ == "__main__":
    result = verify()
    print(f"PASS: 37 rows; counts={result['counts']}.")
    print(f"CSV hash string(s): {result['csv_recorded_hashes']}")
    print(f"raw_sha256.txt hash string: {result['manifest_recorded_hash']}")
    if result["actual_pdf_rechecked"]:
        print(f"Recomputed actual PDF SHA-256: {result['actual_pdf_sha256']} (matches recorded value).")
    else:
        print("Actual PDF is absent; only CSV/manifest hash strings were checked, not the source bytes.")
