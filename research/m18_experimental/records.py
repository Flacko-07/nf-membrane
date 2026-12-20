"""Validation and append-only ingestion for coupon-level observations."""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
from typing import Any, Iterable

EVIDENCE = {"DIRECT_MEASUREMENT", "DERIVED_FROM_MEASUREMENTS", "MANUFACTURER_REPORTED",
            "DIGITIZED_FROM_FIGURE", "SIMULATION", "INFERRED_FROM_IMAGE", "SYNTHETIC", "SECONDARY_CITATION", "UNKNOWN"}
MEASUREMENT_FIELDS = {"flux_m_s", "water_permeance_m_pa_s", "water_permeability_m2",
    "salt_rejection_fraction", "salt_permeability_m_s", "total_thickness_m", "support_thickness_m",
    "selective_layer_thickness_m", "strain_dimensionless", "porosity_fraction", "pore_size_m",
    "throat_size_m", "connectivity_descriptor", "tortuosity", "directional_hydraulic_permeability_m2",
    "uncertainty", "original_value", "original_unit"}
CANONICAL_UNIT = {"flux_m_s":"m/s", "water_permeance_m_pa_s":"m Pa^-1 s^-1",
    "water_permeability_m2":"m^2", "salt_rejection_fraction":"fraction", "salt_permeability_m_s":"m/s",
    "total_thickness_m":"m", "support_thickness_m":"m", "selective_layer_thickness_m":"m",
    "strain_dimensionless":"1", "porosity_fraction":"fraction", "pore_size_m":"m", "throat_size_m":"m",
    "tortuosity":"1", "directional_hydraulic_permeability_m2":"m^2"}
REQUIRED = {"schema_version", "specimen_id", "coupon_id", "lot_id", "measurement_id", "state_id",
    "source_id", "instrument_id", "operator_id", "timestamp_utc", "evidence_class", "measurement_type",
    "measurement", "calibration_id", "raw_file_ids", "canonical_units", "original_values"}

class ValidationError(ValueError):
    pass

def _nonempty(value: Any, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{name} must be a non-empty string")

def validate_record(record: dict[str, Any]) -> None:
    """Validate shape and provenance; absent numerical observations are null, never zero-filled."""
    if not isinstance(record, dict): raise ValidationError("record must be an object")
    missing = REQUIRED - record.keys()
    if missing: raise ValidationError(f"missing required keys: {sorted(missing)}")
    if record["schema_version"] != "1.1.0": raise ValidationError("unsupported schema_version")
    for key in ("specimen_id", "coupon_id", "measurement_id", "state_id", "instrument_id", "operator_id"):
        _nonempty(record[key], key)
    if record["lot_id"] is not None: _nonempty(record["lot_id"], "lot_id")
    if record["source_id"] is not None: _nonempty(record["source_id"], "source_id")
    if record["evidence_class"] not in EVIDENCE: raise ValidationError("invalid evidence_class")
    if not isinstance(record["measurement_type"], str) or not record["measurement_type"].strip():
        raise ValidationError("measurement_type must be non-empty")
    if record["evidence_class"] == "DIRECT_MEASUREMENT" and not record["calibration_id"]:
        raise ValidationError("direct measurements require calibration_id")
    if record["evidence_class"] == "DIRECT_MEASUREMENT" and not record["source_id"]:
        raise ValidationError("direct measurements require source_id or notebook/raw-file provenance")
    try:
        timestamp = datetime.fromisoformat(record["timestamp_utc"].replace("Z", "+00:00"))
        if timestamp.utcoffset() is None: raise ValueError
    except (AttributeError, ValueError): raise ValidationError("timestamp_utc must include UTC offset")
    if not isinstance(record["raw_file_ids"], list): raise ValidationError("raw_file_ids must be a list")
    if not isinstance(record["measurement"], dict) or set(record["measurement"]) != MEASUREMENT_FIELDS:
        raise ValidationError("measurement must contain the complete v1.1 measurement field set")
    if not isinstance(record["canonical_units"], dict) or not isinstance(record["original_values"], dict):
        raise ValidationError("canonical_units and original_values must be objects")
    for name, value in record["measurement"].items():
        if value is not None and name in CANONICAL_UNIT and record["canonical_units"].get(name) != CANONICAL_UNIT[name]:
            raise ValidationError(f"{name} must declare canonical unit {CANONICAL_UNIT[name]}")
        if name == "uncertainty" or value is None: continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            if name not in {"connectivity_descriptor", "directional_hydraulic_permeability_m2"}:
                raise ValidationError(f"{name} must be numeric or null")
        elif name in {"flux_m_s", "water_permeance_m_pa_s", "water_permeability_m2", "salt_rejection_fraction",
                      "salt_permeability_m_s", "total_thickness_m", "support_thickness_m", "selective_layer_thickness_m",
                      "porosity_fraction", "pore_size_m", "throat_size_m", "tortuosity"} and value < 0:
            raise ValidationError(f"{name} must be non-negative")
    rejection = record["measurement"]["salt_rejection_fraction"]
    if rejection is not None and rejection > 1: raise ValidationError("salt_rejection_fraction must be in [0,1]")
    history = record.get("pressure_history")
    if history is not None:
        if not isinstance(history, list): raise ValidationError("pressure_history must be a list or null")
        last_t = -1.0
        for point in history:
            if not isinstance(point, dict) or not isinstance(point.get("time_s"), (int, float)) or not isinstance(point.get("pressure_Pa"), (int, float)):
                raise ValidationError("pressure points require numeric time_s and pressure_Pa")
            if point["time_s"] < last_t or point["pressure_Pa"] < 0: raise ValidationError("pressure history must be chronological and non-negative")
            last_t = point["time_s"]
    uncertainty = record["measurement"]["uncertainty"]
    if uncertainty is not None:
        if not isinstance(uncertainty, dict): raise ValidationError("uncertainty must be object or null")
        for key in ("standard_uncertainty", "expanded_uncertainty", "coverage_factor"):
            value = uncertainty.get(key)
            if value is not None and (not isinstance(value, (int, float)) or value < 0): raise ValidationError(f"invalid {key}")
        if uncertainty.get("standard_uncertainty") is not None and not uncertainty.get("uncertainty_unit"):
            raise ValidationError("standard uncertainty requires uncertainty_unit")
        if uncertainty.get("expanded_uncertainty") is not None and uncertainty.get("coverage_factor") is None:
            raise ValidationError("expanded uncertainty requires coverage_factor")

def validate_batch(records: Iterable[dict[str, Any]]) -> None:
    seen: set[str] = set(); identities: dict[str, tuple[str, str | None]] = {}
    last_time: dict[str, datetime] = {}
    for record in records:
        validate_record(record)
        mid = record["measurement_id"]
        if mid in seen: raise ValidationError(f"duplicate measurement_id: {mid}")
        seen.add(mid)
        identity = (record["specimen_id"], record["lot_id"])
        coupon = record["coupon_id"]
        if coupon in identities and identities[coupon] != identity: raise ValidationError(f"coupon {coupon} changes specimen/lot identity")
        identities[coupon] = identity
        when = datetime.fromisoformat(record["timestamp_utc"].replace("Z", "+00:00"))
        if coupon in last_time and when < last_time[coupon]: raise ValidationError(f"timestamps go backwards for {coupon}")
        last_time[coupon] = when

def append_jsonl(path: str | Path, records: list[dict[str, Any]]) -> None:
    """Validate whole batch and existing IDs before an append; never overwrites an existing file."""
    path = Path(path)
    if path.exists():
        existing = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    else: existing = []
    validate_batch(existing + records)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        for row in records: stream.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
