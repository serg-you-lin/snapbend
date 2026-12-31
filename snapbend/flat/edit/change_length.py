"""
snapbend/flat/edit/change_length.py
-----------------------------------
A flat pattern made longer or shorter across a line (MAP.md D98, D100): the
part is cut along the line and everything on its left moves rigidly. Longer:
where a curve crossed the line a straight bridge joins the two sides. Shorter:
a strip centred on the line is removed. The cut and the bridges are topo's
(`topo.geometry.cut_and_shift`); here is the meaning: a bend
line on the line marks the middle of the bend zone and moves by half, the
flanges stay rigid. Which lines and by how much is the caller's
(`snapbend.bend_stretch` gives it from the bends' K).
"""

from __future__ import annotations

import dataclasses
import math
from typing import Iterable, List, Optional, Tuple

import topo

from ..sheet import FlatSheet
from .common import replace_contours

_ON_LINE = 1e-6    # mm — a point closer to the line is on it
_JOIN = 1e-6       # mm — two piece ends closer than this are one point
_ROUNDING = 0.01   # mm — drift a drawing with rounded coordinates may show: an
                   # edge still perpendicular, a bend stroke still on the line

_STILL_TRUE = ("split", "WARNING")   # what stays in `meta` when the size changes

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
        self.half = max(0.0, -by) / 2    # half the strip removed, 0 when longer

    def side(self, p: Point) -> float:
        """Signed distance of `p` from the line, > 0 on the left (moved)."""
        return (p[0] - self.start[0]) * self.n[0] + (p[1] - self.start[1]) * self.n[1]

    def strip(self, reach: float) -> list:
        """The strip to remove as a ring, short of its borders by `_ON_LINE`."""
        (x, y), (ux, uy), (nx, ny) = self.start, self.u, self.n
        h = self.half - _ON_LINE
        return topo.geometry.polygon([
            (x - reach * ux - h * nx, y - reach * uy - h * ny),
            (x + reach * ux - h * nx, y + reach * uy - h * ny),
            (x + reach * ux + h * nx, y + reach * uy + h * ny),
            (x - reach * ux + h * nx, y - reach * uy + h * ny)])

    def move(self, p: Point, share: float = 1.0) -> Point:
        return (p[0] + share * self.v[0], p[1] + share * self.v[1])

    def move_point(self, p: Point) -> Point:
        """A point beyond the line moves, one on it or behind stays; one in
        the strip to remove goes to the seam."""
        d = self.side(p)
        if self.half and abs(d) < self.half:
            return (p[0] - (d + self.half) * self.n[0], p[1] - (d + self.half) * self.n[1])
        return self.move(p) if d > _ON_LINE else tuple(p)


def _samples(seg) -> List[Point]:
    t0, t1 = seg.t_range
    return [seg.point_at(t0 + (t1 - t0) * f) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]


def _on_line(seg, line: _Line, tolerance: float = _ON_LINE) -> bool:
    return all(abs(line.side(p)) <= tolerance for p in _samples(seg))


def _piece_side(seg, line: _Line) -> int:
    t0, t1 = seg.t_range
    return 1 if line.side(seg.point_at((t0 + t1) / 2)) > 0 else -1


def _is_across(seg, line: _Line) -> bool:
    """A straight segment perpendicular to the line: over the width of the
    strip it drifts sideways by `_ROUNDING` at most."""
    if not isinstance(seg, topo.primitives.LineSeg):
        return False
    a, b = seg.endpoints()
    along = abs((b[0] - a[0]) * line.u[0] + (b[1] - a[1]) * line.u[1])
    deep = abs(line.side(b) - line.side(a))
    return deep > _ON_LINE and along <= deep and along * min(1.0, 2 * line.half / deep) <= _ROUNDING


def _in_strip(seg, line: _Line, strip: list) -> bool:
    """`seg` enters the strip to remove (touching its border is not entering)."""
    if isinstance(seg, topo.primitives.LineSeg):
        a, b = (line.side(p) for p in seg.endpoints())
        return min(a, b) < line.half - _ON_LINE and max(a, b) > _ON_LINE - line.half
    return bool(topo.geometry.cut_by(seg, strip, keep="inside"))


def _folds(a, b, line: _Line) -> bool:
    """Two edges along the line that run back on each other."""
    along = []
    for seg in (a, b):
        if not isinstance(seg, topo.primitives.LineSeg):
            return False
        p, q = seg.endpoints()
        if abs(line.side(p) - line.side(q)) > _ROUNDING:
            return False
        along.append((q[0] - p[0]) * line.u[0] + (q[1] - p[1]) * line.u[1])
    return along[0] * along[1] < 0


