"""
snapbend/flat/edit/corners.py
-----------------------------
Chamfers and radii on the corners of a part already read (MAP.md D103). The
calculation is `snapbend.model.corners`, the same of a generated part; here
are the topo primitives and what else is drawn near the corner.
"""

from __future__ import annotations

import dataclasses
import math
from typing import Dict, List, Optional, Sequence, Tuple

import topo

from ...model.corners import CornerCut, Point, check_size, cut_corner, has_corner, splice
from .common import replace_contours, voids

_NOISE = 1e-6   # mm — an edge that only touches the cut is not in it


def chamfer_corners(result: topo.Result, size: float, corners: Sequence[Point]) -> topo.Result:
    """
    Chamfers the given corners, `size` mm along each of the two sides. A corner
    is a point (within 0.01 mm) of an outer or of an inner contour, between two
    straight sides; one that points into the material is filled instead of
    removed.

    Mutates `result` and returns it. Raises ValueError, with `result` untouched,
    if a point is not such a corner, the cut is longer than what is left of a
    side, or another cut, another edge or a bend line is in the way.
    """
    return _cut(result, size, corners, rounded=False)


def round_corners(result: topo.Result, radius: float, corners: Sequence[Point]) -> topo.Result:
    """Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides."""
    return _cut(result, radius, corners, rounded=True)


def _cut(result: topo.Result, size: float, corners: Sequence[Point], rounded: bool) -> topo.Result:
    check_size(size)
    bends = [(b.start, b.end) for c in result.clusters for b in c.features("bending_lines")]
    # everything is computed before anything is assigned: {id(old): new}
    new: Dict[int, topo.Contour] = {}
    originals = [c for cluster in result.clusters for c in [cluster.outer, *cluster.inners]]
    for corner in corners:
        original = next((c for c in originals if has_corner(_sides(new.get(id(c), c)), corner)), None)
        if original is None:
            raise ValueError(f"corner ({corner[0]:.3f}, {corner[1]:.3f}) is not a corner between "
                             f"two straight sides of a contour.")
        contour = new.get(id(original), original)
        cut = cut_corner(_sides(contour), corner, size, rounded, bends)
        joint = _joint(cut)
        _check_clear(result, original, contour, cut, joint)
        new[id(original)] = _spliced(contour, cut, joint)
    for cluster in result.clusters:
        replace_contours(cluster, new)
    return result


def _sides(contour) -> List[Optional[Tuple[Point, Point]]]:
    return [s.endpoints() if isinstance(s, topo.primitives.LineSeg) else None
            for s in contour.segments]


def _joint(cut: CornerCut):
    if cut.arc is None:
        return topo.primitives.LineSeg(start=cut.start, end=cut.end)
    return topo.primitives.CircleSeg(
        center=cut.arc.center, radius=cut.arc.radius, ccw=cut.arc.ccw,
        start_angle=math.radians(cut.arc.start_angle), end_angle=math.radians(cut.arc.end_angle))


def _spliced(contour, cut: CornerCut, joint):
    """A copy of `contour` with the corner cut; the cut takes the style of
    the side before it."""
    styles = list(contour.styles or [])
    aligned = len(styles) == len(contour.segments)
    edges = list(zip(contour.segments, styles if aligned else [None] * len(contour.segments)))

    def resized(edge, start, end):
        a, b = edge[0].endpoints()
        return topo.primitives.LineSeg(start=start or a, end=end or b), edge[1]

    edges = splice(edges, cut, (joint, edges[cut.before][1]), resized)
    return dataclasses.replace(contour, segments=[s for s, _ in edges],
                               styles=[style for _, style in edges] if aligned else [])


def _check_clear(result: topo.Result, original, contour, cut: CornerCut, joint) -> None:
    """Nothing else is drawn in the corner cut off: no other cut, no other part,
    no other edge of the same contour."""
    line = topo.primitives.LineSeg
    corner = topo.to_shapely(topo.model.ClosedCurve(role=original.role, segments=[
        line(start=cut.start, end=cut.corner), line(start=cut.corner, end=cut.end),
        joint.reversed()]))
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
