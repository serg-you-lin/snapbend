"""
snapbend/flat/edit/cutouts.py
-----------------------------
Holes and inner contours added to a part already read (MAP.md D103). A
generated part goes through here too: `FlatGeometry.add_hole()` /
`.add_inner()` record the request, `snapbend.io.dxf.to_topo_result` applies it.
Which ones and where is the caller's choice (MAP.md D101).
"""

from __future__ import annotations

import math
from typing import Sequence, Tuple

import topo

from ..model import Hole, HOLE_TYPE_PLAIN
from ..roles import HOLE
from ..topo_gaps import near
from .common import check_positive, void_items


def add_hole(result: topo.Result, center: Tuple[float, float], diameter: float) -> topo.Result:
    """
    A round hole added to the part that has `center` on its material. It is a
    `Hole` at any diameter, `source="labeled"`: the caller said so.

    Mutates `result` (`cluster.overlay["holes"]`) and returns it. Raises
    ValueError, with `result` untouched, if `diameter` is not a finite number > 0,
    or the hole is not wholly inside a part, or touches or overlaps another cut.
    A hole on a bend line is accepted.
    """
    check_positive("add_hole", "diameter", diameter)
    x, y = float(center[0]), float(center[1])
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ValueError(f"add_hole(): center must be finite, got {center!r}")
    hole = Hole(
        role=HOLE, segments=[topo.primitives.CircleSeg(center=(x, y), radius=diameter / 2.0)],
        diameter=float(diameter), center=(x, y), hole_type=HOLE_TYPE_PLAIN,
        confidence=1.0, source="labeled",
    )
    cluster = part_around(result, hole, f"add_hole(): the hole at ({x:.3f}, {y:.3f})")
    cluster.add_feature("holes", hole)
    return result


def add_inner(result: topo.Result, contour: Sequence) -> topo.Result:
    """
    One closed inner contour added to the part it lies in. `contour` is a list
    of entities in the schema of `topo.load_geometry` (that of
    `FlatGeometry.entities`; roles are ignored), or of topo primitives, as
    `topo.geometry.rectangle` and the like return.

    Mutates `result` (`cluster.inners`) and returns it. Raises ValueError, with
    `result` untouched, if `contour` is not one closed contour, is not wholly
    inside a part, or touches or overlaps another cut.
    """
    items = list(contour)
    if items and isinstance(items[0], dict):
        doc = topo.load_geometry([{**e, "role": None} for e in items])
    else:
        doc = topo.load_segments(items)
    read = topo.heal(doc).faces() if items else None
    if read is None or len(read.clusters) != 1 or read.clusters[0].inners or read.loose:
        raise ValueError("add_inner(): not one closed contour.")
    ring = read.clusters[0].outer
    x, y = ring.centroid
    cluster = part_around(result, ring, f"add_inner(): the contour around ({x:.3f}, {y:.3f})")
    cluster.inners.append(topo.Contour.from_segments(
        list(ring.segments), topo.model.ContourRole.INNER))
    try:
        cluster.update_tree()
    except ValueError:
        cluster.inners.pop()     # two contours that were there already are one
        raise
    return result


def part_around(result: topo.Result, ring, what: str, ignore=None) -> topo.Cluster:
    """The part `ring` can be cut in: the smallest that holds it, an island
    before the part around its window. ValueError if it touches another cut;
    `ignore` is the cut it takes the place of."""
    shape = topo.to_shapely(ring)
    around = [c for c in result.clusters
              if topo.to_shapely(c.outer).contains_properly(shape)
              and near(c.outer, ring) is None]
    if not around:
        raise ValueError(f"{what} is not wholly inside a part.")
    cluster = min(around, key=lambda c: c.outer.area)
    # the islands in the windows of this part are cuts to it as well
    holders = {id(c) for c in around}
    others = [v for item, v in void_items(cluster) if item is not ignore] + [
        c.outer for c in result.clusters if id(c) not in holders]
    for other in others:
        if topo.to_shapely(other).intersects(shape) or near(other, ring) is not None:
            raise ValueError(f"{what} touches or overlaps another cut.")
    return cluster
