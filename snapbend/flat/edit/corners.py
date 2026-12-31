"""
snapbend/flat/edit/corners.py
-----------------------------
Chamfers and radii on the corners between two straight sides of a flat piece
(MAP.md D102, D103).
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Dict, Optional, Sequence, Tuple

import topo

from ..sheet import FlatSheet
from .common import replace_contours, voids

Point = Tuple[float, float]
Side = Tuple[Point, Point]

_CORNER = 0.01   # mm — how far from the real corner the caller's point may be
_NOISE = 1e-6    # mm — an edge that only touches the cut is not in it
_EPS = 1e-9


def chamfer_corners(flat: FlatSheet, size: float, corners: Optional[Sequence[Point]] = None) -> FlatSheet:
    """
    Chamfers the given corners, `size` mm along each of the two sides. A corner
    is a point (within 0.01 mm) of an outer or of an inner contour, between two
    straight sides; one that points into the material is filled instead of
    removed. `corners=None` is every corner of the outer, and only on one still
    as `develop()` made it, all of straight sides: a drawing has many corners,
    and which ones has to be said.

    Mutates `flat` and returns it; on a `BentProfile` writes `net_width_first`
    and `net_width_last` in `meta`. Raises ValueError, with `flat` untouched,
    if a point is not such a corner, the cut is longer than what is left of a
    side, or another cut, another edge or a bend line is in the way.
    """
    return _cut(flat, size, corners, rounded=False)


def round_corners(flat: FlatSheet, radius: float, corners: Optional[Sequence[Point]] = None) -> FlatSheet:
    """Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides."""
    return _cut(flat, radius, corners, rounded=True)


@dataclass(frozen=True)
class CornerCut:
    """
    The cut of one corner of a ring that runs head to tail.

    before, after: index of the side arriving at the corner and of the one leaving
    corner:        the corner as drawn
    joint:         the chamfer or the arc, from one side to the other
    keep_before, keep_after: False when the cut takes the whole side
    """
    before: int
    after: int
    corner: Point
    joint: object
    keep_before: bool
    keep_after: bool


def _cut(flat: FlatSheet, size: float, corners: Optional[Sequence[Point]], rounded: bool) -> FlatSheet:
    if not (math.isfinite(size) and size > 0):
        raise ValueError(f"the corner size must be a positive number, got {size!r}.")
    result = flat.result
    if corners is None:
        outer = result.clusters[0].outer
        if outer is not flat.generated_outer or not all(isinstance(s, topo.primitives.LineSeg) for s in outer.segments):
            raise ValueError("the outer is no longer, or never was, a plain polygon: say which `corners`.")
        corners = [s.start for s in outer.segments]
    bends = [(b.start, b.end) for b in flat.bending_lines]
    # everything is computed before anything is assigned: {id(old): new}
    new: Dict[int, topo.Contour] = {}
    originals = [c for cluster in result.clusters for c in [cluster.outer, *cluster.inners]]
    for corner in corners:
        original = next((c for c in originals if _find(new.get(id(c), c), corner)), None)
        if original is None:
            raise ValueError(f"corner ({corner[0]:.3f}, {corner[1]:.3f}) is not a corner between "
                             f"two straight sides of a contour.")
        contour = new.get(id(original), original)
        cut = _corner_cut(contour, corner, size, rounded, bends)
        _check_clear(result, original, contour, cut)
        new[id(original)] = _spliced(contour, cut)
    for cluster in result.clusters:
        replace_contours(cluster, new)
    if flat.flanges:
        flat.meta.update(_net_widths(flat))
    return flat


def _find(contour, corner: Point) -> Optional[Tuple[int, int]]:
    """The straight side that ends at `corner` and the one that starts there."""
    sides = [(k, s) for k, s in enumerate(contour.segments) if isinstance(s, topo.primitives.LineSeg)]
    arriving = [k for k, s in sides if math.dist(s.end, corner) <= _CORNER]
    leaving = [k for k, s in sides if math.dist(s.start, corner) <= _CORNER]
    if len(arriving) != 1 or len(leaving) != 1 or arriving == leaving:
        return None
    return arriving[0], leaving[0]


def _corner_cut(contour, corner: Point, size: float, rounded: bool, bends: Sequence[Side]) -> CornerCut:
    where = f"corner ({corner[0]:.3f}, {corner[1]:.3f})"
    before, after = _find(contour, corner)
    p = contour.segments[before].end
    far = (contour.segments[before].start, contour.segments[after].end)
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
    joint = topo.primitives.LineSeg(start=start, end=end)
    if rounded:
        reach = size / math.sin(angle / 2.0) / math.hypot(a[0] + b[0], a[1] + b[1])
        center = (p[0] + (a[0] + b[0]) * reach, p[1] + (a[1] + b[1]) * reach)
        first = math.atan2(start[1] - center[1], start[0] - center[0])
        # the arc bulges towards the corner: it turns against the angle a -> b
        ccw = cross < 0
        sweep = math.pi - angle
        joint = topo.primitives.CircleSeg(center=center, radius=size, start_angle=first,
                          end_angle=first + (sweep if ccw else -sweep), ccw=ccw)
    # a side eaten whole by its two corners disappears (a fully rounded end)
    return CornerCut(before, after, p, joint, lengths[0] - setback > _EPS, lengths[1] - setback > _EPS)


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


def _spliced(contour, cut: CornerCut):
    """A copy of `contour` with the corner cut; the cut takes the style of
    the side before it."""
    segments, styles = contour.segments, list(contour.styles or [])
    aligned = len(styles) == len(segments)
    start, end = cut.joint.endpoints()
    out = []
    for k, segment in enumerate(segments):
        style = styles[k] if aligned else None
        if k == cut.before:
            if cut.keep_before:
                out.append((topo.primitives.LineSeg(start=segment.start, end=start), style))
            out.append((cut.joint, style))
        elif k == cut.after:
            if cut.keep_after:
                out.append((topo.primitives.LineSeg(start=end, end=segment.end), style))
        else:
            out.append((segment, style))
    return dataclasses.replace(contour, segments=[s for s, _ in out],
                               styles=[style for _, style in out] if aligned else [])


def _check_clear(result: topo.Result, original, contour, cut: CornerCut) -> None:
    """Nothing else is drawn in the corner cut off: no other cut, no other part,
    no other edge of the same contour."""
    start, end = cut.joint.endpoints()
    corner = topo.to_shapely(topo.model.ClosedCurve(role=original.role, segments=[
        topo.primitives.LineSeg(start=start, end=cut.corner), topo.primitives.LineSeg(start=cut.corner, end=end),
        cut.joint.reversed()]))
    where = f"corner ({cut.corner[0]:.3f}, {cut.corner[1]:.3f})"
    for cluster in result.clusters:
        shapes = [topo.to_shapely(v) for v in voids(cluster) if v is not original]
        if cluster.outer is not original:
            shapes.append(topo.to_shapely(cluster.outer).exterior)
        if any(corner.intersects(shape) for shape in shapes):
            raise ValueError(f"{where}: another cut is in the way.")
    inside = corner.buffer(-_NOISE)
    for k, segment in enumerate(contour.segments):
        if k not in (cut.before, cut.after) and inside.intersects(
                topo.to_shapely(topo.model.OpenCurve(role=original.role, segments=[segment]))):
            raise ValueError(f"{where}: another edge of the contour is in the way.")


def _net_widths(flat: FlatSheet) -> Dict[str, float]:
    """How much straight edge is left at the free edge of the first and of the
    last flange of a `BentProfile`."""
    bend = flat.bending_lines[0]
    # the axis along the development: across the bend lines
    u = 0 if abs(bend.start[0] - bend.end[0]) < _EPS else 1
    sides = [s for s in flat.clusters[0].outer.segments if isinstance(s, topo.primitives.LineSeg)]

    def left(at: float) -> float:
        return sum((math.dist(s.start, s.end) for s in sides
                    if abs(s.start[u] - at) < 1e-6 and abs(s.end[u] - at) < 1e-6), 0.0)

    return {"net_width_first": left(flat.flanges[0].start), "net_width_last": left(flat.flanges[-1].end)}
