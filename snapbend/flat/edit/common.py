"""
snapbend/flat/edit/common.py
----------------------------
What the operations on a part already read share (MAP.md D103).
"""

from __future__ import annotations

import math
from typing import Dict, List

import topo


def check_positive(function: str, name: str, value) -> None:
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{function}(): {name} must be a finite number > 0, got {value!r}")


def voids(cluster: topo.Cluster) -> List[topo.model.ClosedCurve]:
    """
    The closed cuts inside the part: the inners at odd depth and the voids of
    the overlay (holes, invalid). A countersink counts with its outer
    diameter, an invalid one with its ring too: that is the material it takes
    at the face.
    """
    found = [c for c in cluster.inners if c.depth % 2 == 1]
    for item in cluster.overlay_voids:
        diameter = getattr(item, "outer_diameter", None)
        if diameter:
            item = topo.model.ClosedCurve(role=item.role, segments=[
                topo.primitives.CircleSeg(center=item.center, radius=diameter / 2.0)])
        found.append(item)
    return found + [i for i in cluster.features("invalid") if not i.is_void]


def replace_contours(cluster: topo.Cluster, new: Dict[int, topo.Contour]) -> None:
    """
    Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the
    old ones, and has topo write the tree again. The voids of the overlay count
    in the tree: a caller that moves them too does it before. A cluster with
    none of the old contours is not touched.
    """
    if not any(id(c) in new for c in [cluster.outer, *cluster.inners]):
        return
    cluster.outer = new.get(id(cluster.outer), cluster.outer)
    cluster.inners = [new.get(id(c), c) for c in cluster.inners]
    cluster.update_tree()
