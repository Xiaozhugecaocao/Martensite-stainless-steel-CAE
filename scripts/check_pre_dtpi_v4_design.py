#!/usr/bin/env python3
"""Check the V4 design with exact rational coordinates; do not invoke Abaqus.

This is a design calculation, not a CAE builder, solver input generator, or
actual-model readback. Running it writes only design-check.json and layout.svg
under verification/pre-dtpi/v4/. No third-party Python packages are required.
"""

import hashlib
import json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "verification" / "pre-dtpi" / "v4"


def build_design():
    """Enumerate independent rectangles and merge their exact corner positions."""
    wall_x = [F(47, 2) + F(5, 2) * k for k in range(83)]
    wall_y = [F(8) + F(12, 5) * j for j in range(21)]
    base_x = [F(0), F(10)] + wall_x + [F(242), F(252)]
    base_y = [F(v) for v in (0, 2, 4, 6, 8)]
    cells = []
    for region, xs, ys in (("base", base_x, base_y), ("wall", wall_x, wall_y)):
        for row, (y1, y2) in enumerate(zip(ys, ys[1:]), 1):
            for col, (x1, x2) in enumerate(zip(xs, xs[1:]), 1):
                cells.append((region, row, col, ((x1, y1), (x2, y1),
                                               (x2, y2), (x1, y2))))
    return cells, base_x, base_y, wall_x, wall_y


def signed_area(corners):
    return sum(a[0] * b[1] - a[1] * b[0]
               for a, b in zip(corners, corners[1:] + corners[:1])) / 2


