"""
snapbend/flat/edit/clearance.py
-------------------------------
Widening of the gaps between free-form cuts that are narrower than the process
allows: the material between two cuts must hold, and a slot must be wide enough
to be cut (MAP.md D92, D110). The minima of the distance are topo's
(`topo.geometry.gaps`, topo MAP.md D357); here is the meaning: only free-form
curves are deformed, a hole, a slot or a window stays where it was drawn.
"""

from __future__ import annotations

import bisect
import dataclasses
import math
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

import topo

from ..sheet import FlatSheet
from .common import check_positive, replace_contours

_MARGIN = 1e-3     # mm past the minimum: the minimum slides while it is widened
_MAX_ROUNDS = 60   # a body squeezed from two sides never converges: stop and report
_CROSSING = 1e-9   # mm — a crossing has no direction to widen along

_WORSE = 1e-6      # mm — a gap this much narrower than before is worse, not noise

Vector = Tuple[float, float]


@dataclass
class _Body:
    """One closed boundary of a cluster; only a free-form one is deformed."""
    segments: list
    moves:    bool
    start:    list = field(default_factory=list)


def _is_free_form(segments: list) -> bool:
    """Every primitive is a clamped non-rational B-spline: a figure that can be
    deformed locally. Lines and arcs make holes, slots and windows, which have
    their place."""
    return all(isinstance(s, topo.primitives.BSplineSeg) and s.clamped
               and not (s.weights and any(abs(w - s.weights[0]) > 1e-12 for w in s.weights))
               for s in segments)


def _basis(seg: topo.primitives.BSplineSeg, t: float) -> List[Tuple[int, float]]:
    """(index, N_i(t)) for the p+1 control points that move the point at `t`.
    N_i is read from topo's own `point_at`, which is linear in the control
    points: the curve with control point i at (1, 0) and every other at the
    origin."""
    U, p, n = seg.knots, seg.degree, len(seg.control_points)
    k = min(max(bisect.bisect_right(U, t) - 1, p), n - 1)
    while U[k + 1] <= U[k]:
        k -= 1
    out = []
    for i in range(k - p, k + 1):
        unit = [(1.0, 0.0) if j == i else (0.0, 0.0) for j in range(n)]
        out.append((i, topo.primitives.BSplineSeg(p, unit, list(U)).point_at(t)[0]))
    return out


def _joints(segments: list) -> Dict[Tuple[int, int], Tuple[int, int]]:
    """Control points that are the same point of the ring: the last of a
    clamped spline and the first of the next one (of itself, for a single
    closed spline). Moving one moves the other, so the ring stays closed."""
    n = len(segments)
    tie = {}
    for i, s in enumerate(segments):
        j = (i + 1) % n
        last = (i, len(s.control_points) - 1)
        first = (j, 0)
        if math.dist(s.control_points[-1], segments[j].control_points[0]) < 1e-9:
            tie[last], tie[first] = first, last
    return tie


def _spline_box(segments: list) -> Tuple[float, float, float, float]:
    """The box of the control points: it holds the curve (convex hull), which
    is all the pruning of far pairs needs."""
    xs = [c[0] for s in segments for c in s.control_points]
    ys = [c[1] for s in segments for c in s.control_points]
    return min(xs), min(ys), max(xs), max(ys)


def _apart(a: tuple, b: tuple) -> float:
    """Distance between two boxes (0 when they overlap)."""
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def _longest(requests: dict, key, v: Vector) -> None:
    if key not in requests or math.hypot(*v) > math.hypot(*requests[key]):
        requests[key] = v


def _measure(bodies: List[_Body], i: int, j: int, min_gap: float) -> list:
    a = bodies[i].segments
    found = (topo.geometry.gaps(a, within=min_gap) if i == j
             else topo.geometry.gaps(a, bodies[j].segments, within=min_gap))
    return [g for g in found if g.distance < min_gap - _CROSSING]


