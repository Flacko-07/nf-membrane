"""Small 2D image prototype; candidate edges are never 3D measurements."""
from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw


def load_image(path: str | Path) -> Image.Image:
    """Load a local raster as RGB without modifying its source bytes."""
    with Image.open(path) as source:
        return source.convert("RGB").copy()


def assess_image(*, width_px: int, height_px: int, modality: str | None,
                 image_kind: str, physical_scale_m_per_px: float | None,
                 target_feature_min_m: float = 50e-9, minimum_pixels_per_feature: float = 4.0) -> dict[str, Any]:
    """Reject inputs without confirmed modality, geometry, scale or resolution."""
    reasons: list[str] = []
    if width_px <= 0 or height_px <= 0:
        reasons.append("invalid raster dimensions")
    if not modality:
        reasons.append("imaging modality is not established")
    if image_kind not in {"surface", "cross_section", "line_profile"}:
        reasons.append("image geometry is not established")
    if image_kind == "line_profile":
        reasons.append("one-dimensional profile cannot represent a two-dimensional pore network")
    if physical_scale_m_per_px is None or physical_scale_m_per_px <= 0:
        reasons.append("physical pixel scale is unavailable or invalid")
        pixels_per_feature = None
    else:
        pixels_per_feature = target_feature_min_m / physical_scale_m_per_px
        if pixels_per_feature < minimum_pixels_per_feature:
            reasons.append("target pore/throat feature is below conservative pixel-resolution threshold")
    if image_kind == "surface":
        reasons.append("surface topography does not reveal through-thickness support connectivity")
    return {
        "width_px": width_px,
        "height_px": height_px,
        "modality": modality,
        "image_kind": image_kind,
        "physical_scale_m_per_px": physical_scale_m_per_px,
        "target_feature_min_m": target_feature_min_m,
        "pixels_per_target_feature": pixels_per_feature,
        "quantitative_2d_graph_eligible": not reasons,
        "reasons": reasons,
        "evidence_class": "IMAGE_METADATA_ASSESSMENT",
    }


def segment_dark_pixels(image: Image.Image, threshold: int) -> list[list[bool]]:
    """Simple, explicit threshold segmentation for controlled software tests."""
    if not 0 <= threshold <= 255:
        raise ValueError("threshold must be in [0,255]")
    gray = image.convert("L")
    return [[gray.getpixel((x, y)) < threshold for x in range(gray.width)] for y in range(gray.height)]


def enhance_contrast(image: Image.Image, low: int = 2, high: int = 98) -> Image.Image:
    """Optional percentile stretch; caller must record that it was applied."""
    if not 0 <= low < high <= 100:
        raise ValueError("percentiles must satisfy 0 <= low < high <= 100")
    gray = image.convert("L")
    hist = gray.histogram()
    total = sum(hist)
    def quantile(q: int) -> int:
        target = total * q / 100
        cumulative = 0
        for value, count in enumerate(hist):
            cumulative += count
            if cumulative >= target:
                return value
        return 255
    lo, hi = quantile(low), quantile(high)
    if hi <= lo:
        return gray.copy()
    return gray.point([round(max(0, min(255, (v - lo) * 255 / (hi - lo)))) for v in range(256)])


def segmentation_sensitivity(image: Image.Image, threshold: int, delta: int = 5) -> dict[str, Any]:
    """Threshold perturbation diagnostic; it is not a calibrated uncertainty."""
    if delta < 0:
        raise ValueError("delta must be nonnegative")
    masks = [segment_dark_pixels(image, max(0, threshold - delta)),
             segment_dark_pixels(image, threshold),
             segment_dark_pixels(image, min(255, threshold + delta))]
    def iou(a: list[list[bool]], b: list[list[bool]]) -> float:
        inter = sum(x and y for ar, br in zip(a, b) for x, y in zip(ar, br))
        union = sum(x or y for ar, br in zip(a, b) for x, y in zip(ar, br))
        return 1.0 if union == 0 else inter / union
    return {"thresholds": [max(0, threshold-delta), threshold, min(255, threshold+delta)],
            "foreground_pixels": [sum(sum(row) for row in m) for m in masks],
            "iou_to_nominal": [iou(masks[1], m) for m in masks],
            "uncertainty_class": "THRESHOLD_SENSITIVITY_ONLY"}


def _neighbors4(y: int, x: int, height: int, width: int):
    if y:
        yield y - 1, x
    if y + 1 < height:
        yield y + 1, x
    if x:
        yield y, x - 1
    if x + 1 < width:
        yield y, x + 1


def identify_regions(mask: list[list[bool]]) -> tuple[list[list[int]], list[dict[str, Any]]]:
    """Label connected foreground regions as candidate 2D pore regions."""
    h = len(mask)
    if not h or not mask[0] or any(len(row) != len(mask[0]) for row in mask):
        raise ValueError("mask must be nonempty and rectangular")
    w = len(mask[0]); labels = [[0] * w for _ in range(h)]; regions = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or labels[y][x]:
                continue
            ident = len(regions) + 1; q = deque([(y, x)]); labels[y][x] = ident; coords = []
            while q:
                cy, cx = q.popleft(); coords.append((cx, cy))
                for ny, nx in _neighbors4(cy, cx, h, w):
                    if mask[ny][nx] and not labels[ny][nx]:
                        labels[ny][nx] = ident; q.append((ny, nx))
            regions.append({"node_id": ident, "pixel_count": len(coords),
                "centroid_px": [sum(a for a, _ in coords)/len(coords), sum(b for _, b in coords)/len(coords)]})
    return labels, regions


