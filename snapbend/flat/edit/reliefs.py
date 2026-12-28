"""
snapbend/flat/edit/reliefs.py
-----------------------------
The corner reliefs of a part already read, replaced (MAP.md D113). The shapes
are those of a generated box (`snapbend.core.relief`); which one, how big and
at which corners is the caller's rule.
"""

from __future__ import annotations

import dataclasses
import math
from typing import Callable, Dict, List, Optional, Tuple, Union

import topo

from ...core.relief import Relief, ReliefCut
from ..reliefs import CornerRelief, find_reliefs, ring
from .common import replace_contours, voids

ReliefRule = Callable[[CornerRelief], Optional[Relief]]

_NOISE = 1e-6   # mm² — an area this small is no overlap


def replace_reliefs(result: topo.Result, relief: Union[Relief, ReliefRule], *,
                    thickness: Optional[float] = None) -> topo.Result:
    """
    The relief at each corner of `find_reliefs()` taken out and `relief` cut in
    its place; a sharp corner gets one too. `relief` is a shape for every corner
    or a rule `CornerRelief -> Relief | None` (None: that corner stays as it is).
    The wall edges are made longer or shorter up to the new cut, and so are the
    two bend lines (their dashes are dropped: `trim_bending_lines` again).

    A size left at None in the shape comes from the relief that was there, which
    freed the bends that far; the width of an `OblongRelief` from `thickness`.
    A new relief that frees the bends less than the old one, or one on a sharp
    corner, gives a warning in `result.warnings` (`relief-smaller`,
    `relief-unchecked`). A corner with a `problem` is left as it is when `relief`
    is one shape for all, with a warning (`relief-kept`).

    Mutates `result` and returns it. Raises ValueError, with `result` untouched,
    if a rule gives a shape to a corner with a `problem`, a size is missing or too small, or the new cut
    takes a whole wall edge or meets another cut or another part.
    """
    if thickness is not None and not (math.isfinite(thickness) and thickness > 0):
        raise ValueError(f"replace_reliefs(): thickness must be a finite number > 0, got {thickness!r}")
    work: Dict[int, List[Tuple[CornerRelief, ReliefCut]]] = {}
    warnings = []
    for found in find_reliefs(result):
        new = relief if isinstance(relief, Relief) else relief(found)
        if new is None:
            continue
        where = f"corner ({found.crossing[0]:.3f}, {found.crossing[1]:.3f})"
        if found.problem and isinstance(relief, Relief):
            warnings.append(topo.Diagnostic("relief-kept", f"{where}: left as it was, {found.problem}",
                                            points=[found.crossing]))
            continue
        if found.problem:
            raise ValueError(f"{where}: {found.problem}.")
        corner = dataclasses.replace(found.corner, thickness=thickness)
        try:
            cut = new.cut(corner)
        except ValueError as error:
            raise ValueError(f"{where}: {error}") from error
        work.setdefault(id(found.cluster), []).append((found, cut))
        warnings += _freed(found, cut, where)

    # everything is computed before anything is assigned
    contours = {id(c): _outline(c, work[id(c)]) for c in result.clusters if id(c) in work}
    for cluster in result.clusters:
        if id(cluster) in contours:
            _check_clear(result, cluster, contours[id(cluster)])
    for cluster in result.clusters:
        if id(cluster) in contours:
            cluster.overlay.attach("bending_lines", _bends(cluster, work[id(cluster)]))
            replace_contours(cluster, {id(cluster.outer): contours[id(cluster)]})
    result.warnings.extend(warnings)
    return result


def _freed(found: CornerRelief, cut: ReliefCut, where: str) -> list:
    points = [found.crossing]
    if found.zone is None:
        return [topo.Diagnostic("relief-unchecked", f"{where}: no relief was there, whether the new one "
                                "frees the bends is not known", points=points)]
    tip = min(math.dist(found.crossing, p) for p in _on_bisector(found, cut))
    zone = max(math.dist(found.crossing, cut.bend_a_end), math.dist(found.crossing, cut.bend_b_start),
               tip * math.sin(found.corner.half_angle))
    if zone >= found.zone - 0.01:
        return []
    return [topo.Diagnostic("relief-smaller", f"{where}: the bends are freed for {zone:.2f} mm, "
                            f"they were for {found.zone:.2f}", points=points)]


