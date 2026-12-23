"""
snapbend/flat/stretch.py
------------------------
Stretch of a flat pattern along a line (MAP.md D98): the part is cut along
the line, everything on its left moves rigidly away from it, and where a
curve crossed the line a straight bridge joins the two sides. The cuts are
topo's (`topo.geometry.cut_by`, `translated`); here is the meaning: a bend
line on the line marks the middle of the bend zone and moves by half, the
flanges stay rigid. Which lines and by how much is the caller's
(`snapbend.bend_stretch` gives it from the bends' K).
"""

from __future__ import annotations

import dataclasses
import math
from typing import Iterable, List, Optional, Tuple

import topo

_ON_LINE = 1e-6    # mm — a point closer to the line is on it
_JOIN = 1e-6       # mm — two piece ends closer than this are one point

Point = Tuple[float, float]


class _Line:
    """The cut line, its left normal and the move of what lies beyond it."""

    def __init__(self, start: Point, end: Point, by: float):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        self.start = (float(start[0]), float(start[1]))
        self.u = (dx / length, dy / length)
        self.n = (-self.u[1], self.u[0])
        self.v = (self.n[0] * by, self.n[1] * by)

    def side(self, p: Point) -> float:
        """Signed distance of `p` from the line, > 0 on the left (moved)."""
        return (p[0] - self.start[0]) * self.n[0] + (p[1] - self.start[1]) * self.n[1]

    def region(self, reach: float) -> list:
        """The left half-plane as a ring, wide and deep `reach` mm."""
        (x, y), (ux, uy), (nx, ny) = self.start, self.u, self.n
        corners = [(x - reach * ux, y - reach * uy), (x + reach * ux, y + reach * uy),
                   (x + reach * (ux + nx), y + reach * (uy + ny)),
                   (x + reach * (nx - ux), y + reach * (ny - uy))]
        return topo.geometry.polygon(corners)

    def move(self, p: Point, share: float = 1.0) -> Point:
        return (p[0] + share * self.v[0], p[1] + share * self.v[1])

    def move_point(self, p: Point) -> Point:
        """A point beyond the line moves, one on it or behind stays."""
        return self.move(p) if self.side(p) > _ON_LINE else tuple(p)


def _samples(seg) -> List[Point]:
    t0, t1 = seg.t_range
    return [seg.point_at(t0 + (t1 - t0) * f) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]


def _on_line(seg, line: _Line) -> bool:
    return all(abs(line.side(p)) <= _ON_LINE for p in _samples(seg))


def _piece_side(seg, line: _Line) -> int:
    t0, t1 = seg.t_range
    return 1 if line.side(seg.point_at((t0 + t1) / 2)) > 0 else -1


def _ordered(seg, pieces: list) -> list:
    """`pieces` (the tiles of `seg` from `cut_by`) in the order of `seg`."""
    left = list(pieces)
    first = seg.endpoints()[0]
    k = next((i for i, p in enumerate(left) if math.dist(p.endpoints()[0], first) <= _JOIN), 0)
    out = [left.pop(k)]
    while left:
        tail = out[-1].endpoints()[1]
        k = next((i for i, p in enumerate(left) if math.dist(p.endpoints()[0], tail) <= _JOIN), None)
        if k is None:
            raise ValueError(f"stretch(): the pieces of a cut curve do not follow at {tail}")
        out.append(left.pop(k))
    return out


def _cut(seg, line: _Line, region: list) -> List[Tuple[object, int]]:
    """(piece, side) for each piece of `seg` in its order: side +1 beyond the
    line, -1 behind. A primitive lying on the line stays (-1)."""
    if _on_line(seg, line):
        return [(seg, -1)]
    inside = topo.geometry.cut_by(seg, region, keep="inside")
    outside = topo.geometry.cut_by(seg, region, keep="outside")
    if not inside:
        return [(seg, -1)]
    if not outside:
        return [(seg, 1)]
    return [(p, _piece_side(p, line)) for p in _ordered(seg, inside + outside)]


