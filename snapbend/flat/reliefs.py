"""
snapbend/flat/reliefs.py
------------------------
The corner reliefs of a flat pattern that was read (MAP.md D113): where two
bend lines meet, which part of the outline is the relief, what shape and size
it has. Reads only; `flat/edit/reliefs.py` changes them.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

import topo

from ..model.relief import (
    OblongRelief, Point, Relief, ReliefCorner, RoundRelief, SquareRelief, along, dot, minus,
)
from .features import BendingLine
from .sheet import FlatSheet

_TOUCH = 0.05            # mm — a drawn relief this close to a shape has that shape
_MIN_TURN = math.sin(math.radians(5.0))   # two bends closer than this in direction are parallel
_WALL_OVER_RELIEF = 2.0  # a wall edge ends at least this many times farther than the relief reaches


@dataclass(frozen=True)
class CornerRelief:
    """
    A corner of the base between two bends, counter-clockwise: `bend_a` stops
    there and `bend_b` starts.

    crossing: where the two bend lines meet
    shape:    the relief that draws the same cut, with its sizes; None if there
              is none (`is_sharp`) or it is another shape
    depth:    from the crossing to the cut, into the base
    zone:     how far from its line each bend is freed; None on a sharp corner
    problem:  why the relief cannot be replaced, "" if it can
    """
    cluster: topo.Cluster
    bend_a: BendingLine
    bend_b: BendingLine
    crossing: Point
    shape: Optional[Relief]
    depth: float
    zone: Optional[float]
    problem: str
    corner: Optional[ReliefCorner]   # None when there is a `problem`
    edge_a: int                      # index in `ring()` of the wall edge before the relief
    edge_b: int                      # and of the one after it

    @property
    def is_sharp(self) -> bool:
        return self.zone is None


@dataclass(frozen=True)
class _BendEnd:
    """Where a bend line, going `out`, meets the outline: on edge `index` of the ring."""
    bend: BendingLine
    out: Point
    at: Point
    index: int
    along: float   # 0..1 on that edge


def ring(cluster: topo.Cluster) -> Tuple[list, list]:
    """(segments, styles) of the outer, counter-clockwise; styles aligned, None
    where the reading gave none."""
    segments, styles = list(cluster.outer.segments), list(cluster.outer.styles or [])
    if len(styles) != len(segments):
        styles = [None] * len(segments)
    points = [p for s in segments for p in samples(s)[:-1]]
    twice_area = sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(points, points[1:] + points[:1]))
    if twice_area < 0:
        segments, styles = [s.reversed() for s in reversed(segments)], styles[::-1]
    return segments, styles


def samples(segment, pieces: int = 16) -> List[Point]:
    """Points on `segment`, ends included; a line has only its ends."""
    if isinstance(segment, topo.primitives.LineSeg):
        return list(segment.endpoints())
    t0, t1 = segment.t_range
    return [tuple(segment.point_at(t0 + (t1 - t0) * k / pieces)) for k in range(pieces + 1)]


def find_reliefs(flat: FlatSheet) -> List[CornerRelief]:
    """
    Every corner where two bends of a part meet, with the relief drawn there.
    The bends must have been read (`detect_flat(features="all")` or "bending").

    Two bends make a corner when, going around the outline, the end of one comes
    right after the end of the other and their lines meet beyond both. Does not
    change `flat`.
    """
    found = []
    for cluster in flat.clusters:
        segments, _ = ring(cluster)
        ends = sorted((end for bend in cluster.features("bending_lines")
                       for end in bend_ends(bend, segments)), key=lambda e: (e.index, e.along))
        for k, first in enumerate(ends):
            second = ends[(k + 1) % len(ends)]
            # two ends on the same point of a sharp corner have no order of their own
            pairs = [(first, second)]
            if math.dist(first.at, second.at) <= _TOUCH:
                pairs.append((second, first))
            for a, b in pairs:
                crossing = _crossing(a, b)
                if crossing is not None:
                    found.append(_read(cluster, segments, a, b, crossing))
                    break
    return found


def bend_ends(bend: BendingLine, segments: list) -> List[_BendEnd]:
    """The two ends of the bend carried onto the outline; an end that never
    meets it is left out."""
    length = math.dist(bend.start, bend.end)
    if length <= _TOUCH:
        return []
    middle = ((bend.start[0] + bend.end[0]) / 2.0, (bend.start[1] + bend.end[1]) / 2.0)
    found = []
    for end in (bend.start, bend.end):
        end = tuple(end[:2])
        out = ((end[0] - middle[0]) * 2.0 / length, (end[1] - middle[1]) * 2.0 / length)
        probe = topo.primitives.LineSeg(start=middle, end=along(end, out, length / 2.0))
        hits = [(math.dist(hit, end), k, hit) for k, segment in enumerate(segments)
                for hit in topo.geometry.intersections(probe, segment)]
        if hits:
            _, index, hit = min(hits, key=lambda h: h[:2])
            t0, t1 = segments[index].t_range
            found.append(_BendEnd(bend, out, tuple(hit), index, (hit.t_b - t0) / (t1 - t0)))
    return found


def _crossing(a: _BendEnd, b: _BendEnd) -> Optional[Point]:
    """Where the two lines meet, if it is ahead of both and the base is on the
    inside of the corner."""
    turn = a.out[0] * b.out[1] - a.out[1] * b.out[0]
    if a.bend is b.bend or turn > -_MIN_TURN:
        return None
    w = minus(b.at, a.at)
    ahead_a = (w[0] * b.out[1] - w[1] * b.out[0]) / turn
    ahead_b = (w[0] * a.out[1] - w[1] * a.out[0]) / turn
    if min(ahead_a, ahead_b) < -_TOUCH:
        return None
    return along(a.at, a.out, ahead_a)


def _read(cluster, segments: list, a: _BendEnd, b: _BendEnd, crossing: Point) -> CornerRelief:
    bend_a, bend_b = (-a.out[0], -a.out[1]), (-b.out[0], -b.out[1])
    n = len(segments)
    between = [segments[(a.index + k) % n] for k in range(1, (b.index - a.index) % n)]
    points = [a.at, b.at, *(p for s in between for p in samples(s))]
    # a curve that a bend line ends on is relief as a whole
    points += [p for end in (a, b) if not isinstance(segments[end.index], topo.primitives.LineSeg)
               for p in samples(segments[end.index])]
    if a.index != b.index:
        points += [segments[a.index].endpoints()[1], segments[b.index].endpoints()[0]]
    reach = max(math.dist(p, crossing) for p in points)
    edge_a = _wall_edge(segments, a.index, -1, crossing, reach)
    edge_b = _wall_edge(segments, b.index, 1, crossing, reach)

    def answer(problem: str, corner=None, shape=None, depth=0.0, zone=None) -> CornerRelief:
        return CornerRelief(cluster, a.bend, b.bend, crossing, shape, depth, zone, problem, corner,
                            -1 if edge_a is None else edge_a, -1 if edge_b is None else edge_b)

    # the relief freed the bends this far: on the lines, or on the bisector
    corner = ReliefCorner(crossing, crossing, crossing, bend_a, bend_b, bend_a, bend_b, None, None)
    if edge_a is None or edge_b is None:
        return answer("no straight wall edge next to the relief", zone=reach if reach > _TOUCH else None)
    cut = [segments[(edge_a + k) % n] for k in range(1, (edge_b - edge_a) % n)]
    depth = _depth(cut, corner, reach)
    zone = max(math.dist(crossing, a.at), math.dist(crossing, b.at), depth * math.sin(corner.half_angle))
    zone = zone if cut and depth > _TOUCH else None

    far_a, near_a = segments[edge_a].endpoints()
    near_b, far_b = segments[edge_b].endpoints()
    out_a, out_b = _unit(near_a, far_a), _unit(near_b, far_b)
    foot_a, foot_b = _foot(near_a, out_a, crossing, a.out), _foot(near_b, out_b, crossing, b.out)
    if foot_a is None or foot_b is None:
        return answer("a wall edge does not cross its own bend line", depth=depth, zone=zone)
    corner = ReliefCorner(crossing, foot_a, foot_b, out_a, out_b, bend_a, bend_b, zone, None)
    return answer("", corner, zone and _shape(cut, corner, depth, a.at), depth, zone)


def _unit(p: Point, q: Point) -> Point:
    d = math.dist(p, q)
    return (q[0] - p[0]) / d, (q[1] - p[1]) / d


def _wall_edge(segments: list, index: int, step: int, crossing: Point, reach: float) -> Optional[int]:
    """The first straight edge, walking away from the base, that goes well
    beyond the relief; None if a curve does it first."""
    for k in range(len(segments)):
        at = (index + step * k) % len(segments)
        segment = segments[at]
        far = segment.endpoints()[1 if step > 0 else 0]
        if math.dist(far, crossing) > max(_WALL_OVER_RELIEF * reach, 10 * _TOUCH):
            return at if isinstance(segment, topo.primitives.LineSeg) else None
        reach = max(reach, *(math.dist(p, crossing) for p in samples(segment)))
    return None


def _foot(near: Point, out: Point, crossing: Point, bend_out: Point) -> Optional[Point]:
    """Where the line of a wall edge crosses the bend line of its wall; None if
    the edge runs along it, as when a wall goes on beside its neighbour."""
    turn = out[0] * bend_out[1] - out[1] * bend_out[0]
    if abs(turn) < math.sin(math.radians(30.0)):
        return None
    w = minus(near, crossing)
    return along(crossing, bend_out, (out[0] * w[1] - out[1] * w[0]) / turn)


def _depth(cut: list, corner: ReliefCorner, reach: float) -> float:
    """From the crossing to the cut along the bisector, into the base."""
    probe = topo.primitives.LineSeg(start=corner.crossing,
                                    end=along(corner.crossing, corner.outward, -2.0 * reach - 1.0))
    return min((math.dist(hit, corner.crossing) for segment in cut
                for hit in topo.geometry.intersections(probe, segment)), default=0.0)


def _shape(cut: list, corner: ReliefCorner, depth: float, on_a: Point) -> Optional[Relief]:
    """The shape whose border goes through every point of the cut."""
    candidates: List[Relief] = [RoundRelief(diameter=2.0 * depth),
                                SquareRelief(side=2.0 * depth * math.sin(corner.half_angle))]
    # across² = c · along from the tip, through the point on bend line a
    v, u = minus(on_a, corner.crossing), corner.outward
    s, across = dot(v, u) + depth, u[0] * v[1] - u[1] * v[0]
    if s > _TOUCH and abs(across) > _TOUCH:
        candidates.append(OblongRelief(width=2.0 * abs(across) * math.sqrt(depth / s), depth=depth))
    points = [p for segment in cut for p in samples(segment)]

    def on_border(relief: Relief, p: Point) -> bool:
        away = _unit(corner.crossing, p)
        return (relief.contains(corner, along(p, away, -_TOUCH))
                and not relief.contains(corner, along(p, away, _TOUCH)))
    return next((r for r in candidates if all(on_border(r, p) for p in points)), None)