def _on_bisector(found: CornerRelief, cut: ReliefCut) -> list:
    reach = 10.0 * max(math.dist(found.crossing, p) for p in (cut.start, cut.end, cut.bend_a_end)) + 100.0
    u = found.corner.outward
    probe = topo.primitives.LineSeg(start=found.crossing, end=(
        found.crossing[0] - u[0] * reach, found.crossing[1] - u[1] * reach))
    return [hit for entity in cut.entities
            for hit in topo.geometry.intersections(probe, _primitive(entity))] or [found.crossing]


def _primitive(entity: dict):
    """The topo primitive of an entity of `ReliefCut`."""
    kind = topo.primitives
    if entity["type"] == "line":
        return kind.LineSeg(start=entity["start"], end=entity["end"])
    if entity["type"] == "arc":
        return kind.CircleSeg(center=entity["center"], radius=entity["radius"], ccw=entity["ccw"],
                              start_angle=math.radians(entity["start_angle"]),
                              end_angle=math.radians(entity["end_angle"]))
    if entity["type"] == "parabola":
        return kind.ParabolaSeg(entity["vertex"], entity["focus"], entity["start_param"], entity["end_param"])
    raise ValueError(f"a relief cannot have an entity of type {entity['type']!r}")


def _outline(cluster: topo.Cluster, work: List[Tuple[CornerRelief, ReliefCut]]):
    """A copy of the outer with every cut of `work` in place."""
    segments, styles = ring(cluster)
    n = len(segments)
    starts, ends, borders, gone = {}, {}, {}, set()
    for found, cut in work:
        ends[found.edge_a], starts[found.edge_b] = cut.start, cut.end
        borders[found.edge_a] = [_primitive(e) for e in cut.entities]
        gone |= {(found.edge_a + k) % n for k in range(1, (found.edge_b - found.edge_a) % n)}
    out = []
    for k, (segment, style) in enumerate(zip(segments, styles)):
        if k in gone:
            continue
        if k in starts or k in ends:
            a, b = segment.endpoints()
            start, end = starts.get(k, a), ends.get(k, b)
            if (end[0] - start[0]) * (b[0] - a[0]) + (end[1] - start[1]) * (b[1] - a[1]) <= _NOISE:
                raise ValueError(f"the new relief takes the whole wall edge at ({a[0]:.3f}, {a[1]:.3f}).")
            segment = topo.primitives.LineSeg(start=start, end=end)
        out.append((segment, style))
        out += [(piece, style) for piece in borders.get(k, [])]
    has_styles = any(style is not None for _, style in out)
    return dataclasses.replace(cluster.outer, segments=[s for s, _ in out],
                               styles=[style for _, style in out] if has_styles else [])


def _check_clear(result: topo.Result, cluster: topo.Cluster, contour) -> None:
    """What the new outline adds or takes away has no other cut and no other part in it."""
    new, old = topo.to_shapely(contour), topo.to_shapely(cluster.outer)
    if not new.is_valid:
        raise ValueError("the new reliefs make the outline cross itself.")
    changed = new.symmetric_difference(old)
    if any(changed.intersection(topo.to_shapely(v)).area > _NOISE for v in voids(cluster)):
        raise ValueError("another cut is in the way of a new relief.")
    added = new.difference(old)
    if any(added.intersection(topo.to_shapely(c.outer)).area > _NOISE
           for c in result.clusters if c is not cluster):
        raise ValueError("another part is in the way of a new relief.")


def _bends(cluster: topo.Cluster, work: List[Tuple[CornerRelief, ReliefCut]]) -> list:
    """The bend lines of the cluster, each brought to the border of the new cuts."""
    moved: Dict[int, dict] = {}
    for found, cut in work:
        for bend, to in ((found.bend_a, cut.bend_a_end), (found.bend_b, cut.bend_b_start)):
            near_start = math.dist(bend.start, found.crossing) < math.dist(bend.end, found.crossing)
            moved.setdefault(id(bend), {})["start" if near_start else "end"] = to
    out = []
    for bend in cluster.features("bending_lines"):
        ends = moved.get(id(bend))
        if ends:
            start, end = ends.get("start", bend.start), ends.get("end", bend.end)
            bend = dataclasses.replace(bend, start=start, end=end, length=math.dist(start, end), dashes=[])
        out.append(bend)
    return out