def _refuse(at: Point, line: _Line):
    raise ValueError(f"change_length(): cannot shorten by {2 * line.half:g} mm: the strip to remove "
                     f"holds more than edges perpendicular to the line, near ({at[0]:.3f}, {at[1]:.3f})")


def _shorten_chain(segments: list, styles: list, line: _Line, strip: list,
                   closed: bool) -> Tuple[list, list]:
    """The segments of one curve with the strip removed; an edge wholly in
    the strip disappears, its style with it."""
    out, out_styles, gaps = [], [], []
    for k, seg in enumerate(segments):
        if _is_across(seg, line):
            a, b = (line.move_point(p) for p in seg.endpoints())
            if math.dist(a, b) <= _JOIN:
                gaps.append((len(out) - 1, len(out), seg))
                continue
            if math.dist(a, b) <= _ROUNDING < math.dist(*seg.endpoints()):
                gaps.append((len(out) - 1, len(out) + 1, seg))   # gone but for the rounding
            seg = topo.primitives.LineSeg(start=a, end=b)
        elif _in_strip(seg, line, strip):
            _refuse(seg.point_at(sum(seg.t_range) / 2), line)
        elif _piece_side(seg, line) > 0:
            seg = seg.translated(*line.v)
        out.append(seg)
        out_styles.append(styles[k] if k < len(styles) else None)
    for before, after, seg in gaps:
        if not out:
            _refuse(seg.endpoints()[0], line)
        if ((closed or (before >= 0 and after < len(out)))
                and _folds(out[before], out[after % len(out)], line)):
            _refuse(seg.endpoints()[0], line)
    if any(s is None for s in out_styles):
        out_styles = []
    return out, out_styles


def _lengthened(segments: list, line: _Line) -> list:
    """topo's pieces of one curve cut on the line, moved and bridged."""
    x, y = line.start
    return topo.geometry.cut_and_shift(segments, line.start, (x + line.u[0], y + line.u[1]), line.v)


def _stretch_chain(segments: list, styles: list, line: _Line, strip: list,
                   closed: bool) -> Tuple[list, list]:
    """The segments of one curve made longer or shorter; styles kept aligned
    (a bridge takes the style of the piece before it)."""
    if line.half:
        return _shorten_chain(segments, styles, line, strip, closed)
    pieces = _lengthened(segments, line)
    out_styles = [styles[p.index] if p.index < len(styles) else None for p in pieces]
    if any(s is None for s in out_styles):
        out_styles = []
    return [p.segment for p in pieces], out_styles


def _stretch_curve(curve, line: _Line, strip: list, closed: bool, **fields):
    """A copy of `curve` (a topo curve or an overlay item) stretched."""
    segments, styles = _stretch_chain(list(curve.segments), list(getattr(curve, "styles", [])),
                                      line, strip, closed)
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
        moved = [(a, b, move(a), move(b)) for a, b in item.dashes]
        # a dash removed with the strip goes; one drawn as a dot stays
        fields["dashes"] = [(c, d) for a, b, c, d in moved
                            if math.dist(c, d) > _JOIN or math.dist(a, b) <= _JOIN]
    return fields


def _stretch_item(item, line: _Line, strip: list):
    """One overlay item (a hole, a bend, an engraving, …) stretched. An open
    curve lying on the line (a bend line) moves by half: the material is added
    on both of its sides."""
    if not dataclasses.is_dataclass(item):
        return item
    segments = getattr(item, "segments", None)
    closed = isinstance(item, topo.model.ClosedCurve)
    ends = [getattr(item, "start", None), getattr(item, "end", None)]
    if not closed and (all(_on_line(s, line, _ROUNDING) for s in segments) if segments else
                       None not in ends and all(abs(line.side(p)) <= _ROUNDING for p in ends)):
        return _shift_curve(item, line, 0.5, **_point_fields(item, line, 0.5))
    if not segments:
        if line.half and None not in ends:
            _shorten_chain([topo.primitives.LineSeg(start=ends[0], end=ends[1])], [], line, strip, False)
        return dataclasses.replace(item, **_point_fields(item, line, None))
    if line.half:
        ds = [line.side(p) for s in segments for p in _samples(s)]
        clear = not any(_in_strip(s, line, strip) for s in segments)
        sides = {1 if d > 0 else -1 for d in ds} if clear else {1, -1}
    else:
        sides = {1 if p.kind == "moved" else -1 for p in _lengthened(segments, line)}
    if sides == {1}:
        return _shift_curve(item, line, 1.0, **_point_fields(item, line, 1.0))
    if sides == {-1}:
        return item
    return _stretch_curve(item, line, strip, closed, **_point_fields(item, line, None))


