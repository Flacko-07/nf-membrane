"""Transport calculations and first-order uncertainty propagation (independent inputs)."""
from math import sqrt

def water_flux(volume_m3: float, area_m2: float, duration_s: float) -> float:
    if volume_m3 < 0 or area_m2 <= 0 or duration_s <= 0: raise ValueError("volume >= 0; area and duration > 0 required")
    return volume_m3 / (area_m2 * duration_s)

def water_permeance(flux_m_s: float, tmp_pa: float, osmotic_difference_pa: float) -> float:
    net = tmp_pa - osmotic_difference_pa
    if flux_m_s < 0 or net <= 0: raise ValueError("flux must be non-negative and net driving pressure positive")
    return flux_m_s / net

def salt_rejection(feed_concentration: float, permeate_concentration: float) -> float:
    if feed_concentration <= 0 or permeate_concentration < 0: raise ValueError("feed > 0 and permeate >= 0 required")
    return 1.0 - permeate_concentration / feed_concentration

def flux_uncertainty(volume_m3: float, area_m2: float, duration_s: float,
                     u_volume_m3: float, u_area_m2: float, u_duration_s: float) -> float:
    j = water_flux(volume_m3, area_m2, duration_s)
    if volume_m3 == 0: raise ValueError("relative uncertainty undefined at zero volume")
    return j * sqrt((u_volume_m3/volume_m3)**2 + (u_area_m2/area_m2)**2 + (u_duration_s/duration_s)**2)

def permeance_uncertainty(flux_m_s: float, u_flux_m_s: float, tmp_pa: float, u_tmp_pa: float,
                          osmotic_difference_pa: float, u_osmotic_pa: float) -> float:
    net = tmp_pa - osmotic_difference_pa
    a = water_permeance(flux_m_s, tmp_pa, osmotic_difference_pa)
    return a * sqrt((u_flux_m_s/flux_m_s)**2 + (u_tmp_pa**2 + u_osmotic_pa**2)/(net**2))

def rejection_uncertainty(feed: float, permeate: float, u_feed: float, u_permeate: float) -> float:
    if feed <= 0 or permeate < 0: raise ValueError("invalid concentrations")
    return sqrt((permeate*u_feed/feed**2)**2 + (u_permeate/feed)**2)
