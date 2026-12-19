"""
snapbend/flat/tabs.py
---------------------
Tabs (micro-joints) that keep an island in its window: the cut is
interrupted, so a part inside a hole of another part does not fall (MAP.md
D93). The strips and the opening of the cuts are topo's
(`topo.tools.strips`, topo MAP.md D142); here is the meaning: which islands,
how many tabs, joined to the window or to a nearer sibling. The policy
follows smoother's prototype (`smoother/pipeline.py`, `bridge_islands`).

An output step, after `detect_flat`: once a cut is open, `heal` does not
close it again.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import topo
from topo.tools.strips import Facing, Link, link, open_boundaries

_JOIN = 1e-3   # mm — two ends of the opened cuts closer than this are one point


def _ray_point(contour, angle: float) -> Optional[Tuple[float, float]]:
    """Where the ray from the contour's centroid at `angle` (radians) leaves its
    border for the last time; None if it never meets it (the centroid of a
    concave shape can lie outside)."""
    cx, cy = contour.centroid
    minx, miny, maxx, maxy = contour.bbox
    reach = 2 * math.hypot(maxx - minx, maxy - miny)
    ray = topo.primitives.LineSeg(start=(cx, cy),
                                  end=(cx + reach * math.cos(angle), cy + reach * math.sin(angle)))
    hits = [p for seg in contour.segments for p in topo.geometry.intersections(ray, seg)]
    return max(hits, key=lambda p: math.dist(p, (cx, cy)), default=None)


def _windows(result: topo.Result) -> Dict[int, Tuple[int, object]]:
    """{island index: (host index, window)}: the island is a cluster whose outer
    lies inside an inner of another cluster (D88 split it off); the window is
    the smallest such inner."""
    shapes = [topo.to_shapely(c.outer) for c in result.clusters]
    found: Dict[int, Tuple[int, object]] = {}
    for k, shape in enumerate(shapes):
        best = None
        for h, host in enumerate(result.clusters):
            if h == k:
                continue
            for inner in host.inners:
                if inner.depth % 2 == 1 and topo.to_shapely(inner).contains(shape):
                    if best is None or inner.area < best[1].area:
                        best = (h, inner)
        if best is not None:
            found[k] = best
    return found


def _level(k: int, windows: Dict[int, Tuple[int, object]]) -> int:
    """How many windows contain island `k`: deeper islands are merged first."""
    n = 0
    while k in windows:
        k, n = windows[k][0], n + 1
    return n


def _join_rings(pieces: List[list]) -> List[list]:
    """The open chains of primitives joined head to tail into closed rings
    (a chain is walked backwards where needed)."""
    def ends(chain):
        return chain[0].endpoints()[0], chain[-1].endpoints()[1]

    left = [list(p) for p in pieces]
    rings: List[list] = []
    while left:
        ring = left.pop(0)
        while math.dist(ends(ring)[1], ends(ring)[0]) > _JOIN:
            tail = ends(ring)[1]
            for i, chain in enumerate(left):
                head, end = ends(chain)
                if math.dist(head, tail) <= _JOIN:
                    ring += left.pop(i)
                    break
                if math.dist(end, tail) <= _JOIN:
                    ring += [p.reversed() for p in reversed(left.pop(i))]
                    break
            else:
                raise ValueError(f"tabs: an opened cut does not close at {tail}")
        rings.append(ring)
    return rings


def _holds_at(item: Link, island, at, width: float) -> bool:
    """`item` already touches `island` within `2 * width` of `at`."""
    if item.a is island:
        return math.dist(item.strip.a_at, at) < 2 * width
    if item.b is island:
        return math.dist(item.strip.b_at, at) < 2 * width
    return False


def _tab_island(facing: Facing, island, count: int, width: float, placed: List[Link],
                warnings: list, name: str) -> None:
    """`count` tabs from `island` (an outer of `facing.inside`), at rays equally
    spaced from its centroid; each to the nearest facing boundary, the window or
    a sibling, falling back to the next nearest if topo rejects the strip."""
    others = [c for c in facing.boundaries if c is not island]
    for k in range(count):
        at = _ray_point(island, 2 * math.pi * k / count)
        if at is None or any(_holds_at(item, island, at, width) for item in placed):
            continue   # a sibling's tab already joins this island here
        by_distance = sorted(others, key=lambda c: math.dist(topo.geometry.nearest_point(c.segments, at), at))
        reasons = []
        for partner in by_distance:
            try:
                placed.append(link(facing, island, partner, at, width, placed=placed))
                break
            except ValueError as exc:
                reasons.append(str(exc))
        else:
            warnings.append(topo.Diagnostic(
                "tab-rejected", f"tab of an island of {name} not placed: {reasons[0]}", points=[at]))


def _connected(links: List[Link], owner: Dict[int, int], root: int) -> set:
    """The clusters joined to `root` by a chain of `links`; `owner` maps each
    boundary (by id) to the cluster it bounds."""
    parent: Dict[int, int] = {}

    def find(x: int) -> int:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for item in links:
        parent[find(owner[id(item.a)])] = find(owner[id(item.b)])
    return {k for k in set(owner.values()) if find(k) == find(root)}


def _merge(result: topo.Result, host: int, island: int, depth_shift: int, parent) -> None:
    """Island `island` becomes material of `host`: its inners, overlay, loose
    curves and texts pass to the host."""
    target, source = result.clusters[host], result.clusters[island]
    for inner in source.inners:
        inner.depth += depth_shift
        if inner.parent is None:
            inner.parent = parent
        target.inners.append(inner)
    if source.overlay is not None:
        target.overlay = target.overlay or topo.Overlay()
        for name in source.overlay.names():
            for item in source.features(name):
                target.overlay.add(name, item)
    for thing in [*result.loose, *result.texts]:
        if getattr(thing, "cluster_ref", None) == island:
            thing.cluster_ref = host


def _drop_clusters(result: topo.Result, gone: set) -> None:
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


def add_tabs(result: topo.Result, width: float = 2.0, count: int = 4,
             min_size: Optional[float] = None) -> topo.Result:
    """
    Tabs between every island and its window (MAP.md D93): an island is a
    cluster that `detect_flat` split off because it lies inside a hole of
    another part (D88); with tabs it stays there. The outer of a part never
    gets tabs.

    Each island gets `count` tabs `width` mm wide, at rays equally spaced from
    its centroid. Each tab goes to the nearest boundary facing it: the window,
    or a sibling island in the same window when that one is nearer. topo
    builds the strip and rejects one that would cross another cut or another
    tab (`tab-rejected`); then the next nearest boundary is tried. An island
    whose smaller bbox side is under `min_size` (default `3 * width`) gets
    none and falls; so does one that no chain of tabs joins to its window's
    part (`island-not-tabbed`). Defaults from smoother's prototype.

    A tabbed island is no longer a part of its own: it is material of the part
    around it. Its cluster is merged into the host (inners, overlay, loose
    curves, texts) and the window and the island's outer are replaced by the
    closed cuts left between the tabs, inners of the host. Deeper islands
    are merged first.

    Mutates `result` in place and returns it. Raises `ValueError` if `width`
    is not a finite number > 0 or `count` is not an int >= 1.
    """
    if not isinstance(width, (int, float)) or not math.isfinite(width) or width <= 0:
        raise ValueError(f"add_tabs(): width must be a finite number > 0, got {width!r}")
    if not isinstance(count, int) or count < 1:
        raise ValueError(f"add_tabs(): count must be an int >= 1, got {count!r}")
    min_size = 3 * width if min_size is None else min_size

    windows = _windows(result)
    by_window: Dict[int, Tuple[int, object, List[int]]] = {}
    for k, (h, window) in windows.items():
        by_window.setdefault(id(window), (h, window, []))[2].append(k)

    gone: set = set()
    order = sorted(by_window.values(), key=lambda v: -max(_level(k, windows) for k in v[2]))
    for h, window, islands in order:
        host = result.clusters[h]
        name = host.label or "part"
        small = [k for k in islands if min(b - a for a, b in zip(result.clusters[k].outer.bbox[:2],
                                                                     result.clusters[k].outer.bbox[2:])) < min_size]
        held = [k for k in islands if k not in small]
        for k in small:
            result.warnings.append(topo.Diagnostic(
                "island-not-tabbed", f"island of {name} under {min_size:g} mm, no tabs: it falls",
                points=[result.clusters[k].outer.centroid]))
        if not held:
            continue

        outers = [result.clusters[k].outer for k in held]
        facing = Facing(region=window, inside=outers)
        placed: List[Link] = []
        for outer in outers:
            _tab_island(facing, outer, count, width, placed, result.warnings, name)

        owner = {id(window): h, **{id(result.clusters[k].outer): k for k in held}}
        joined = _connected(placed, owner, h)
        links = [item for item in placed if owner[id(item.a)] in joined]
        for k in held:
            if k not in joined:
                result.warnings.append(topo.Diagnostic(
                    "island-not-tabbed", f"island of {name}: no tab joins it to the part, it falls",
                    points=[result.clusters[k].outer.centroid]))
        if not links:
            continue

        opened = open_boundaries(links)
        pieces = [chain for _, chains in opened.boundaries for chain in chains] + [[s] for s in opened.sides]
        cuts = [topo.Contour.from_segments(ring, topo.model.ContourRole.INNER,
                                           depth=window.depth, parent=window.parent)
                for ring in _join_rings(pieces)]
        touched = {id(c) for c, _ in opened.boundaries}
        if id(window) in touched:
            host.inners.remove(window)
        host.inners += cuts
        for k in sorted(joined - {h}):
            _merge(result, h, k, depth_shift=window.depth - 1, parent=window.parent)
            gone.add(k)
        result.warnings.append(topo.Diagnostic(
            "island-tabbed", f"{len(joined) - 1} island(s) of {name} held by {len(links)} tab(s)",
            points=[outer.centroid for outer in outers]))

    _drop_clusters(result, gone)
    return result