def _stretch_contours(contours: Iterable, line: _Line, strip: list) -> dict:
    """{id(old): new} for the contours of a cluster (`replace_contours`)."""
    return {id(c): _stretch_curve(c, line, strip, True) for c in contours}


def _shift_rendered(rendered, line: _Line, share: float):
    dx, dy = share * line.v[0], share * line.v[1]
    return dataclasses.replace(
        rendered,
        strokes=[[(x + dx, y + dy) for x, y in s] for s in rendered.strokes],
        fills=[[(x + dx, y + dy) for x, y in f] for f in rendered.fills],
        texts=[dataclasses.replace(t, position=line.move(t.position, share)) for t in rendered.texts],
    )


def _shift_text(text, line: _Line):
    """A text beyond the line moves whole, one in the removed strip by half."""
    d = line.side(text.position)
    if d <= max(_ON_LINE, line.half) and not (line.half and abs(d) < line.half):
        return text
    share = 0.5 if line.half and abs(d) < line.half else 1.0
    return dataclasses.replace(text, position=line.move(text.position, share),
                               rendered=_shift_rendered(text.rendered, line, share))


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


def change_length(flat: FlatSheet, start: Point, end: Point, by: float) -> FlatSheet:
    """
    The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across
    the line through `start` → `end` (MAP.md D98, D100): everything on the left
    of the line (looking from `start` to `end`) moves rigidly by `by` along
    the left normal.

    Longer: where a curve crossed the line a straight bridge perpendicular to
    it joins the two sides. Shorter: a strip `|by|` wide centred on the line
    is removed, the exact inverse. Only straight edges perpendicular to the
    line (within 0.01 mm over the strip, for drawings with rounded
    coordinates) may be in the strip: a hole, a corner, an arc, a slanted edge there
    has no right answer and is refused.

    An open curve lying on the line (a bend line, `BendingLine.start/end/
    dashes` too) moves by `by / 2`: it marks the middle of the bend zone. A
    hole, a slot, a text wholly beyond the line moves whole.

    To work at a bend, pass its `start`/`end` (swap them to move the other
    side); for several bends, call it once per bend and read each next bend
    from the result, which has moved. `snapbend.bend_stretch` gives `by`.

    What is no longer true is dropped: the `rule`, K and deduction of a bend on
    the line, the `position` of every bend, `flanges`, `sides` and the sizes in
    `meta`, where `length_changed` lists each `by`.

    Mutates `flat` in place — the contours of every cluster, the overlay
    items, `loose`, `texts` (position and drawn geometry; a
    text's `measures` are left as they were) — and returns it. Raises
    `ValueError`, with `flat` untouched, if `by` is 0 or not finite, if
    `start` and `end` are the same point, or if the strip is not clear.
    """
    if not isinstance(by, (int, float)) or not math.isfinite(by) or by == 0:
        raise ValueError(f"change_length(): by must be a finite number other than 0, got {by!r}")
    if math.dist(start, end) <= _ON_LINE:
        raise ValueError("change_length(): start and end are the same point, no line")
    result, line = flat.result, _Line(start, end, float(by))
    strip = line.strip(_reach(result, line) + abs(by)) if by < 0 else []

    on_line = [b.bend for b in flat.bending_lines if b.bend is not None
               and all(abs(line.side(p)) <= _ROUNDING for p in (b.start, b.end))]

    # everything is computed before anything is assigned: a refusal leaves
    # the result as it was
    clusters = []
    for cluster in result.clusters:
        new = _stretch_contours([cluster.outer] + list(cluster.inners), line, strip)
        overlay = {} if cluster.overlay is None else {
            name: [_stretch_item(i, line, strip) for i in items]
            for name, items in cluster.overlay.items()}
        clusters.append((new, overlay))
    loose = [_stretch_item(c, line, strip) for c in result.loose]
    texts = [_shift_text(t, line) for t in result.texts]

    for cluster, (new, overlay) in zip(result.clusters, clusters):
        for name, items in overlay.items():
            cluster.overlay.attach(name, items)
        replace_contours(cluster, new)
    result.loose = loose
    result.texts = texts
    for bend in flat.bends:
        bend.position = None
        if any(bend is b for b in on_line):
            bend.rule, bend.source, bend.fallback = "changed", "", False
            bend.k_factor = bend.deduction = bend.setback = None
            bend.bend_allowance = 0.0
    flat.flanges, flat.sides, flat.reference = [], [], []
    flat.meta = {**{k: flat.meta[k] for k in _STILL_TRUE if k in flat.meta},
                 "length_changed": [*flat.meta.get("length_changed", []), by]}
    return flat
