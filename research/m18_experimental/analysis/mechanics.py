"""Mechanical quantities derived only from measured dimensions."""
def engineering_strain(initial_thickness_m: float, final_thickness_m: float) -> float:
    if initial_thickness_m <= 0 or final_thickness_m <= 0: raise ValueError("thicknesses must be positive")
    return (final_thickness_m - initial_thickness_m) / initial_thickness_m

def residual_thickness_change(initial_m: float, recovered_m: float) -> float:
    return engineering_strain(initial_m, recovered_m)

def recovery_fraction(initial_m: float, loaded_m: float, recovered_m: float) -> float:
    if initial_m <= 0 or loaded_m == initial_m: raise ValueError("positive initial and nonzero deformation required")
    return (recovered_m - loaded_m) / (initial_m - loaded_m)
