"""
snapbend/model/corners.py
-------------------------
A corner between two straight sides cut with a chamfer or an arc (MAP.md D102,
D103). Pure math, no topo: the same calculation serves a generated part
(`FlatGeometry`, dicts) and a read one (`snapbend.flat.edit.corners`, topo
primitives). Each caller hands over the sides of its ring as pairs of points
and puts the answer back into its own kind of edges with `splice()`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from .geometry import FlatGeometry

Point = Tuple[float, float]
Side = Tuple[Point, Point]

# How far from the real corner the caller's point may be, in mm.
CORNER_TOL = 0.01
_EPS = 1e-9


@dataclass(frozen=True)
class CornerArc:
    """Angles in degrees, as in the "arc" of `FlatGeometry.entities`."""
    center: Point
    radius: float
    start_angle: float
    end_angle: float
    ccw: bool


@dataclass(frozen=True)
class CornerCut:
    """
    The cut of one corner of a ring that runs head to tail.

    before, after: index of the side arriving at the corner and of the one leaving
    corner:        the corner as drawn
    start, end:    where the cut leaves `before` and where it meets `after`
    arc:           the arc from `start` to `end`; None for a chamfer
    keep_before, keep_after: False when the cut takes the whole side
    """
    before: int
    after: int
    corner: Point
    start: Point
    end: Point
    arc: Optional[CornerArc]
    keep_before: bool
    keep_after: bool


def has_corner(sides: Sequence[Optional[Side]], corner: Point) -> bool:
    """`corner` is where a straight side ends and the next one starts."""
    return _find(sides, corner) is not None


def cut_corner(
    sides: Sequence[Optional[Side]], corner: Point, size: float, rounded: bool,
    bends: Sequence[Side] = (),
) -> CornerCut:
    """
    The cut at `corner` of a closed ring: a chamfer with legs `size`, or an arc of
    radius `size` tangent to the two sides.

    `sides` are the edges of the ring head to tail, None for a curve. Raises
    ValueError if `corner` is not between two straight sides, if the cut is
    longer than a side, or if it reaches one of the `bends`.
    """
    check_size(size)
    where = f"corner ({corner[0]:.3f}, {corner[1]:.3f})"
    found = _find(sides, corner)
    if found is None:
        raise ValueError(f"{where} is not a corner between two straight sides.")
    before, after = found
    p = sides[before][1]
    far = (sides[before][0], sides[after][1])
    lengths = [math.dist(p, q) for q in far]
    a, b = [((q[0] - p[0]) / d, (q[1] - p[1]) / d) for q, d in zip(far, lengths)]
    cross = a[0] * b[1] - a[1] * b[0]
    if abs(cross) < 1e-6:
        raise ValueError(f"{where}: the two sides are in line, there is no corner to cut.")
    angle = math.atan2(abs(cross), a[0] * b[0] + a[1] * b[1])

    setback = size / math.tan(angle / 2.0) if rounded else size
    if setback > min(lengths) + _EPS:
        raise ValueError(
            f"{where}: the cut takes {setback:.3f} mm of a side that has {min(lengths):.3f} left.")
    if any(_enters(bend, p, a, b, cross, setback) for bend in bends):
        raise ValueError(f"{where}: the cut reaches a bend line.")

    start = (p[0] + a[0] * setback, p[1] + a[1] * setback)
    end = (p[0] + b[0] * setback, p[1] + b[1] * setback)
    arc = None
    if rounded:
        reach = size / math.sin(angle / 2.0) / math.hypot(a[0] + b[0], a[1] + b[1])
        center = (p[0] + (a[0] + b[0]) * reach, p[1] + (a[1] + b[1]) * reach)
        first = math.degrees(math.atan2(start[1] - center[1], start[0] - center[0]))
        # the arc bulges towards the corner: it turns against the angle a -> b
        ccw = cross < 0
        sweep = 180.0 - math.degrees(angle)
        arc = CornerArc(center, size, first, first + (sweep if ccw else -sweep), ccw)
    # a side eaten whole by its two corners disappears (a fully rounded end)
    return CornerCut(before, after, p, start, end, arc,
                     lengths[0] - setback > _EPS, lengths[1] - setback > _EPS)


def splice(edges: Sequence[Any], cut: CornerCut, joint: Any,
           resized: Callable[[Any, Optional[Point], Optional[Point]], Any]) -> List[Any]:
    """
    The ring `edges` with `joint` (the chamfer or the arc) in place of the
    corner. `resized(edge, start, end)` gives a copy of a straight edge with
    a new start or a new end (None: as it was).
    """
    out: List[Any] = []
    for k, edge in enumerate(edges):
        if k == cut.before:
            out += [resized(edge, None, cut.start)] if cut.keep_before else []
            out.append(joint)
        elif k == cut.after:
            out += [resized(edge, cut.end, None)] if cut.keep_after else []
        else:
            out.append(edge)
    return out


def check_size(size: float) -> None:
    if not (math.isfinite(size) and size > 0):
        raise ValueError(f"the corner size must be a positive number, got {size!r}.")


def _find(sides: Sequence[Optional[Side]], corner: Point) -> Optional[Tuple[int, int]]:
    arriving = [k for k, s in enumerate(sides) if s and math.dist(s[1], corner) <= CORNER_TOL]
    leaving = [k for k, s in enumerate(sides) if s and math.dist(s[0], corner) <= CORNER_TOL]
    if len(arriving) != 1 or len(leaving) != 1 or arriving == leaving:
        return None
    return arriving[0], leaving[0]


def _enters(bend: Side, p: Point, a: Point, b: Point, cross: float, setback: float) -> bool:
    """`bend` has a stretch, or an end on a side, in the triangle cut off at
    `p` between the directions `a` and `b`."""
    def local(q: Point) -> Point:
        dx, dy = q[0] - p[0], q[1] - p[1]
        return (dx * b[1] - dy * b[0]) / cross, (a[0] * dy - a[1] * dx) / cross

    (s0, t0), (s1, t1) = local(bend[0]), local(bend[1])
    low, high = 0.0, 1.0
    # inside the triangle: s >= 0, t >= 0, s + t <= setback, each clips the stroke
    for v0, v1 in ((s0 + _EPS, s1 + _EPS), (t0 + _EPS, t1 + _EPS),
                   (setback - _EPS - s0 - t0, setback - _EPS - s1 - t1)):
        if v0 < 0 and v1 < 0:
            return False
        if v0 < 0:
            low = max(low, v0 / (v0 - v1))
        elif v1 < 0:
            high = min(high, v0 / (v0 - v1))
    return low <= high


# ---------------------------------------------------------------------------
# On a generated part
# ---------------------------------------------------------------------------

def cut_flat_geometry(
    flat: "FlatGeometry", size: float, corners: Optional[Sequence[Point]], rounded: bool,
) -> None:
    """
    The body of `FlatGeometry.chamfer_corners()` / `.round_corners()`. On any
    error `flat` is left as it was.
    """
    check_size(size)
    outer = [e for e in flat.entities if e.get("role") == "outer"]
    if corners is None:
        if len(outer) != 1 or outer[0]["type"] != "polygon":
            raise ValueError(
                "the outer is no longer, or never was, a plain polygon: say which `corners`.")
        corners = outer[0]["points"]

    edges = _exploded(outer)
    bends = [(e["start"], e["end"]) for e in flat.entities if e.get("role") == "bending"]
    for corner in corners:
        sides = [(e["start"], e["end"]) if e["type"] == "line" else None for e in edges]
        cut = cut_corner(sides, corner, size, rounded, bends)
        edges = splice(edges, cut, _joint(cut), _resized)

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


def _resized(edge: Dict[str, Any], start: Optional[Point], end: Optional[Point]) -> Dict[str, Any]:
    return {**edge, "start": start or edge["start"], "end": end or edge["end"]}


def _joint(cut: CornerCut) -> Dict[str, Any]:
    if cut.arc is None:
        return {"type": "line", "start": cut.start, "end": cut.end, "role": "outer"}
    return {"type": "arc", "center": cut.arc.center, "radius": cut.arc.radius,
            "start_angle": cut.arc.start_angle, "end_angle": cut.arc.end_angle,
            "ccw": cut.arc.ccw, "role": "outer"}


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