def analyse(cells):
    nodes = set()
    region_nodes = {"base": set(), "wall": set()}
    edges = Counter()
    counts = Counter()
    areas = Counter()
    positive = True
    for region, row, col, corners in cells:
        counts[region] += 1
        nodes.update(corners)
        region_nodes[region].update(corners)
        area = signed_area(corners)
        positive = positive and area > 0
        areas[region] += area
        for a, b in zip(corners, corners[1:] + corners[:1]):
            edges[tuple(sorted((a, b)))] += 1
    boundary = [edge for edge, count in edges.items() if count == 1]
    perimeter = sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in boundary)
    shared = region_nodes["base"] & region_nodes["wall"]

    # Graph traversal independently checks that the assembled design is connected.
    adjacent = {node: set() for node in nodes}
    for a, b in edges:
        adjacent[a].add(b)
        adjacent[b].add(a)
    visited = set()
    pending = [next(iter(nodes))]
    while pending:
        node = pending.pop()
        if node in visited:
            continue
        visited.add(node)
        pending.extend(adjacent[node] - visited)

    left = {p for p in nodes if p[1] == 0 and F(0) <= p[0] <= F(10)}
    right = {p for p in nodes if p[1] == 0 and F(242) <= p[0] <= F(252)}
    bc01 = {(F(0), F(0), "U1"), (F(0), F(0), "U2"),
            (F(252), F(0), "U2")}
    bc02 = {(x, y, "U2") for x, y in left | right} | {(F(0), F(0), "U1")}

    # Counts for disjoint exterior-edge regions. Shared corner nodes may overlap.
    selectors = {
        "base_bottom": lambda a, b: a[1] == b[1] == 0,
        "base_left": lambda a, b: a[0] == b[0] == 0,
        "base_right": lambda a, b: a[0] == b[0] == 252,
        "base_top_left_exposed": lambda a, b: a[1] == b[1] == 8 and max(a[0], b[0]) <= F(47, 2),
        "base_top_right_exposed": lambda a, b: a[1] == b[1] == 8 and min(a[0], b[0]) >= F(457, 2),
        "wall_left": lambda a, b: a[0] == b[0] == F(47, 2) and min(a[1], b[1]) >= 8,
        "wall_right": lambda a, b: a[0] == b[0] == F(457, 2) and min(a[1], b[1]) >= 8,
        "wall_top": lambda a, b: a[1] == b[1] == 56,
    }
    regions = {}
    classified_edges = []
    for name, predicate in selectors.items():
        selected = [e for e in boundary if predicate(*e)]
        classified_edges.extend(selected)
        regions[name] = {
            "element_edges": len(selected),
            "unique_nodes": len({p for e in selected for p in e}),
            "length_mm": float(sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in selected)),
        }

    actual = {
        "wall_elements": counts["wall"],
        "base_elements": counts["base"],
        "total_elements": len(cells),
        "wall_nodes_including_interface": len(region_nodes["wall"]),
        "base_nodes": len(region_nodes["base"]),
        "shared_interface_nodes": len(shared),
        "unique_nodes": len(nodes),
        "interface_element_edges": sum(a[1] == b[1] == 8 and
                                       min(a[0], b[0]) >= F(47, 2) and
                                       max(a[0], b[0]) <= F(457, 2)
                                       for a, b in edges),
        "exterior_element_edges": len(boundary),
        "interior_element_edges": sum(count == 2 for count in edges.values()),
        "exterior_unique_nodes": len({p for e in boundary for p in e}),
        "perimeter_mm": float(perimeter),
        "wall_area_mm2": float(areas["wall"]),
        "base_area_mm2": float(areas["base"]),
        "total_area_mm2": float(sum(areas.values())),
        "bc01_scalar_constraints": len(bc01),
        "bc02_scalar_constraints": len(bc02),
        "bc02_left_strip_nodes": len(left),
        "bc02_right_strip_nodes": len(right),
        "euler_v_minus_e_plus_f": len(nodes) - len(edges) + len(cells),
    }
    expected = {
        "wall_elements": 1640, "base_elements": 344, "total_elements": 1984,
        "wall_nodes_including_interface": 1743, "base_nodes": 435,
        "shared_interface_nodes": 83, "unique_nodes": 2095,
        "interface_element_edges": 82, "exterior_element_edges": 220,
        "interior_element_edges": 3858, "exterior_unique_nodes": 220,
        "perimeter_mm": 616.0, "wall_area_mm2": 9840.0,
        "base_area_mm2": 2016.0, "total_area_mm2": 11856.0,
        "bc01_scalar_constraints": 3, "bc02_scalar_constraints": 5,
        "bc02_left_strip_nodes": 2, "bc02_right_strip_nodes": 2,
        "euler_v_minus_e_plus_f": 1,
    }
    checks = {key: actual[key] == value for key, value in expected.items()}
    checks.update({
        "all_cells_positive_area": positive,
        "one_connected_component": len(visited) == len(nodes),
        "no_edge_shared_by_more_than_two_cells": max(edges.values()) == 2,
        "exterior_regions_partition_boundary": Counter(classified_edges) == Counter(boundary),
        "wall_each_layer_has_82_cells": all(sum(r == "wall" and row == j for r, row, c, p in cells) == 82 for j in range(1, 21)),
        "every_wall_cell_is_2_5_by_2_4_mm": all(p[1][0] - p[0][0] == F(5, 2) and p[3][1] - p[0][1] == F(12, 5) for r, j, c, p in cells if r == "wall"),
    })
    if not all(checks.values()):
        raise AssertionError([key for key, value in checks.items() if not value])
    return {
        "schema_version": 1,
        "model_revision": "PRE-DTPI-V4-DESIGN",
        "evidence_type": "independent_design_topology_calculation",
        "qualification": "UNVERIFIED",
        "status": "DESIGN_CHECKS_PASSED",
        "actual_cae_readback": False,
        "abaqus_invoked": False,
        "solver_invoked": False,
        "calculation_method": "Exact rational coordinate merging, undirected edge incidence, shoelace areas and graph traversal. No CAE or finite element solution is generated.",
        "comparison": {"integer_and_rational_tolerance": 0, "method": "Exact equality; decimal display values are converted only after exact calculations."},
        "design": {"activation_length_mm": 2.5, "layer_height_mm": 2.4,
                   "blocks_per_layer": 82, "layers": 20,
                   "elements_per_activation_block": 1, "base_rows": 4,
                   "base_columns": 86, "native_geometry_faces_if_base_only_vertically_partitioned": 1726},
        "expected": expected,
        "calculated": actual,
        "checks": checks,
        "exterior_regions": regions,
        "limitations": [
            "The mesh, sets, materials, element types and constraints of an actual Abaqus database remain to be built and read back locally.",
            "Nominal native face count is a partitioning specification, not an observed CAE count.",
            "No activation timing, heat input, heat loss, DTPI, restart or mechanical solution is implemented.",
            "Thermal, melt-pool, stress and displacement accuracy are not established by these checks.",
        ],
    }


