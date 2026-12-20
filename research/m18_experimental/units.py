"""Explicit conversions to SI canonical units."""
CONVERSIONS = {
    ("LMH", "m/s"): (1e-3 / 3600.0, 0.0),
    ("LMH/bar", "m Pa^-1 s^-1"): (1e-3 / 3600.0 / 1e5, 0.0),
    ("bar", "Pa"): (1e5, 0.0),
    ("C", "K"): (1.0, 273.15),
    ("percent", "fraction"): (0.01, 0.0),
    ("um", "m"): (1e-6, 0.0),
    ("nm", "m"): (1e-9, 0.0),
    ("L", "m^3"): (1e-3, 0.0),
    ("mL", "m^3"): (1e-6, 0.0),
}
def convert(value: float, source_unit: str, target_unit: str) -> float:
    if source_unit == target_unit: return float(value)
    try: scale, offset = CONVERSIONS[(source_unit, target_unit)]
    except KeyError as exc: raise ValueError(f"unsupported conversion {source_unit!r} -> {target_unit!r}") from exc
    return float(value) * scale + offset
