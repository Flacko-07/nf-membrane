"""membrane/transport_models.py — M9.6 transport-model comparison.
ADDITIVE module. Does not modify core/ or the verified membrane/layered.py.
All permeances in SI [m/(s.Pa)] internally; LMH/bar used only at I/O.

Model 1  Darcy-only series (our existing formulation, resistance form)
Model 2  Effective selective thickness (Davenport 2020 Table 1)
Model 4  Danalou 2026 coupled: smooth+nodule parallel paths, Ramon-Hoek K,
         disconnected-nodule fraction Q (SI eqs S8-S20)
"""
LMH_BAR = 2.7777777778e-12   # m/(s.Pa) per LMH/bar

def to_si(a_lmh_bar):   return a_lmh_bar * LMH_BAR
def to_lmh(a_si):       return a_si / LMH_BAR

def series(*A):
    """Resistances in series: 1/A_tot = sum(1/A_i). SI in, SI out."""
    if any(a <= 0 for a in A): raise ValueError("permeances must be positive")
    return 1.0 / sum(1.0 / a for a in A)

def darcy_permeance(k, mu, L):
    """Support Darcy permeance k/(mu*L). k[m^2], mu[Pa.s], L[m] -> m/(s.Pa)."""
    return k / (mu * L)

def effective_thickness_permeance(A_int, dx, dx_eff):
    """Davenport: A_obs = A_int * (dx/dx_eff). Verified from Table 1 alone."""
    return A_int * dx / dx_eff

class Danalou:
    """Danalou 2026 SI Section S4. Geometry from Li et al. cryo-ET."""
    def __init__(self, P_PA, delta_smooth, S_smooth, delta_wall, S_nodule,
                 S_nodule_1, S_base_1, N_nodules):
        self.P_PA = P_PA; self.ds = delta_smooth; self.Ss = S_smooth
        self.dw = delta_wall; self.Sn = S_nodule
        self.Sn1 = S_nodule_1; self.Sb1 = S_base_1; self.N = N_nodules

    def A_smooth(self, K):        # eq S12
        return (self.P_PA / self.ds) * self.Ss * K

    def A_nodule_total(self):     # eq S13 (K-independent)
        return (self.P_PA / self.dw) * self.Sn

    def A_nodule_1(self):         # eq S16
        return (self.P_PA / self.dw) * self.Sn1

    def A_base_1(self, K):        # eq S17
        return (self.P_PA / self.ds) * self.Sb1 * K

    def A_closed_1(self, K):      # eq S15 (series: nodule wall then dense base)
        return series(self.A_nodule_1(), self.A_base_1(K))

    def A_PA(self, K, Q=0.0):
        """eq S19. Q=0 -> eq S11 (all nodules connected)."""
        return self.A_smooth(K) + self.N * ((1.0 - Q) * self.A_nodule_1()
                                            + Q * self.A_closed_1(K))

    def A_TFC(self, K, A_sup, Q=0.0):   # eq S14 / S20
        return series(self.A_PA(K, Q), A_sup)
