"""
snapbend/flat/clearance.py
--------------------------
Widening of the gaps between cuts that are narrower than the process allows:
the material between two cuts must hold, and a slot must be wide enough to be
cut (MAP.md D92). The minima of the distance are topo's
(`topo.geometry.gaps`, topo MAP.md D357); here is the meaning: the outer
stays where it is, holes and slots move, a hole keeps its shape.
"""

from __future__ import annotations

import bisect
import dataclasses
import math
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

import topo

_MARGIN = 1e-3     # mm past the minimum: the minimum slides while it is widened
_MAX_ROUNDS = 60   # a body squeezed from two sides never converges: stop and report
_CROSSING = 1e-9   # mm — a crossing has no direction to widen along

_FIXED, _RIGID, _SPLINE = "fixed", "rigid", "spline"

Vector = Tuple[float, float]


@dataclass
class _Body:
    """One closed boundary of a cluster and how it may move."""
    segments: list
    mode:     str
    moved:    Vector = (0.0, 0.0)           # rigid: total translation so far
    start:    list = field(default_factory=list)


def _mode(segments: list, movable: bool) -> str:
    """`spline` when every primitive is a clamped non-rational B-spline (it is
    deformed locally), `rigid` for any other movable boundary (it is
    translated whole: a round hole stays round), `fixed` for the outer."""
    if not movable:
        return _FIXED
    for s in segments:
        if not isinstance(s, topo.primitives.BSplineSeg) or not s.clamped:
            return _RIGID
        if s.weights and any(abs(w - s.weights[0]) > 1e-12 for w in s.weights):
            return _RIGID
    return _SPLINE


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
    if i == j:
        return topo.geometry.gaps(a, within=min_gap)
    return topo.geometry.gaps(a, bodies[j].segments, within=min_gap)


def _fixable(bodies: List[_Body], i: int, j: int, g) -> bool:
    """A gap is widened only if something can move it: a crossing has no
    direction, a fixed or rigid boundary cannot widen itself."""
    if g.distance < _CROSSING:
        return False
    if i == j:
        return bodies[i].mode == _SPLINE
    return bodies[i].mode != _FIXED or bodies[j].mode != _FIXED


def _round(bodies: List[_Body], found: Dict[Tuple[int, int], list], min_gap: float) -> Set[int]:
    """One correction for every fixable gap; returns the bodies that moved."""
    shifts: Dict[int, Vector] = {}                        # rigid body -> translation
    points: Dict[Tuple[int, int, int], Vector] = {}       # (body, segment, control point) -> move
    for (i, j), gs in found.items():
        for g in gs:
            if not _fixable(bodies, i, j, g):
                continue
            nx = (g.on_a[0] - g.on_b[0]) / g.distance
            ny = (g.on_a[1] - g.on_b[1]) / g.distance
            movers = [(i, g.index_a, g.t_a, 1.0), (j, g.index_b, g.t_b, -1.0)]
            movers = [m for m in movers if bodies[m[0]].mode != _FIXED]
            need = (min_gap + _MARGIN - g.distance) / len(movers)
            for b, si, t, sign in movers:
                v = (sign * nx * need, sign * ny * need)
                if bodies[b].mode == _RIGID:
                    _longest(shifts, b, v)
                    continue
                N = _basis(bodies[b].segments[si], t)
                S = sum(w * w for _, w in N)
                for ci, w in N:
                    _longest(points, (b, si, ci), (v[0] * w / S, v[1] * w / S))
    for b, (dx, dy) in shifts.items():
        body = bodies[b]
        body.segments = [s.translated(dx, dy) for s in body.segments]
        body.moved = (body.moved[0] + dx, body.moved[1] + dy)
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
    return set(shifts) | set(by_body)


def _displacement(body: _Body) -> float:
    """The largest move of the boundary: the translation of a rigid one, the
    largest control-point move of a spline."""
    if body.mode == _RIGID:
        return math.hypot(*body.moved)
    return max((math.dist(a, b) for s0, s1 in zip(body.start, body.segments)
                for a, b in zip(s0.control_points, s1.control_points)), default=0.0)


