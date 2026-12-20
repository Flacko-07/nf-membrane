"""Controlled synthetic software tests; these are not membrane evidence."""
from __future__ import annotations

import unittest

from PIL import Image

from research.m17_1_image_graph.pipeline import (
    assess_image,
    candidate_graph,
    graph_statistics,
    identify_regions,
    segment_dark_pixels,
    segmentation_sensitivity,
)


class ImageGraphPrototypeTests(unittest.TestCase):
    def test_threshold_segmentation_on_synthetic_image(self) -> None:
        image = Image.new("L", (3, 2), 255)
        image.putpixel((1, 0), 0)
        mask = segment_dark_pixels(image, threshold=128)
        self.assertEqual(mask, [[False, True, False], [False, False, False]])

    def test_candidate_bridge_between_two_synthetic_regions(self) -> None:
        mask = [[True, True, True, True, True]]
        labels = [[1, 1, 0, 2, 2]]
        graph = candidate_graph(mask, labels, physical_scale_m_per_px=1e-6)
        self.assertEqual([n["node_id"] for n in graph["nodes"]], [1, 2])
        self.assertEqual((graph["edges"][0]["source"], graph["edges"][0]["target"]), (1, 2))
        self.assertEqual(graph["edges"][0]["edge_class"], "CANDIDATE_2D_BRIDGE")
        self.assertIsNone(graph["hydraulic_permeability"])

    def test_surface_map_quality_gate_rejects_support_network_use(self) -> None:
        result = assess_image(width_px=704, height_px=576, modality="AFM",
            image_kind="surface", physical_scale_m_per_px=19e-9,
            target_feature_min_m=50e-9)
        self.assertFalse(result["quantitative_2d_graph_eligible"])
        self.assertIn("surface topography does not reveal through-thickness support connectivity", result["reasons"])

    def test_line_profile_without_scale_is_rejected(self) -> None:
        result = assess_image(width_px=1906, height_px=962, modality="AFM",
            image_kind="line_profile", physical_scale_m_per_px=None)
        self.assertFalse(result["quantitative_2d_graph_eligible"])
        self.assertTrue(any("one-dimensional" in reason for reason in result["reasons"]))

    def test_region_identification_and_graph_statistics(self) -> None:
        labels, regions = identify_regions([[True, False, True], [True, False, True]])
        graph = candidate_graph([[True, True, True], [True, True, True]], labels, None)
        stats = graph_statistics(graph)
        self.assertEqual(len(regions), 2)
        self.assertEqual(stats["node_count"], 2)
        self.assertEqual(stats["candidate_edge_count"], 1)

    def test_threshold_sensitivity_is_explicitly_not_calibrated(self) -> None:
        image = Image.new("L", (2, 1), 127)
        summary = segmentation_sensitivity(image, threshold=128, delta=2)
        self.assertEqual(summary["uncertainty_class"], "THRESHOLD_SENSITIVITY_ONLY")
        self.assertEqual(summary["foreground_pixels"], [0, 2, 2])


if __name__ == "__main__":
    unittest.main()
