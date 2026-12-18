# UPDATED_PARAMETER_IDENTIFIABILITY.md — M9.11 (supersedes M9.7 conclusion)

## The M9.7 conclusion was computed with the WRONG observation operator.
M9.7 concluded "only M_conf is identifiable." That analysis assumed the data were
LOADED-state thickness. With the correct operator (RESIDUAL thickness) the picture
inverts.

## Identifiability with the correct (residual) operator
- RESIDUAL thickness is controlled by kappa (irreversible compaction) and is, to first
  order, INSENSITIVE to the equilibrium elastic modulus M_conf, because elastic strain
  recovers on unloading.
  => kappa, kappa_max, H_c ARE identifiable from residual-thickness data.
  => M_conf is NOT identifiable from residual thickness alone.
- To identify M_conf one needs a LOADED-state observable: in-situ thickness under load
  (not measured), the loaded transport A_obs, or recovery dynamics.

## Consequence for calibration staging
Phase 1 (mechanics) must be split:
  1a. Calibrate {kappa_max, H_c} (and eta_k bound) against RESIDUAL thickness (Fig1B blue).
  1b. Constrain M_conf independently: from A_obs (loaded) via the transport model, or
      from a literature/large-strain foam modulus, or from a loaded-state measurement.
      DO NOT fit M_conf to residual thickness.

## Parameter status table (corrected)
| Parameter   | Identifiable from residual thickness? | Needs                        |
|-------------|----------------------------------------|------------------------------|
| kappa_max   | YES                                    | Fig1B blue                   |
| H_c         | YES (curve shape)                      | Fig1B blue intermediate pts  |
| eta_k       | bounded only                           | time-resolved data           |
| M_conf      | NO                                     | loaded observable / A_obs    |
| mu_neq,eta_D| from recovery dynamics only            | time-resolved recovery       |

## Verification required before asserting the above
Run benchmarks/calibration/post_unloading_audit.py and confirm numerically that:
(a) residual thickness is ~flat vs M_conf but strongly sensitive to kappa_max;
(b) the LOADED thickness is sensitive to M_conf.
This separates the two parameter groups cleanly.
