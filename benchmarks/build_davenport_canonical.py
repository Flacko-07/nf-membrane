"""Build the canonical provenance-rich Davenport A1/A2 long-form dataset.

Reads only preserved digitizations/transcriptions; performs no fitting, interpolation,
or source-value correction. Run from any directory with Python 3.14+ and stdlib only.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research_data" / "processed"
OUT = DATA / "davenport2020_canonical.csv"
DOI = "10.1016/j.memsci.2020.118268"
PDF = "research_data/raw/10167258.pdf"
PDF_SHA = "f6473b8a316a449932a0c200436d292bb1e6d7a44dd400e92b368ad4cd64566b"
FIELDS = [
    "dataset_id", "sample_id", "membrane", "layer", "pressure_bar",
    "pressure_basis", "measurement_state", "quantity", "value", "unit",
    "uncertainty_value", "uncertainty_unit", "uncertainty_type",
    "digitization_uncertainty_value", "digitization_uncertainty_unit",
    "sample_count", "classification", "experimental_method", "source_doi",
    "source_pdf", "source_pdf_sha256", "source_location", "extraction_method",
    "provenance_note",
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    thickness = read_rows(DATA / "davenport_fig1b_thickness_wpd.csv")
    for r in thickness:
        rows.append({
            "dataset_id": "A1_SW30", "sample_id": "Commercial SW30-XLE",
            "membrane": r["membrane"], "layer": "PSf support",
            "pressure_bar": r["compaction_pressure_bar"],
            "pressure_basis": "applied hydraulic compaction pressure",
            "measurement_state": "residual post-unloading",
            "quantity": "support_layer_thickness", "value": r["thickness_mean_digitized_um"],
            "unit": "um", "uncertainty_value": r["sd_digitized_from_errorbar_um"],
            "uncertainty_unit": "um", "uncertainty_type": "experimental sample SD from published error bar",
            "digitization_uncertainty_value": r["digitization_uncertainty_um"],
            "digitization_uncertainty_unit": "um", "sample_count": r["reported_sample_count"],
            "classification": "digitized_measurement",
            "experimental_method": "cross-sectional cryo-fracture SEM after unloading",
            "source_doi": r["source_doi"], "source_pdf": PDF,
            "source_pdf_sha256": r["source_pdf_sha256"],
            "source_location": f'{r["source_figure"]}; PDF page {r["source_pdf_page"]}',
            "extraction_method": r["extraction_method"],
            "provenance_note": "Figure error bars are experimental SD; digitization uncertainty is separate.",
        })

    permeance = read_rows(DATA / "davenport_fig1b_permeance_wpd.csv")
    for r in permeance:
        rows.append({
            "dataset_id": "A1_SW30", "sample_id": "Commercial SW30-XLE",
            "membrane": r["membrane"], "layer": "composite membrane",
            "pressure_bar": r["compaction_pressure_bar"],
            "pressure_basis": "applied hydraulic pressure",
            "measurement_state": r["measurement_state"],
            "quantity": "composite_water_permeance",
            "value": r["permeance_mean_digitized_LMH_bar"], "unit": "LMH/bar",
            "uncertainty_value": r["sd_digitized_from_errorbar_LMH_bar"],
            "uncertainty_unit": "LMH/bar", "uncertainty_type": "experimental sample SD from published error bar",
            "digitization_uncertainty_value": r["digitization_uncertainty_LMH_bar"],
            "digitization_uncertainty_unit": "LMH/bar", "sample_count": r["reported_sample_count"],
            "classification": "digitized_measurement",
            "experimental_method": "steady-state water permeance under pressure",
            "source_doi": r["source_doi"], "source_pdf": PDF,
            "source_pdf_sha256": r["source_pdf_sha256"],
            "source_location": f'{r["source_figure"]}; PDF page 5',
            "extraction_method": r["extraction_method"],
            "provenance_note": r.get("notes", "") or "Published prose anchors, where available, are retained in the source CSV separately.",
        })

    a2 = read_rows(DATA / "davenport2020_table1_sepro_tfc.csv")
    for r in a2:
        rows.append({
            "dataset_id": "A2", "sample_id": "Laboratory PA/PSf TFC on Sepro PS20",
            "membrane": r["membrane"], "layer": r["layer"],
            "pressure_bar": r["pressure_hydraulic_bar"],
            "pressure_basis": "applied hydraulic compaction pressure",
            "measurement_state": "reported Table 1 state",
            "quantity": r["quantity"], "value": r["value"], "unit": r["unit"],
            "uncertainty_value": r["uncertainty_SD"], "uncertainty_unit": r["unit"],
            "uncertainty_type": "reported SD" if r["uncertainty_SD"] else "not reported",
            "digitization_uncertainty_value": "", "digitization_uncertainty_unit": "",
            "sample_count": r["sample_count"], "classification": r["classification"],
            "experimental_method": "as described in source; see original paper",
            "source_doi": r["source_doi"], "source_pdf": PDF,
            "source_pdf_sha256": PDF_SHA,
            "source_location": f'{r["figure_or_table"]}; PDF page {r["pdf_page"]}',
            "extraction_method": r["extraction_method"],
            "provenance_note": "A2 is the project alias for the laboratory Sepro PS20 system; Table 1 calculated quantities are not direct measurements.",
        })

    for i, row in enumerate(rows, start=2):
        if any(row.get(k, "") == "" for k in ("dataset_id", "sample_id", "pressure_bar", "quantity", "value", "unit", "source_doi", "source_pdf_sha256", "source_location", "extraction_method", "classification")):
            raise ValueError(f"Canonical row {i} is missing a required value")
        if row["dataset_id"] == "A1_SW30" and "Sepro" in row["sample_id"]:
            raise ValueError(f"A1/A2 sample identity collision in row {i}")
        if row["dataset_id"] == "A2" and "SW30" in row["sample_id"]:
            raise ValueError(f"A1/A2 sample identity collision in row {i}")
    return rows


if __name__ == "__main__":
    rows = build()
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} provenance-rich rows: {OUT.relative_to(ROOT)}")
