"""Regression checks for rank-aware M10 Fisher-information reporting."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmarks.m10_synthetic_identifiability import fisher_identifiability


def main():
    deficient = fisher_identifiability(
        np.array([[1.0, 1.0, 0.0], [0.0, 0.0, 2.0]]),
        ["a", "b", "c"])
    assert deficient["jacobian_rank"] == 2
    assert len(deficient["nullspace_directions"]) == 1
    assert deficient["parameter_identifiability"]["a"]["status"] == "unbounded"
    assert deficient["parameter_identifiability"]["b"]["status"] == "unbounded"
    assert deficient["parameter_identifiability"]["c"]["status"] == "locally_estimable"
    assert deficient["parameter_identifiability"]["a"]["local_crlb_sd"] is None
    assert deficient["full_rank_log_parameter_covariance"] is None

    full_rank = fisher_identifiability(np.diag([2.0, 4.0]), ["x", "y"])
    assert full_rank["jacobian_rank"] == 2
    assert full_rank["parameter_identifiability"]["x"]["status"] == "locally_estimable"
    assert np.isclose(full_rank["parameter_identifiability"]["x"]["local_crlb_sd"], 0.5)
    assert np.isclose(full_rank["parameter_identifiability"]["y"]["local_crlb_sd"], 0.25)
    covariance = np.asarray(full_rank["full_rank_log_parameter_covariance"])
    assert np.allclose(covariance, np.diag([0.25, 0.0625]))
    print("PASS rank-deficient Fisher: nullspace directions explicit; affected parameter CRLBs unbounded")
    print("PASS full-rank Fisher: covariance and parameter CRLBs match exact linear solution")


if __name__ == "__main__":
    main()
