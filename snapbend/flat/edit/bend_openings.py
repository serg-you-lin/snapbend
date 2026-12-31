"""
snapbend/flat/edit/bend_openings.py
-----------------------------------
Small openings on a bend line beside the holes and cuts too near it, which
would come out of shape over the die (MAP.md D114). Never cut on their own:
only when the caller gives a `BendOpening`.
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import topo
from shapely.geometry import LineString

from ..features import BendingLine, Hole
from ..sheet import FlatSheet
from ..topo_gaps import TOUCH
from .common import check_positive, replace_contours, void_items
from .cutouts import add_inner, part_around
from .trim import cut_bend

Span = Tuple[float, float]

SHAPES = ("stadium", "rectangle")
_NOISE = 1e-3       # mm, mm² — sampling of `topo.to_shapely`: less than this is no overlap
_SAME_LINE = 0.1    # mm — strokes this near the same line are one bend, as in `detect.py`


@dataclass(frozen=True)
class BendOpening:
    """
    The opening cut on a bend line, centred on it.

    shape:     "stadium" or "rectangle"
    width:     across the bend; None = that of the calibration for the thickness
    overhang:  how much longer than the cut the straight sides are, at each end

    The straight sides are as long as the cut is wide along the bend; the round
    ends of a stadium come after them.
    """
    shape: str = "stadium"
    width: Optional[float] = None
    overhang: float = 0.0

    def __post_init__(self):
        if self.shape not in SHAPES:
            raise ValueError(f"BendOpening(): shape must be one of {SHAPES}, got {self.shape!r}")
        if self.width is not None:
            check_positive("BendOpening", "width", self.width)
        if not (math.isfinite(self.overhang) and self.overhang >= 0):
            raise ValueError(f"BendOpening(): overhang must be a finite number >= 0, got {self.overhang!r}")


@dataclass(frozen=True)
class NearCut:
    """
    A cut too near a bend.

    cut:         the `Hole` or the inner contour
    distance:    from its border to the bend line
    start, end:  the cut projected on the bend line, its whole width
    """
    cluster: topo.Cluster
    bend: BendingLine
    cut: topo.model.ClosedCurve
    distance: float
    start: Tuple[float, float]
    end: Tuple[float, float]


def find_near_cuts(flat: FlatSheet, *, min_distance: Optional[float] = None) -> List[NearCut]:
    """
    Every hole or inner contour nearer than `min_distance` to a bend line of its
    part. `min_distance=None`: `Calibration.min_cut_distance`, from the sheet and
    from each bend; a drawing says neither, so set `thickness` and call
    `FlatSheet.set_bends()`. The bends must have been read (`features="all"`).
    Changes nothing.

    Not listed: a cut that crosses the bend line or lies against it, one beside a stretch of line
    that is already open, a notch of the outer. Raises ValueError on a measure
    that is not a finite number > 0, or not known and needed.
    """
    if min_distance is not None:
        check_positive("find_near_cuts", "min_distance", min_distance)
    found = []
    for cluster in flat.clusters:
        cuts = [(cut, topo.to_shapely(contour)) for cut, contour in void_items(cluster)]
        for bend in cluster.features("bending_lines") if cuts else []:
            line = LineString([bend.start, bend.end])
            if line.length <= _NOISE:
                continue
            band = line.buffer(min_distance or _min_distance(flat, bend), cap_style="flat")
            crossed = [line.intersection(shape) for _, shape in cuts]
            open_spans = [_span(bend, piece) for hit in crossed if hit.length > _NOISE
                          for piece in getattr(hit, "geoms", [hit]) if piece.length > _NOISE]
            for (cut, shape), hit in zip(cuts, crossed):
                if hit.length > _NOISE or line.distance(shape) <= _NOISE or shape.intersection(band).area <= _NOISE:
                    continue
                lo, hi = _span(bend, shape)
                if any(a <= lo + _NOISE and hi <= b + _NOISE for a, b in open_spans):
                    continue
                found.append(NearCut(cluster, bend, cut, line.distance(shape),
                                     _at(bend, lo), _at(bend, hi)))
    return found


def _min_distance(flat: FlatSheet, line: BendingLine) -> float:
    thickness = flat.known_thickness("find_near_cuts()")
    bend = line.bend
    if bend is None:
        raise ValueError(f"find_near_cuts(): how the bend from ({line.start[0]:.3f}, {line.start[1]:.3f}) to "
                         f"({line.end[0]:.3f}, {line.end[1]:.3f}) is made is not known: call set_bends(angle) "
                         "on the sheet, or pass min_distance.")
    return flat.resolved_calibration().min_cut_distance(
        thickness, bend.angle, flat.material, cava=bend.cava, radius=bend.radius, k_factor=bend.k_factor)


def open_bends(flat: FlatSheet, opening: Optional[BendOpening] = None, *, min_distance: Optional[float] = None,
               at: Optional[Sequence[NearCut]] = None, move_touching: bool = False) -> FlatSheet:
    """
    `opening` cut on the bend line beside every cut of `find_near_cuts()`, or
    only beside those in `at` (some of its answer on this same `flat`). With
    `opening=None`, the default, nothing is cut: each one gives a warning only.

    It is as long as the cut beside it, see `BendOpening`; two that would leave
    less than their width between them on one bend become one. The bend line is cut there: one `BendingLine` per piece, still
    one bend for `describe_features`; the dashes of a cut one are dropped
    (`trim_bending_lines` again).

    A cut so near that its own opening would touch it gets none, and the warning
    `cut-touches-opening`. With `move_touching=True` it is moved instead, square
    to the bend, until its nearest side lies on the bend line (`cut-moved`, with
    the millimetres); a straight side cuts the bend line too. Texts and loose
    marks drawn on it stay where they are. No room for the move: it stays, with
    `cut-touches-opening`.

    Mutates `flat` (`cluster.inners`, the overlay, `warnings`) and returns it.
    Other warnings: `cut-near-bend` (nothing was asked for),
    `bend-opening-skipped` (it would touch another cut or the border).
    Raises ValueError, with `flat` untouched, on a measure that is not valid, or
    not known and needed.
    """
    result = flat.result
    near = find_near_cuts(flat, min_distance=min_distance) if at is None else list(at)
    if opening is None:
        result.warnings.extend(topo.Diagnostic(
            "cut-near-bend", f"a cut is {n.distance:.2f} mm from a bend line", points=[n.start, n.end])
            for n in near)
        return flat
    width = opening_width(flat, opening)
    past = opening.overhang + (width / 2.0 if opening.shape == "stadium" else 0.0)
    near = _without_touching(result, near, width, move_touching)
    for cluster in result.clusters:
        bends = _unique([n.bend for n in near if n.cluster is cluster])
        for group in topo.geometry.group_collinear_lines(bends, tolerance=_SAME_LINE) if bends else []:
            axis = group[0]
            members = {id(b) for b in group}
            spans = [_ordered(_along(axis, n.start), _along(axis, n.end))
                     for n in near if n.cluster is cluster and id(n.bend) in members]
            for lo, hi in _joined([(a - past, b + past) for a, b in spans], width):
                contour = _contour(opening.shape, axis, lo, hi, width)
                try:
                    add_inner(flat, contour)
                except ValueError as error:
                    result.warnings.append(topo.Diagnostic(
                        "bend-opening-skipped", f"no opening on the bend: {error}",
                        points=[_at(axis, lo), _at(axis, hi)]))
                    continue
                cut_bends(cluster, contour)
    return flat


def cut_bends(cluster: topo.Cluster, ring: list) -> None:
    cluster.overlay.attach("bending_lines", [
        piece for bend in cluster.features("bending_lines") for piece in cut_bend(bend, ring, "outside")])


def _without_touching(result: topo.Result, near: List[NearCut], width: float, move: bool) -> List[NearCut]:
    """`near` less the cuts an opening `width` wide would touch: moved onto the
    bend line if `move`, else reported."""
    out, moved = [], {}
    for n in near:
        n = _follow(n, moved)
        contour = _contour_of(n)
        lo, hi = _span(n.bend, topo.to_shapely(contour))
        gap = topo.geometry.gap(contour, topo.primitives.LineSeg(
            start=_at(n.bend, lo - 1.0), end=_at(n.bend, hi + 1.0)))
        if gap.distance > width / 2.0 + TOUCH:
            out.append(n)
            continue
        reason = f"a cut {gap.distance:.2f} mm from the bend line touches an opening {width:g} mm wide"
        if move:
            try:
                new = _move(result, n, contour, (gap.on_b[0] - gap.on_a[0], gap.on_b[1] - gap.on_a[1]))
            except ValueError as error:
                reason += f"; not moved: {error}"
            else:
                moved[id(n.cut)] = (n.cut, new)
                result.warnings.append(topo.Diagnostic(
                    "cut-moved", f"a cut moved by {gap.distance:.2f} mm onto the bend line",
                    points=[gap.on_a, gap.on_b]))
                continue
        result.warnings.append(topo.Diagnostic("cut-touches-opening", reason, points=[gap.on_a, gap.on_b]))
    return [_follow(n, moved) for n in out]


def _follow(n: NearCut, moved: dict) -> NearCut:
    """`n` measured again if its cut was moved, for another bend."""
    while id(n.cut) in moved:
        n = dataclasses.replace(n, cut=moved[id(n.cut)][1])
        shape = topo.to_shapely(_contour_of(n))
        lo, hi = _span(n.bend, shape)
        n = dataclasses.replace(n, start=_at(n.bend, lo), end=_at(n.bend, hi),
                                distance=LineString([n.bend.start, n.bend.end]).distance(shape))
    return n


def _contour_of(n: NearCut):
    return next(contour for item, contour in void_items(n.cluster) if item is n.cut)


def _move(result: topo.Result, n: NearCut, contour, by: Tuple[float, float]):
    """The cut of `n` translated in its cluster; ValueError, nothing touched, if
    there is no room or it is not a cut to move."""
    cut, cluster = n.cut, n.cluster
    in_inners = any(c is cut for c in cluster.inners)
    if not in_inners and not isinstance(cut, Hole):
        raise ValueError("it is not a valid cut.")
    if any(c.parent is cut for c in cluster.inners):
        raise ValueError("there is something inside it.")
    if part_around(result, _translated(contour, by), "the cut in its new place", ignore=cut) is not cluster:
        raise ValueError("it would end in another part.")
    new = _translated(cut, by)
    if in_inners:
        replace_contours(cluster, {id(cut): new})
    else:
        for name, items in list(cluster.overlay.items()):
            if any(i is cut for i in items):
                cluster.overlay.attach(name, [new if i is cut else i for i in items])
        cluster.update_tree()
    side = [_ordered(_along(n.bend, s.start), _along(n.bend, s.end)) for s in new.segments
            if isinstance(s, topo.primitives.LineSeg)
            and all(math.dist(p, _at(n.bend, _along(n.bend, p))) <= _NOISE for p in (s.start, s.end))]
    for lo, hi in side:
        if hi - lo > _NOISE:
            cut_bends(cluster, _contour("rectangle", n.bend, lo, hi, 1.0))
    return new


def _translated(curve, by: Tuple[float, float]):
    names = {f.name for f in dataclasses.fields(curve)}
    points = {name: (p[0] + by[0], p[1] + by[1]) for name in ("center", "representative_point")
              if name in names and (p := getattr(curve, name)) is not None}
    return dataclasses.replace(curve, segments=[s.translated(*by) for s in curve.segments], **points)


def opening_width(flat: FlatSheet, opening: BendOpening) -> float:
    """That of the opening, or of the calibration for the thickness."""
    if opening.width is not None:
        return opening.width
    return flat.resolved_calibration().opening_width(flat.known_thickness("BendOpening without a width"))


def _contour(shape: str, axis: BendingLine, lo: float, hi: float, width: float) -> list:
    build = topo.geometry.stadium if shape == "stadium" else topo.geometry.rectangle
    (x0, y0), (x1, y1) = axis.start, axis.end
    return build(hi - lo, width, center=_at(axis, (lo + hi) / 2.0),
                 angle=math.degrees(math.atan2(y1 - y0, x1 - x0)))


def _along(axis: BendingLine, point) -> float:
    (x0, y0), (x1, y1) = axis.start, axis.end
    return ((point[0] - x0) * (x1 - x0) + (point[1] - y0) * (y1 - y0)) / math.dist(axis.start, axis.end)


def _at(axis: BendingLine, t: float) -> Tuple[float, float]:
    (x0, y0), (x1, y1) = axis.start, axis.end
    k = t / math.dist(axis.start, axis.end)
    return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k


def _ordered(a: float, b: float) -> Span:
    return min(a, b), max(a, b)


def _span(axis: BendingLine, shape) -> Span:
    """Where a shapely shape begins and ends along the line."""
    along = [_along(axis, p) for part in getattr(shape, "geoms", [shape])
             for p in (part.exterior.coords if part.geom_type == "Polygon" else part.coords)]
    return min(along), max(along)


def _joined(spans: List[Span], gap: float) -> List[Span]:
    """The spans in order, those with less than `gap` between them made one."""
    out: List[Span] = []
    for lo, hi in sorted(spans):
        if out and lo - out[-1][1] < gap:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def _unique(items: list) -> list:
    return list({id(i): i for i in items}.values())
