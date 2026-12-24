"""
snapbend/flat/topo_gaps.py
--------------------------
What topo does not offer yet and both the reading and the operations need
(MAP.md D103). Nothing here has a process meaning: each function has its line
in `TODO.md`, "Richieste a topo", and is deleted when topo has it.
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
    sampled borders are about that close: on two circles concentric but for
    the rounding (1e-13 mm) `gap` never returns (TODO.md, "Richieste a topo").
    """
    if topo.to_shapely(a).exterior.distance(topo.to_shapely(b).exterior) > limit + _SAMPLING:
        return None
    gap = topo.geometry.gap(a, b)
    return gap if gap.distance <= limit else None


def ensure_overlay(cluster: topo.Cluster) -> topo.Overlay:
    """`cluster.overlay`, created at the first write."""
    if cluster.overlay is None:
        cluster.overlay = topo.Overlay()
    return cluster.overlay
