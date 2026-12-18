"""Controlled pressure histories A-D + residual-permeance probe. Times [s], p [Pa]."""
import numpy as np

def ramp_hold_release(t, dp_max, t_ramp, t_hold, t_release):
    t = np.asarray(t, float)
    t1, t2, t3 = t_ramp, t_ramp + t_hold, t_ramp + t_hold + t_release
    return np.piecewise(t,
        [t < 0, (t >= 0) & (t < t1), (t >= t1) & (t < t2), (t >= t2) & (t < t3), t >= t3],
        [0.0, lambda t: dp_max * t / t1, dp_max, lambda t: dp_max * (1 - (t - t2) / t_release), 0.0])

def protocol(name, T=7200.0, dp_max=1.0e6):
    if name == "A": return lambda t: np.where((t >= 0) & (t <= T), dp_max, 0.0)
    if name == "B": return lambda t: ramp_hold_release(t, dp_max, 300, 3000, 300)
    if name == "C":
        def c(t):
            t = np.asarray(t, float); tc = np.mod(t, 1200.0)
            return np.where(t <= T, ramp_hold_release(tc, dp_max, 100, 400, 100), 0.0)
        return c
    if name.startswith("D"):
        hold = {"D1": 600.0, "D2": 3600.0, "D3": 7200.0}[name]
        return lambda t: np.where((t >= 0) & (t < hold), dp_max, 0.0)
    raise ValueError(name)

def probe(t, t_start, p_probe=1.0e5, duration=60.0):
    return np.where((t >= t_start) & (t < t_start + duration), p_probe, 0.0)