def _widen_cluster(result: topo.Result, cluster, min_gap: float) -> None:
    voids = [(name, k, item) for name, items in (cluster.overlay.items() if cluster.overlay else [])
             for k, item in enumerate(items)
             if any(item is v for v in cluster.overlay_voids)]
    sources = [cluster.outer] + list(cluster.inners) + [item for _, _, item in voids]
    bodies = [_Body(list(c.segments), _mode(list(c.segments), movable=k > 0))
              for k, c in enumerate(sources)]
    for b in bodies:
        b.start = list(b.segments)
    boxes = [tuple(c.bbox) for c in sources]
    touched: Set[int] = set()
    pairs = [(i, j) for i in range(len(bodies)) for j in range(i, len(bodies))
             if _apart(boxes[i], boxes[j]) <= min_gap]

    found: Dict[Tuple[int, int], list] = {}
    dirty = set(pairs)
    for _ in range(_MAX_ROUNDS):
        for p in dirty:
            gs = _measure(bodies, *p, min_gap)
            if gs:
                found[p] = gs
            else:
                found.pop(p, None)
        if not any(_fixable(bodies, i, j, g) for (i, j), gs in found.items() for g in gs):
            break
        before = [b.moved for b in bodies]
        changed = _round(bodies, found, min_gap)
        touched |= changed
        for b in changed:
            if bodies[b].mode == _SPLINE:
                boxes[b] = _spline_box(bodies[b].segments)
            else:
                dx = bodies[b].moved[0] - before[b][0]
                dy = bodies[b].moved[1] - before[b][1]
                x0, y0, x1, y1 = boxes[b]
                boxes[b] = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
        pairs = [(i, j) for i in range(len(bodies)) for j in range(i, len(bodies))
                 if _apart(boxes[i], boxes[j]) <= min_gap]
        dirty = {(i, j) for i, j in pairs if i in changed or j in changed}
        for p in list(found):
            if p not in pairs:
                found.pop(p)

    name = cluster.label or "part"
    for k in sorted(touched):
        src, body = sources[k], bodies[k]
        if k <= len(cluster.inners):
            cluster.inners[k - 1] = dataclasses.replace(src, segments=body.segments)
        else:
            coll, idx, item = voids[k - 1 - len(cluster.inners)]
            fields = {"segments": body.segments}
            if body.mode == _RIGID and hasattr(item, "center"):
                fields["center"] = (item.center[0] + body.moved[0], item.center[1] + body.moved[1])
            items = list(cluster.overlay.get(coll))
            items[idx] = dataclasses.replace(item, **fields)
            cluster.overlay.attach(coll, items)
        box = boxes[k]
        result.warnings.append(topo.Diagnostic(
            "gap-widened",
            f"{body.mode} contour of {name} moved by up to {_displacement(body):.3f} mm "
            f"to keep {min_gap:g} mm between cuts",
            points=[((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)],
        ))
    for (i, j), gs in found.items():
        for g in gs:
            result.warnings.append(topo.Diagnostic(
                "gap-too-narrow",
                f"{g.distance:.3f} mm between cuts of {name}, under {min_gap:g} mm, not widened",
                points=[tuple(g.on_a), tuple(g.on_b)],
            ))


def widen_gaps(result: topo.Result, min_gap: float) -> topo.Result:
    """
    Every local minimum of the distance between the cuts of a part brought to
    at least `min_gap` mm (MAP.md D92): outer against inner, inner against
    inner, and the two sides of one slot. `min_gap` is a process choice: no
    default. The minima are `topo.geometry.gaps`.

    Who moves: the outer never; between two inners each moves half. A
    boundary made only of clamped non-rational B-splines is deformed
    locally: for each minimum the p+1 control points of its span move by
    δ_i = N_i·v / ΣN², the smallest move that carries the point by v; the
    curve keeps its knots and its control-point count. Any other boundary
    (a round hole, a slot of lines and arcs, a `Hole` of the overlay) is
    translated whole and keeps its shape. Each round re-measures only the
    boundaries that moved, until no minimum is left.

    Not widened, reported as `gap-too-narrow`: a crossing, the outer with
    itself, a rigid boundary with itself, a boundary squeezed from two sides
    that does not converge. Tips (two sides converging to 0 with no minimum)
    are not minima for topo and are not looked at. Each moved boundary gets a
    `gap-widened` warning with its largest move.

    Mutates `result` in place (`cluster.inners`, the void items of
    `cluster.overlay`) and returns it. Raises `ValueError` if `min_gap` is
    not a finite number > 0.
    """
    if not isinstance(min_gap, (int, float)) or not math.isfinite(min_gap) or min_gap <= 0:
        raise ValueError(f"widen_gaps(): min_gap must be a finite number > 0, got {min_gap!r}")
    for cluster in result.clusters:
        _widen_cluster(result, cluster, float(min_gap))
    return result
