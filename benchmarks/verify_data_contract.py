"""Check canonical Davenport data identities and provenance without fitting data."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research_data" / "processed" / "davenport2020_canonical.csv"
EXPECTED_DATASETS = {"A1_SW30", "A2"}
EXPECTED_SHA = "f6473b8a316a449932a0c200436d292bb1e6d7a44dd400e92b368ad4cd64566b"


def verify() -> dict[str, int]:
    with DATA.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("canonical dataset is empty")

    counts = Counter(row["dataset_id"] for row in rows)
    if set(counts) != EXPECTED_DATASETS:
        raise ValueError(f"unexpected dataset groups: {dict(counts)}")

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

    return dict(counts)


if __name__ == "__main__":
    result = verify()
    print(f"PASS: {sum(result.values())} canonical rows; separate A1/A2 groups {result}")
