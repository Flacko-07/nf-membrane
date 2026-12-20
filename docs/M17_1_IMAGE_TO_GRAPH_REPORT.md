# M17.1 Image-to-Graph Report

## Input decision

Audited real files are unsuitable as NF270 support pore-network inputs. `NF270.tif` is an AFM-style 2D surface-height map with an embedded 2.0 µm scale bar and approximately 19 nm/pixel raster scale. It is not a support cross-section and cannot expose through-thickness connectivity; a 50 nm feature would occupy only about 2.6 pixels, below the conservative four-pixel minimum even before optical, raster and segmentation uncertainty. The BMP is a one-dimensional AFM height profile plot with 225.75 µm scan length, not a 2D image. Its “wet” filename does not verify sample state.

Consequently, no segmentation mask, pore/throat table, graph or permeability prediction was created from either real image. The prototype returns a failed quality assessment for both and blocks pipeline use. It cannot build 3D structure from one 2D view or infer directional transport from image morphology.

## Isolated prototype

`research/m17_1_image_graph/` provides RGB loading, a scale/modality/resolution quality gate, optional percentile contrast stretch, explicit grayscale threshold segmentation, threshold-sensitivity diagnostics, connected-region identification, connected unlabelled bridge identification between supplied pore-region labels, graph statistics, visualization, and provenance-carrying output bundles. Candidate edges are tagged `CANDIDATE_2D_BRIDGE`; they are not measured 3D throats. Threshold sensitivity is not calibrated segmentation uncertainty. An absent scale remains null. There is no physical solver or permeability output. Machine-readable rejection results are in `research_data/m17_1/metadata/image_quality_assessment.json`.

## Software tests

`tests/test_m17_1_image_graph.py` creates a small controlled synthetic raster with known dark regions and a bridge. It checks threshold segmentation, candidate adjacency and that a surface input is rejected for network use. These tests validate code behavior only; the fixture is synthetic and has no NF270 scientific meaning. Run using `py -3.14 -m unittest discover -s tests -p "test_m17*.py" -v`.