def _bridge(at: Point, line: _Line, outward: bool):
    a, b = (at, line.move(at)) if outward else (line.move(at), at)
    return topo.primitives.LineSeg(start=a, end=b)


def _stretch_chain(segments: list, styles: list, line: _Line, region: list,
                   closed: bool) -> Tuple[list, list]:
    """The segments of one curve cut, moved and bridged; styles kept aligned
    (a bridge takes the style of the piece before it)."""
    parts = []
    for k, seg in enumerate(segments):
        style = styles[k] if k < len(styles) else None
        parts += [(p, side, style) for p, side in _cut(seg, line, region)]
    out, out_styles = [], []
    for k, (piece, side, style) in enumerate(parts):
        if k and side != parts[k - 1][1]:
            out.append(_bridge(piece.endpoints()[0], line, outward=side > 0))
            out_styles.append(parts[k - 1][2])
        out.append(piece.translated(*line.v) if side > 0 else piece)
        out_styles.append(style)
    if closed and len(parts) > 1 and parts[-1][1] != parts[0][1]:
        out.append(_bridge(parts[0][0].endpoints()[0], line, outward=parts[0][1] > 0))
        out_styles.append(parts[-1][2])
    if any(s is None for s in out_styles):
        out_styles = []
    return out, out_styles


def _stretch_curve(curve, line: _Line, region: list, closed: bool, **fields):
    """A copy of `curve` (a topo curve or an overlay item) stretched."""
    segments, styles = _stretch_chain(list(curve.segments), list(getattr(curve, "styles", [])),
                                      line, region, closed)
    if hasattr(curve, "styles"):
        fields["styles"] = styles
    return dataclasses.replace(curve, segments=segments, **fields)


def _shift_curve(curve, line: _Line, share: float, **fields):
    """A copy of `curve` translated whole by `share` times the move."""
    dx, dy = share * line.v[0], share * line.v[1]
    return dataclasses.replace(curve, segments=[s.translated(dx, dy) for s in curve.segments],
                               **fields)


def _point_fields(item, line: _Line, share: Optional[float]) -> dict:
    """The point fields of an overlay item, moved: all by `share` when the
    item moves whole, else each point by its side."""
    def move(p):
        return line.move(p, share) if share is not None else line.move_point(p)
    names = {f.name for f in dataclasses.fields(item)}
    fields = {}
    for name in ("start", "end", "center", "representative_point"):
        p = getattr(item, name, None)
        if name in names and p is not None:
            fields[name] = move(p)
    if getattr(item, "pts", None):
        fields["pts"] = [move(p) for p in item.pts]
    if getattr(item, "dashes", None):
        fields["dashes"] = [(move(a), move(b)) for a, b in item.dashes]
    return fields


def _stretch_item(item, line: _Line, region: list):
    """One overlay item (a hole, a bend, an engraving, …) stretched. An open
    curve lying on the line (a bend line) moves by half: the material is added
    on both of its sides."""
    if not dataclasses.is_dataclass(item):
        return item
    segments = getattr(item, "segments", None)
    closed = isinstance(item, topo.model.ClosedCurve)
    ends = [getattr(item, "start", None), getattr(item, "end", None)]
    if not closed and (all(_on_line(s, line) for s in segments) if segments else
                       None not in ends and all(abs(line.side(p)) <= _ON_LINE for p in ends)):
        return _shift_curve(item, line, 0.5, **_point_fields(item, line, 0.5))
    if not segments:
        return dataclasses.replace(item, **_point_fields(item, line, None))
    sides ={side for s in segments for _, side in _cut(s, line, region)}
    if sides == {1}:
        return _shift_curve(item, line, 1.0, **_point_fields(item, line, 1.0))
    if sides == {-1}:
        return item
    return _stretch_curve(item, line, region, closed, **_point_fields(item, line, None))


