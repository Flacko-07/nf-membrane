"""core/foam_plasticity_diagnostic.py — Model B foam plasticity, DIAGNOSTIC ONLY.
Standalone (no engine import). Implements docs/FOAM_PLASTICITY_DERIVATION.md.
"""
import math

def sigma_y(kappa, sigma_pl, kappa_d, n):
    """Lock-up yield stress; diverges smoothly as kappa -> kappa_d (no hard cap)."""
    if kappa >= kappa_d: return float('inf')
    return sigma_pl / (1.0 - kappa/kappa_d)**n

def kappa_from_pressure(P, sigma_pl, kappa_d, n):
    """Quasi-static inversion of P = sigma_y(kappa). Bounded by kappa_d for finite P."""
    if P <= sigma_pl: return 0.0
    return kappa_d * (1.0 - (sigma_pl/P)**(1.0/n))

def residual_thickness_ratio(kappa):
    """Confined residual axial stretch after full elastic/viscoelastic recovery."""
    return math.exp(-kappa)

def hardening_energy(kappa, sigma_pl, kappa_d, n):
    """Stored hardening energy Psi_h(kappa) (derivation eq. in Section 5)."""
    if kappa <= 0: return 0.0
    if abs(n-1.0) < 1e-12:
        return sigma_pl*(-kappa_d*math.log(1.0-kappa/kappa_d) - kappa)
    return sigma_pl*(kappa_d/(n-1.0)*((1.0-kappa/kappa_d)**(1.0-n) - 1.0) - kappa)

def plastic_dissipation(kappa, sigma_pl):
    """Dissipated plastic work = sigma_pl*kappa (plateau collapse is dissipative)."""
    return sigma_pl*kappa

def compliance_pattern(P, L, L0):
    """Incremental compaction compliance C_i = dstrain/dP from data (Section 6 check)."""
    strain=[1.0-l/L0 for l in L]; Pall=[0.0]+list(P); out=[]
    for i in range(1,len(Pall)):
        dP=Pall[i]-Pall[i-1]
        ds=strain[i-1]-strain[i-2] if i>=2 else strain[0]
        out.append(ds/dP)
    return out