def _fixable(bodies: List[_Body], i: int, j: int, g) -> bool:
    """A gap is widened only if a free-form curve can move: a crossing has no
    direction."""
    return g.distance >= _CROSSING and (bodies[i].moves or bodies[j].moves)


def _round(bodies: List[_Body], found: Dict[Tuple[int, int], list], min_gap: float) -> Set[int]:
    """One correction for every fixable gap; returns the bodies that moved."""
    points: Dict[Tuple[int, int, int], Vector] = {}       # (body, segment, control point) -> move
    for (i, j), gs in found.items():
        for g in gs:
            if not _fixable(bodies, i, j, g):
                continue
            nx = (g.on_a[0] - g.on_b[0]) / g.distance
            ny = (g.on_a[1] - g.on_b[1]) / g.distance
            movers = [(i, g.index_a, g.t_a, 1.0), (j, g.index_b, g.t_b, -1.0)]
            movers = [m for m in movers if bodies[m[0]].moves]
            need = (min_gap + _MARGIN - g.distance) / len(movers)
            for b, si, t, sign in movers:
                v = (sign * nx * need, sign * ny * need)
                N = _basis(bodies[b].segments[si], t)
                S = sum(w * w for _, w in N)
                for ci, w in N:
                    _longest(points, (b, si, ci), (v[0] * w / S, v[1] * w / S))
    by_body: Dict[int, Dict[Tuple[int, int], Vector]] = {}
    for (b, si, ci), v in points.items():
        by_body.setdefault(b, {})[(si, ci)] = v
    for b, moves in by_body.items():
        body = bodies[b]
        tie = _joints(body.segments)
        for key in list(moves):
            if key in tie:
                _longest(moves, tie[key], moves[key])
                moves[key] = moves[tie[key]]
        segs = []
        for si, s in enumerate(body.segments):
            P = [tuple(c) for c in s.control_points]
            for ci in range(len(P)):
                v = moves.get((si, ci))
                if v:
                    P[ci] = (P[ci][0] + v[0], P[ci][1] + v[1])
            segs.append(topo.primitives.BSplineSeg(s.degree, P, list(s.knots), s.weights))
        body.segments = segs
    return set(by_body)


def _displacement(body: _Body) -> float:
    """The largest move of a control point."""
    return max((math.dist(a, b) for s0, s1 in zip(body.start, body.segments)
                for a, b in zip(s0.control_points, s1.control_points)), default=0.0)


def _settle(bodies: List[_Body], boxes: list, min_gap: float) -> Tuple[Set[int], dict, dict]:
    """Rounds of `_round` until no gap can be widened, or a curve is pushed
    across a cut it did not cross: it has no room. Returns the bodies that
    moved and the gaps under `min_gap`, {(i, j): gaps}, before and after."""
    def crossings() -> set:
        return {p for p, gs in found.items() if any(g.distance < _CROSSING for g in gs)}

    def close_pairs() -> list:
        return [(i, j) for i in range(len(bodies)) for j in range(i, len(bodies))
                if _apart(boxes[i], boxes[j]) <= min_gap]

    def measure(pairs) -> None:
        for p in pairs:
            gs = _measure(bodies, *p, min_gap)
            if gs:
                found[p] = gs
            else:
                found.pop(p, None)

    touched: Set[int] = set()
    found: Dict[Tuple[int, int], list] = {}
    measure(close_pairs())
    before, crossed = dict(found), crossings()
    for _ in range(_MAX_ROUNDS):
        if not any(_fixable(bodies, i, j, g) for (i, j), gs in found.items() for g in gs):
            break
        changed = _round(bodies, found, min_gap)
        touched |= changed
        for b in changed:
            boxes[b] = _spline_box(bodies[b].segments)
        pairs = close_pairs()
        for p in set(found) - set(pairs):
            found.pop(p)
        measure((i, j) for i, j in pairs if i in changed or j in changed)
        if crossings() - crossed:
            break
    return touched, before, found


