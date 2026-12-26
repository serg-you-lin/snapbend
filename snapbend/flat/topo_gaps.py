"""
snapbend/flat/topo_gaps.py
--------------------------
Geometry on top of topo that both the reading and the operations need
(MAP.md D103, D109). Nothing here has a process meaning.
"""

from __future__ import annotations

from typing import Optional

import topo

TOUCH = 1e-6    # mm — noise of `topo.geometry.gap`: two cuts closer than this touch
_SAMPLING = 0.01   # mm — more than `topo.to_shapely` may move two borders (0.001 each, measured)


def near(a, b, limit: float = TOUCH) -> Optional[topo.geometry.Gap]:
    """
    The `topo.geometry.gap` between the borders of two closed contours if it is
    at most `limit`, else None. The exact measure is asked for only when the
    sampled borders are about that close, for speed alone: same answers, about
    30 times faster on the test drawings (MAP.md D109).
    """
    if topo.to_shapely(a).exterior.distance(topo.to_shapely(b).exterior) > limit + _SAMPLING:
        return None
    gap = topo.geometry.gap(a, b)
    return gap if gap.distance <= limit else None


def drop_clusters(result: topo.Result, gone: set) -> None:
    """Removes the clusters in `gone` and renumbers every `cluster_ref`."""
    new_index, kept = {}, []
    for k, cluster in enumerate(result.clusters):
        if k not in gone:
            new_index[k] = len(kept)
            kept.append(cluster)
    result.clusters[:] = kept
    for thing in [*result.loose, *result.texts]:
        ref = getattr(thing, "cluster_ref", None)
        if ref is not None:
            thing.cluster_ref = new_index.get(ref)
