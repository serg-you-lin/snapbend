"""
snapbend/model/corners.py
-------------------------
Chamfers and radii on the corners of a generated development (MAP.md D102):
the body of `FlatGeometry.chamfer_corners()` / `.round_corners()`. Pure math on
the dicts of `entities`, no topo.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from .geometry import FlatGeometry

Point = Tuple[float, float]

# How far from the real corner the caller's point may be, in mm.
_CORNER_TOL = 0.01
_EPS = 1e-9


def cut_corners(
    flat: "FlatGeometry", size: float, corners: Optional[Sequence[Point]], rounded: bool,
) -> None:
    """
    Replaces corners of the outer with a chamfer whose legs are `size`, or with
    an arc of radius `size`. On any error `flat` is left as it was.
    """
    if not (math.isfinite(size) and size > 0):
        raise ValueError(f"the corner size must be a positive number, got {size!r}.")
    outer = [e for e in flat.entities if e.get("role") == "outer"]
    if corners is None:
        if len(outer) != 1 or outer[0]["type"] != "polygon":
            raise ValueError(
                "the outer is no longer, or never was, a plain polygon: say which `corners`.")
        corners = outer[0]["points"]

    edges = _exploded(outer)
    bend_ends = [tuple(e[k]) for e in flat.entities if e.get("role") == "bending"
                 for k in ("start", "end")]
    for corner in corners:
        edges = _cut_one(edges, corner, size, rounded, bend_ends)

    # the new outer takes the place of the old one, before the bend lines
    first = next(i for i, e in enumerate(flat.entities) if e.get("role") == "outer")
    rest = [e for e in flat.entities if e.get("role") != "outer"]
    flat.entities[:] = rest[:first] + edges + rest[first:]
    if flat.flanges:
        flat.meta.update(_net_widths(flat, edges))


def _exploded(outer: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The outer with every polygon turned into its sides."""
    edges: List[Dict[str, Any]] = []
    for entity in outer:
        if entity["type"] != "polygon":
            edges.append(entity)
            continue
        points = entity["points"]
        edges += [{"type": "line", "start": a, "end": b, "role": "outer"}
                  for a, b in zip(points, list(points[1:]) + [points[0]])]
    return edges


def _cut_one(
    edges: List[Dict[str, Any]], corner: Point, size: float, rounded: bool,
    bend_ends: List[Point],
) -> List[Dict[str, Any]]:
    where = f"corner ({corner[0]:.3f}, {corner[1]:.3f})"
    sides = [(i, key) for i, e in enumerate(edges) if e["type"] == "line"
             for key in ("start", "end") if math.dist(e[key], corner) <= _CORNER_TOL]
    if len(sides) != 2:
        raise ValueError(f"{where} is not a corner between two straight sides of the outer.")

    (i, key_i), (j, key_j) = sides
    p = edges[i][key_i]
    far = [edges[k]["end" if key == "start" else "start"] for k, key in sides]
    lengths = [math.dist(p, q) for q in far]
    a, b = [((q[0] - p[0]) / d, (q[1] - p[1]) / d) for q, d in zip(far, lengths)]
    cross = a[0] * b[1] - a[1] * b[0]
    angle = math.atan2(abs(cross), a[0] * b[0] + a[1] * b[1])
    if abs(cross) < 1e-6:
        raise ValueError(f"{where}: the two sides are in line, there is no corner to cut.")

    setback = size / math.tan(angle / 2.0) if rounded else size
    if setback > min(lengths) + _EPS:
        raise ValueError(
            f"{where}: the cut takes {setback:.3f} mm of a side that has {min(lengths):.3f} left.")
    for end in bend_ends:
        dx, dy = end[0] - p[0], end[1] - p[1]
        s, t = (dx * b[1] - dy * b[0]) / cross, (a[0] * dy - a[1] * dx) / cross
        if s >= -_EPS and t >= -_EPS and s + t < setback - _EPS:
            raise ValueError(f"{where}: the cut reaches a bend line.")

    pa = (p[0] + a[0] * setback, p[1] + a[1] * setback)
    pb = (p[0] + b[0] * setback, p[1] + b[1] * setback)
    result = []
    for k, edge in enumerate(edges):
        if k not in (i, j):
            result.append(edge)
            continue
        side = 0 if k == i else 1
        # a side eaten whole by its two corners disappears (a fully rounded end)
        if lengths[side] - setback > _EPS:
            result.append({**edge, (key_i, key_j)[side]: (pa, pb)[side]})
    if not rounded:
        result.append({"type": "line", "start": pa, "end": pb, "role": "outer"})
        return result
    reach = size / math.sin(angle / 2.0) / math.hypot(a[0] + b[0], a[1] + b[1])
    center = (p[0] + (a[0] + b[0]) * reach, p[1] + (a[1] + b[1]) * reach)
    start = math.degrees(math.atan2(pa[1] - center[1], pa[0] - center[0]))
    # the arc bulges towards the corner: it turns against the angle a -> b
    ccw = cross < 0
    sweep = 180.0 - math.degrees(angle)
    result.append({
        "type": "arc", "center": center, "radius": size, "start_angle": start,
        "end_angle": start + (sweep if ccw else -sweep), "ccw": ccw, "role": "outer",
    })
    return result


def _net_widths(flat: "FlatGeometry", edges: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    How much straight edge is left at the free edge of the first and of the
    last flange of a bent part.
    """
    bend = next(e for e in flat.entities if e.get("role") == "bending")
    # the axis along the development: across the bend lines
    u = 0 if abs(bend["start"][0] - bend["end"][0]) < _EPS else 1

    def left(at: float) -> float:
        return sum((math.dist(e["start"], e["end"]) for e in edges if e["type"] == "line"
                    and abs(e["start"][u] - at) < 1e-6 and abs(e["end"][u] - at) < 1e-6), 0.0)

    return {"net_width_first": left(flat.flanges[0].start),
            "net_width_last": left(flat.flanges[-1].end)}