def _narrowest(found: dict, body: int, min_gap: float) -> float:
    """The narrowest gap of `body` in `found`, `min_gap` if it has none."""
    return min((g.distance for pair, gs in found.items() if body in pair for g in gs), default=min_gap)


def _nesting(shapes: list, b: int) -> list:
    """What lies inside what, between shape `b` and every other."""
    return [(shapes[b].contains(s), s.contains(shapes[b])) for k, s in enumerate(shapes) if k != b]


def _widen_cluster(result: topo.Result, cluster, min_gap: float) -> None:
    sources = [cluster.outer, *cluster.inners, *cluster.overlay_voids]
    inners = range(1, 1 + len(cluster.inners))
    drawn = [topo.to_shapely(c) for c in sources]
    held: Set[int] = set()
    while True:
        bodies = [_Body(list(c.segments), k in inners and k not in held and _is_free_form(c.segments),
                        list(c.segments)) for k, c in enumerate(sources)]
        boxes = [tuple(c.bbox) for c in sources]
        touched, before, found = _settle(bodies, boxes, min_gap)
        new = {k: dataclasses.replace(sources[k], segments=bodies[k].segments) for k in sorted(touched)}
        shapes = [topo.to_shapely(new[k]) if k in new else s for k, s in enumerate(drawn)]
        # no room: a curve left with a narrower gap than it had, or pushed across
        # another cut, goes back as drawn, and the others are widened around it
        worse = {b for b in touched
                 if _narrowest(found, b, min_gap) < _narrowest(before, b, min_gap) - _WORSE
                 or _nesting(shapes, b) != _nesting(drawn, b)}
        if not worse:
            break
        held |= worse

    name = cluster.label or "part"
    for k in new:
        box = boxes[k]
        result.warnings.append(topo.Diagnostic(
            "gap-widened",
            f"curve of {name} moved by up to {_displacement(bodies[k]):.3f} mm "
            f"to keep {min_gap:g} mm between cuts",
            points=[((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)],
        ))
    replace_contours(cluster, {id(sources[k]): contour for k, contour in new.items()})
    for gs in found.values():
        for g in gs:
            result.warnings.append(topo.Diagnostic(
                "gap-too-narrow",
                f"{g.distance:.3f} mm between cuts of {name}, under {min_gap:g} mm, not widened",
                points=[tuple(g.on_a), tuple(g.on_b)],
            ))


def widen_gaps(flat: FlatSheet, min_gap: float) -> FlatSheet:
    """
    The gaps between the cuts of a part brought to at least `min_gap` mm by
    deforming its free-form curves (MAP.md D92, D110): curve against outer,
    curve against any other cut, and the two sides of one curve. `min_gap` is a
    process choice: no default. The minima are `topo.geometry.gaps`.

    Who moves: only an inner made of clamped non-rational B-splines alone. The
    outer, holes, slots, windows and everything in the overlay never do;
    between two curves each moves half. For each minimum the p+1 control
    points of its span move by δ_i = N_i·v / ΣN², the smallest move that
    carries the point by v; the curve keeps its knots and its control-point
    count. Each round re-measures only the curves that moved.

    With no room, a curve that would end with a narrower gap than it had, or
    across another cut, stays as drawn.

    Every gap still under `min_gap` is reported as `gap-too-narrow`, with its
    two points; each deformed curve as `gap-widened`, with its largest move.
    Tips (two sides converging to 0 with no minimum) are not minima for topo
    and are not looked at.

    Mutates `flat` in place (`cluster.inners`) and returns it. Raises
    `ValueError` if `min_gap` is not a finite number > 0.
    """
    result = flat.result
    check_positive("widen_gaps", "min_gap", min_gap)
    for cluster in result.clusters:
        _widen_cluster(result, cluster, float(min_gap))
    return flat
