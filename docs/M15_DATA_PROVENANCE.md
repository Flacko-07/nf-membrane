# M15 dataset provenance and experimental compatibility

## Provenance statement

M15's training and test targets are generated locally by `research/m15_tensorial_gnn/data.py` and `pore_network.py`. There are no imported measurements, digitized pore images, molecular records, learned weights from external projects or gas-transport labels. Every sample and the benchmark manifest are marked **synthetic**. The independent ground truth is the finite-graph solution of Kirchhoff conservation with cylindrical Poiseuille edges.

The data generator records seed 1515; split seed 1516; 4 nodes per axis; nominal cell side 1 micrometre; nominal throat radius 70 nm; water-like viscosity 1 mPa s; independent random parent networks; optional face diagonals; three affine deformation states; and a damaged network state returned to `F=I` with an 8% subset of throat conductances multiplied by 0.35. These parameters are benchmark design choices, not observed NF/RO distributions.

## Existing experimental sources

The tracked source register and external evidence inventory document Davenport (A1/A2), Danalou, Ding, Ranieri and Wu sources. Their reported observables include separate-state thickness, surface intrusion, support resistance, porosity and composite permeance. No record contains a complete same-specimen loaded 3D pore/throat graph paired with a directional aqueous support-permeability tensor and composite flux at matching pressure/time, with uncertainties and sample IDs. The existence of micrographs or a scalar pore-size distribution would not supply missing graph connectivity. Commercial chemistry is insufficiently specified for a polymer molecular graph.

| Required feature | Present project evidence | M15 decision |
|---|---|---|
| 3D loaded support pore/throat geometry | No state-matched pore-resolved dataset | Synthetic graphs only |
| Directional connectivity or support `K` tensor | No paired measured tensor | Learned labels from independent synthetic network solver |
| Simultaneous loaded deformation and transport | Not available | Prescribed affine synthetic `F` states |
| Polyamide/support contact and void connectivity | No independent paired graph | No interface graph or fitted-Q proxy |
| Commercial membrane molecular identity | Not established in source register | No molecular graph |
| Measurement uncertainty and replicates for graph targets | Not available | Cluster bootstrap is over synthetic parent graphs only |

The acquisition plan is same-specimen wet 3D morphology under pressure, state-matched isolated support transport in at least three directions, loaded deformation and recovery tracking, PA/support interface accessibility measurements, pressure/feed/temperature/time metadata, replicate IDs, and uncertainty propagation. A held-out membrane/sample family is required before experimental generalization can be assessed. Gas permeability cannot stand in for aqueous NF/RO performance.