def svg_preview(base_x, base_y, wall_x, wall_y):
    """Draw exact grid positions; labels are selectable SVG text."""
    blue, grid, ink, orange = "#e3eef3", "#829ca9", "#203440", "#b96943"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 850" role="img" aria-labelledby="title desc">',
             '<title id="title">WAAM 2D Pre-DTPI V4 design preview: 1,640 activation blocks and 1,984 total elements</title>',
             '<desc id="desc">Not Abaqus output. The wall has 82 columns and 20 layers, one four-node element per 2.5 by 2.4 millimetre activation block. The base has 86 columns and four rows. BC02 constrains vertical displacement on the two 10 millimetre bottom strips and horizontal displacement at the left bottom corner. The middle bottom edge is free. Physical qualification is unverified.</desc>',
             '<!-- Exact design: wall x=23.5..228.5, y=8..56 mm; base x=0..252, y=0..8 mm. Counts are design calculations, not CAE readback. -->',
             '<defs><marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M10 5 L0 0 L0 10 Z" fill="#516775"/></marker></defs>',
             '<rect width="1400" height="850" fill="white"/>',
             f'<g font-family="Arial, Noto Sans, sans-serif" fill="{ink}">']

    def text(x, y, s, size=18, anchor="start", weight="normal", fill=ink):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{escape(s)}</text>')

    def line(x1, y1, x2, y2, stroke=grid, width=0.65, extra=""):
        parts.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{width}" {extra}/>')

    x0, y0, scale = 120.0, 455.0, 4.25
    sx = lambda x: x0 + float(x) * scale
    sy = lambda y: y0 - float(y) * scale
    text(65, 60, "WAAM 2D | Pre-DTPI V4", 32, weight="bold")
    text(65, 96, "82 blocks per layer x 20 layers | One finite element per activation block", 19)
    text(1335, 55, "DESIGN PREVIEW", 16, anchor="end", fill=orange)
    text(1335, 79, "NOT ABAQUS OUTPUT", 16, anchor="end", fill=orange)
    text(1335, 103, "UNVERIFIED", 16, anchor="end", fill=orange)
    parts.append(f'<rect x="{sx(0)}" y="{sy(8)}" width="{252*scale}" height="{8*scale}" fill="#edf0f2"/>')
    parts.append(f'<rect x="{sx(wall_x[0])}" y="{sy(56)}" width="{205*scale}" height="{48*scale}" fill="{blue}"/>')
    for x in base_x:
        line(sx(x), sy(0), sx(x), sy(8))
    for y in base_y:
        line(sx(0), sy(y), sx(252), sy(y))
    for x in wall_x:
        line(sx(x), sy(8), sx(x), sy(56))
    for y in wall_y:
        line(sx(wall_x[0]), sy(y), sx(wall_x[-1]), sy(y))
    outline = [(0, 0), (252, 0), (252, 8), (228.5, 8), (228.5, 56), (23.5, 56), (23.5, 8), (0, 8)]
    parts.append('<polygon points="' + " ".join(f"{sx(x):g},{sy(y):g}" for x, y in outline) + f'" fill="none" stroke="{ink}" stroke-width="1.8"/>')
    for lo, hi in [(0, 10), (242, 252)]:
        line(sx(lo), sy(0) + 1, sx(hi), sy(0) + 1, orange, 5)
    parts.append(f'<circle cx="{sx(0)}" cy="{sy(0)}" r="5" fill="{orange}"/>')
    # Highlight one wall cell with no interior subdivision.
    hx, hy = 23.5 + 39 * 2.5, 8 + 7 * 2.4
    parts.append(f'<rect x="{sx(hx)}" y="{sy(hy+2.4)}" width="{2.5*scale}" height="{2.4*scale}" fill="{orange}" stroke="{orange}"/>')
    arrows = 'marker-start="url(#arrow)" marker-end="url(#arrow)"'
    line(sx(23.5), 185, sx(228.5), 185, "#516775", 1, arrows)
    line(sx(23.5), 190, sx(23.5), sy(56), "#516775", 1)
    line(sx(228.5), 190, sx(228.5), sy(56), "#516775", 1)
    text((sx(23.5) + sx(228.5)) / 2, 174, "205 mm", 17, "middle")
    line(sx(0), 491, sx(252), 491, "#516775", 1, arrows)
    text((sx(0) + sx(252)) / 2, 516, "252 mm base", 17, "middle")
    line(sx(228.5) + 30, sy(8), sx(228.5) + 30, sy(56), "#516775", 1, arrows)
    text(sx(228.5) + 44, (sy(8) + sy(56)) / 2 + 6, "48 mm", 17)
    text(65, 555, "BC02: U2 = 0 on both 10 mm bottom strips; U1 = 0 at the left bottom corner. Middle is free.", 18)
    line(65, 580, 1335, 580, "#d8e1e6", 1)

    # Nearly square inset is drawn to the same x/y scale.
    text(65, 625, "ONE ACTIVATION BLOCK", 18, weight="bold")
    ix, iy, unit = 100, 650, 45
    parts.append(f'<rect x="{ix}" y="{iy}" width="{2.5*unit}" height="{2.4*unit}" fill="#f2e1d6" stroke="{orange}" stroke-width="2"/>')
    for dx, dy in [(0, 0), (2.5*unit, 0), (2.5*unit, 2.4*unit), (0, 2.4*unit)]:
        parts.append(f'<circle cx="{ix+dx}" cy="{iy+dy}" r="3.5" fill="{orange}"/>')
    text(ix + 1.25*unit, iy + 2.4*unit + 28, "2.5 mm", 16, "middle")
    text(ix + 2.5*unit + 15, iy + 1.2*unit + 6, "2.4 mm", 16)
    text(390, 625, "DESIGN COUNTS", 18, weight="bold")
    text(390, 660, "Wall: 1,640 elements | Base: 344 elements", 21)
    text(390, 698, "Total: 1,984 elements | 2,095 unique nodes", 23, weight="bold")
    text(390, 734, "83 shared interface nodes | No internal block subdivision", 18)
    text(390, 770, "Initial only | No temperature, heat loss, DTPI or solver execution", 18)
    text(65, 825, "Exact design preview. Actual CAE generation, model readback and screenshots must be completed locally.", 16, fill="#586d78")
    parts.append('</g></svg>')
    return "\n".join(parts) + "\n"


def main():
    cells, base_x, base_y, wall_x, wall_y = build_design()
    report = analyse(cells)
    svg = svg_preview(base_x, base_y, wall_x, wall_y)
    report["generator"] = {
        "path": "scripts/check_pre_dtpi_v4_design.py",
        "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    report["preview"] = {"path": "verification/pre-dtpi/v4/layout.svg",
                         "sha256": hashlib.sha256(svg.encode("utf-8")).hexdigest()}
    OUT.mkdir(parents=True, exist_ok=True)
    # Fixed UTF-8/LF bytes preserve digests when the script runs on Windows.
    (OUT / "layout.svg").write_bytes(svg.encode("utf-8"))
    (OUT / "design-check.json").write_bytes(
        (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    )
    print(json.dumps({"status": report["status"], "total_elements": report["calculated"]["total_elements"],
                      "unique_nodes": report["calculated"]["unique_nodes"], "checks_passed": len(report["checks"]),
                      "actual_cae_readback": False}, ensure_ascii=False))


if __name__ == "__main__":
    main()
