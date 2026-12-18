"""History-preserving actual-solver observation operator checks."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmarks.m11_forward_observation_model import Experiment, simulate_experiment


def main():
    experiment = Experiment(
        pressure_bar=30.0, ramp_s=300.0, hold_s=600.0, unload_s=300.0,
        recovery_times_s=(60.0, 300.0, 1800.0, 7200.0), dt_s=10.0)
    results = {model: simulate_experiment(
        model, experiment,
        {"support_stiffness_scale": 5.0, "eta_D_scale": 1.0,
         "eta_k_scale": 1.0, "support_k0_scale": 1.0})
        for model in ("M0", "M1", "M2")}

    for model, result in results.items():
        obs = result["observations"]
        assert obs["loaded"]["loaded_permeance_lmh_bar"] > 0.0
        assert len(obs["loaded"]["local_axial_stretches"]) == 2
        assert len(obs["pressure_hold"]) >= 2
        assert len(obs["recovery"]) == 4
        assert obs["unloaded_residual"]["pressure_bar"] == 0.0
        assert all(sample["time_s"] > 0.0 for sample in obs["recovery"])
    assert abs(results["M0"]["observations"]["recovery"][-1]["support_thickness_ratio"] - 1.0) < 1e-8
    assert results["M1"]["observations"]["recovery"][-1]["support_thickness_ratio"] > 0.9999
    assert results["M2"]["observations"]["recovery"][-1]["support_thickness_ratio"] < \
           results["M1"]["observations"]["recovery"][-1]["support_thickness_ratio"] - 0.02
    assert results["M2"]["observations"]["final_state"]["kap"][1] > 0.0
    print("PASS actual layered load/hold/unload/recovery states and seven observation channels")
    print("PASS M0 elastic recovery, M1 delayed recovery, and M2 persistent compacted set")


if __name__ == "__main__":
    main()
