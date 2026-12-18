# M9.13 A1 Data Audit

## Objective
Determine if the A1 (commercial SW30-XLE) dataset contains sufficient independent measurements to validate the coupled mechanics-transport hypothesis without transferring parameters from the A2 (Sepro PS20) dataset.

## Data Inventory
- **A1 Support Thickness**: Figure 1B (blue series). 4 points (30, 70, 110, 150 bar). Represents *residual* (post-unloading) thickness.
- **A1 Composite Permeance**: Figure 1B (red series). 4 points (30, 70, 110, 150 bar). Represents *loaded* (in-situ) permeance.
- **Support Permeability (Fig 5)**: The metadata in `davenport_fig5_support_permeability_wpd.csv` explicitly identifies this as `A2_related_PSF_support_not_A1`. Davenport synthesized TFCs on Sepro PS20 to allow removal of the selective layer and independent testing of the support.
- **Surface Porosity & Effective Thickness (Table 1)**: Derived from the PSDs in Fig 6, which were measured on the compacted Sepro PS20 support layers.

## Conclusion
The A1 dataset lacks independent support transport measurements (support permeability, surface porosity). Therefore, a coupled mechanics-transport validation on A1 is **BLOCKED** to prevent illegal A2->A1 parameter transfer.