def candidate_graph(mask: list[list[bool]], pore_labels: list[list[int]],
                    physical_scale_m_per_px: float | None) -> dict[str, Any]:
    """Connect labelled synthetic pore regions through unlabelled mask bridges.

    Positive labels identify pore-body regions supplied by the caller. A bridge
    is a connected mask component with zero pore label touching two or more
    labelled regions. Such edges remain candidate 2D connections, not measured
    3D throats or hydraulic conductances.
    """
    h = len(mask)
    if h == 0 or len(pore_labels) != h:
        raise ValueError("mask and labels must have the same nonzero height")
    w = len(mask[0])
    if w == 0 or any(len(row) != w for row in mask + pore_labels):
        raise ValueError("mask and labels must be rectangular and have equal widths")
    if physical_scale_m_per_px is not None and physical_scale_m_per_px <= 0:
        raise ValueError("physical scale must be positive or None")
    ids = sorted({int(v) for row in pore_labels for v in row if int(v) > 0})
    nodes = []
    for label in ids:
        coords = [(x, y) for y in range(h) for x in range(w) if pore_labels[y][x] == label]
        nodes.append({"node_id": label, "centroid_px": [sum(x for x, _ in coords) / len(coords),
                      sum(y for _, y in coords) / len(coords)], "pixel_count": len(coords)})
    seen: set[tuple[int, int]] = set()
    edges: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or pore_labels[y][x] > 0 or (y, x) in seen:
                continue
            q = deque([(y, x)]); seen.add((y, x)); touched: set[int] = set(); bridge_pixels = 0
            while q:
                cy, cx = q.popleft(); bridge_pixels += 1
                for ny, nx in _neighbors4(cy, cx, h, w):
                    label = int(pore_labels[ny][nx])
                    if label > 0:
                        touched.add(label)
                    elif mask[ny][nx] and (ny, nx) not in seen:
                        seen.add((ny, nx)); q.append((ny, nx))
            if len(touched) >= 2:
                ordered = sorted(touched)
                for i, a in enumerate(ordered):
                    for b in ordered[i + 1:]:
                        edges.add((a, b))
    return {
        "nodes": nodes,
        "edges": [{"source": a, "target": b, "edge_class": "CANDIDATE_2D_BRIDGE"} for a, b in sorted(edges)],
        "physical_scale_m_per_px": physical_scale_m_per_px,
        "graph_dimension": 2,
        "hydraulic_permeability": None,
        "evidence_class": "SYNTHETIC_SOFTWARE_FIXTURE" if physical_scale_m_per_px is None else "IMAGE_INFERRED_2D_CANDIDATES",
        "limitations": ["not a 3D graph", "candidate bridges are not measured throats", "no hydraulic solver or permeability inference"],
    }


def graph_statistics(graph: dict[str, Any]) -> dict[str, Any]:
    """Summarize candidate graph topology without hydraulic interpretation."""
    n = len(graph["nodes"]); m = len(graph["edges"]); degree = {x["node_id"]: 0 for x in graph["nodes"]}
    for edge in graph["edges"]:
        degree[edge["source"]] += 1; degree[edge["target"]] += 1
    return {"node_count": n, "candidate_edge_count": m,
            "degree_by_node": degree, "mean_candidate_degree": (sum(degree.values())/n if n else None),
            "simple_graph_density": (2*m/(n*(n-1)) if n > 1 else 0.0),
            "graph_dimension": graph.get("graph_dimension"),
            "evidence_class": graph.get("evidence_class")}


def visualize_graph(image: Image.Image, graph: dict[str, Any], scale: int = 5) -> Image.Image:
    """Return a display-only overlay; visualization does not add measurements."""
    if scale < 1:
        raise ValueError("scale must be positive")
    base = image.convert("RGB").resize((image.width*scale, image.height*scale))
    draw = ImageDraw.Draw(base)
    points = {n["node_id"]: (round(n["centroid_px"][0]*scale), round(n["centroid_px"][1]*scale))
              for n in graph["nodes"]}
    for e in graph["edges"]:
        draw.line((points[e["source"]], points[e["target"]]), fill=(255, 0, 0), width=max(1, scale))
    for point in points.values():
        x, y = point; r = max(2, scale)
        draw.ellipse((x-r, y-r, x+r, y+r), outline=(0, 255, 0), width=max(1, scale//2))
    return base


def save_bundle(output_dir: str | Path, source_path: str | Path, quality: dict[str, Any],
                image: Image.Image, mask: list[list[bool]], graph: dict[str, Any],
                settings: dict[str, Any]) -> None:
    """Save derived products with provenance; never overwrite an existing bundle."""
    out = Path(output_dir)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"refusing to overwrite derived output bundle: {out}")
    out.mkdir(parents=True, exist_ok=True)
    source = Path(source_path)
    mask_img = Image.new("L", (len(mask[0]), len(mask)), 0)
    mask_img.putdata([255 if v else 0 for row in mask for v in row])
    image.save(out / "processed_image.png")
    mask_img.save(out / "segmentation_mask.png")
    overlay = visualize_graph(image, graph)
    overlay.save(out / "graph_overlay.png")
    manifest = {"source_path": str(source), "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "quality_assessment": quality, "algorithm_settings": settings,
                "graph": graph, "graph_statistics": graph_statistics(graph),
                "evidence_class": graph.get("evidence_class")}
    with (out / "graph_manifest.json").open("w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2); f.write("\n")