def _stretch_contours(contours: Iterable, line: _Line, region: list) -> dict:
    """{id(old): new} for the contours of a cluster, parents re-linked to the
    new ones (outer first: a parent is always shallower)."""
    new: dict = {}
    for c in sorted(contours, key=lambda c: c.depth):
        parent = new.get(id(c.parent), c.parent) if c.parent is not None else None
        new[id(c)] = _stretch_curve(c, line, region, True, parent=parent)
    return new


def _shift_rendered(rendered, line: _Line):
    dx, dy = line.v
    return dataclasses.replace(
        rendered,
        strokes=[[(x + dx, y + dy) for x, y in s] for s in rendered.strokes],
        fills=[[(x + dx, y + dy) for x, y in f] for f in rendered.fills],
        texts=[dataclasses.replace(t, position=line.move(t.position)) for t in rendered.texts],
    )


def _reach(result: topo.Result, line: _Line) -> float:
    boxes = [c.outer.bbox for c in result.clusters] + [c.bbox for c in result.loose
                                                       if isinstance(c, topo.model.ClosedCurve)]
    pts = [line.start] + [(b[0], b[1]) for b in boxes] + [(b[2], b[3]) for b in boxes]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for curve in result.loose:
        for seg in curve.segments:
            for p in _samples(seg):
                xs.append(p[0])
                ys.append(p[1])
    return 4 * (math.hypot(max(xs) - min(xs), max(ys) - min(ys)) + 1.0)


def stretch(result: topo.Result, start: Point, end: Point, by: float) -> topo.Result:
    """
    The part stretched by `by` mm across the line through `start` → `end`
    (MAP.md D98): everything on the left of the line (looking from `start`
    to `end`) moves rigidly by `by` along the left normal, and where a curve
    crossed the line a straight bridge perpendicular to it joins the two
    sides. A curve lying on the line stays, except an open one (a bend line,
    `BendingLine.start/end/dashes` too), which moves by `by / 2`: it marks the
    middle of the bend zone, where the material is added. A hole, a slot, a
    text wholly beyond the line moves whole and keeps its shape and its
    distance from the bend. Works on every topo primitive.

    To stretch at a bend, pass its `start`/`end` (the side that moves is the
    one on the left: swap them for the other); to stretch several bends,
    call it once per bend and read each next bend from the result, which has
    moved. `snapbend.bend_stretch` gives `by` from the K of each bend.

    Mutates `result` in place — the contours of every cluster, the overlay
    items, `result.loose`, `result.texts` (position and drawn geometry; a
    text's `measures` are left as they were) — and returns it. Raises
    `ValueError` if `by` is not a finite number > 0 (shortening removes
    material: not done) or if `start` and `end` are the same point.
    """
    if not isinstance(by, (int, float)) or not math.isfinite(by) or by <= 0:
        raise ValueError(f"stretch(): by must be a finite number > 0, got {by!r}")
    if math.dist(start, end) <= _ON_LINE:
        raise ValueError("stretch(): start and end are the same point, no line")
    line = _Line(start, end, float(by))
    region = line.region(_reach(result, line))

    for cluster in result.clusters:
        new = _stretch_contours([cluster.outer] + list(cluster.inners), line, region)
        cluster.outer = new[id(cluster.outer)]
        cluster.inners = [new[id(c)] for c in cluster.inners]
        if cluster.overlay is not None:
            for name, items in list(cluster.overlay.items()):
                cluster.overlay.attach(name, [_stretch_item(i, line, region) for i in items])
    result.loose = [_stretch_item(c, line, region) for c in result.loose]
    result.texts = [
        dataclasses.replace(t, position=line.move(t.position), rendered=_shift_rendered(t.rendered, line))
        if line.side(t.position) > _ON_LINE else t
        for t in result.texts
    ]
    return result
