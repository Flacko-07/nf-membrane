"""
membrane/layered.py - Milestone 5: 1D two-layer through-thickness BVP, full model.

Each cell j is a full-model material point (lam_j, ev_j, kappa_j) with layer params.
Effective stress (Terzaghi alpha=1, from total momentum + seepage drag):
    sigma'_j = p_j - p_f;  q = dp/(mu_w*sum(delta_j/k_j));  delta_j = lam_j*dX_j.
Feed face total traction -p_f; support face u=0.

History-consistent staggered solve: internal variables are ALWAYS integrated from the
previous committed state (t^n) over dt via update_stress; the inner loop iterates the
TARGET effective stress to flow consistency (secant-accelerated scalar flux fixed point),
never accumulating history. dp=0 handled without division by zero.
Reuses verified modules: core.visco_compaction, membrane.{compaction,transport}. SI units.
"""
from dataclasses import dataclass
import numpy as np
import core.visco_compaction as vc
from membrane.compaction import porosity, permeability
from membrane.transport import solve_flux, pressure_profile

@dataclass
class Layer:
    name: str; H: float; N: int
    params: object; phi0: float; k0: float

class Stack:
    def __init__(self, layers, mu_w=8.9e-4):
        if not np.isfinite(mu_w) or mu_w <= 0.0:
            raise ValueError("mu_w must be finite and positive")
        if not layers or any(l.N <= 0 or l.H <= 0.0 or l.phi0 <= 0.0 or l.phi0 >= 1.0 or l.k0 <= 0.0
                             for l in layers):
            raise ValueError("layers require N>0, H>0, 0<phi0<1, and k0>0")
        self.layers = layers; self.mu_w = mu_w
        self.dX = np.concatenate([np.full(l.N, l.H/l.N) for l in layers])
        self.phi0 = np.concatenate([np.full(l.N, l.phi0) for l in layers])
        self.k0 = np.concatenate([np.full(l.N, l.k0) for l in layers])
        self.prm = [l.params for l in layers for _ in range(l.N)]
        self.n = len(self.dX); self.slices = []; o = 0
        for l in layers:
            self.slices.append(slice(o, o+l.N)); o += l.N

    def initial(self):
        return {"lam": np.ones(self.n), "ev": np.zeros(self.n), "kap": np.zeros(self.n), "q": 0.0}

    def geometry(self, lam):
        delta = lam*self.dX
        phi = np.array([porosity(lam[j], self.phi0[j]) for j in range(self.n)])
        k = np.array([permeability(phi[j], self.phi0[j], self.k0[j]) for j in range(self.n)])
        return delta, phi, k

    def _solve_cells(self, sig, lam_n, ev_n, kap_n, dt):
        lam = np.empty(self.n); ev = np.empty(self.n); kap = np.empty(self.n)
        for j in range(self.n):
            lam[j], ev[j], kap[j], _, _ = vc.update_stress(sig[j], lam_n[j], ev_n[j], kap_n[j], dt, self.prm[j])
        return lam, ev, kap

    def step(self, dp, dt, st, tol=1e-11, max_inner=80):
        if not np.isfinite(dp) or dp < 0.0:
            raise ValueError("dp must be finite and non-negative")
        if not np.isfinite(dt) or dt < 0.0:
            raise ValueError("dt must be finite and non-negative")
        if not np.isfinite(tol) or tol <= 0.0:
            raise ValueError("tol must be finite and positive")
        if not isinstance(max_inner, int) or max_inner < 1:
            raise ValueError("max_inner must be a positive integer")
        for key in ("lam", "ev", "kap"):
            if key not in st or np.shape(st[key]) != (self.n,) or not np.all(np.isfinite(st[key])):
                raise ValueError(f"state field {key!r} must be a finite vector of length {self.n}")
        if "q" not in st or not np.isfinite(st["q"]) or st["q"] < 0.0:
            raise ValueError("state flux q must be finite and non-negative")
        lam_n, ev_n, kap_n = st["lam"], st["ev"], st["kap"]
        delta_n, _, k_n = self.geometry(lam_n)
        if dp <= 0.0:
            lam, ev, kap = self._solve_cells(np.zeros(self.n), lam_n, ev_n, kap_n, dt)
            delta, phi, k = self.geometry(lam)
            return {"lam": lam, "ev": ev, "kap": kap, "q": 0.0}, \
                   {"inner": 1, "dq": 0.0, "force_res": 0.0, "closure": 0.0,
                    "sig": np.zeros(self.n), "phi": phi, "k": k, "delta": delta}
        q = st["q"] if st["q"] > 0.0 else solve_flux(dp, self.mu_w, delta_n, k_n)
        delta, k = delta_n, k_n
        q_prev = r_prev = None; dq = 1.0; converged = False
        for inner in range(max_inner):
            p = pressure_profile(dp, self.mu_w, q, delta, k)
            lam, ev, kap = self._solve_cells(p - dp, lam_n, ev_n, kap_n, dt)
            delta, phi, k = self.geometry(lam)
            g = solve_flux(dp, self.mu_w, delta, k)
            r = q - g; dq = abs(r)/max(g, 1e-300)
            if dq < tol:
                q = g; converged = True; break
            if q_prev is not None and abs(r - r_prev) > 1e-300:
                q_next = q - r*(q - q_prev)/(r - r_prev)     # secant acceleration
                if q_next <= 0.0: q_next = 0.5*(q + g)
            else:
                q_next = 0.5*(q + g)
            q_prev, r_prev = q, r; q = q_next
        if not converged:
            raise RuntimeError(
                f"Stack.step flux iteration failed after {max_inner} iterations; "
                f"relative closure residual={dq:.6e} (tolerance={tol:.6e})"
            )
        p = pressure_profile(dp, self.mu_w, q, delta, k)
        force_res = max(abs(vc.pk1_33(lam[j], ev[j], kap[j], self.prm[j]) - (p[j]-dp)) for j in range(self.n))
        closure = abs(dp - self.mu_w*q*float(np.sum(delta/k)))
        return {"lam": lam, "ev": ev, "kap": kap, "q": q}, \
               {"inner": inner+1, "dq": dq, "force_res": force_res, "closure": closure,
                "sig": p-dp, "phi": phi, "k": k, "delta": delta}

    def resistance(self, st):
        delta, _, k = self.geometry(st["lam"]); return float(np.sum(delta/k))

    def layer_thickness_ratio(self, st):
        delta, _, _ = self.geometry(st["lam"])
        return [float(np.sum(delta[s])/l.H) for l, s in zip(self.layers, self.slices)]
