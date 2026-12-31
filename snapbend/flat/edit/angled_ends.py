"""
snapbend/flat/edit/angled_ends.py
---------------------------------
Openings where a bend line meets the outline at an angle (MAP.md D118): a flange
cut at 45° to be welded to the next one, as in a frame. Beside the bend the side
runs over the die without sheet in front of it, and a bulge comes out that has to
be ground off. Never cut on their own: only when the caller gives a `BendOpening`.
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple, Union

import topo
from shapely.geometry import LineString
from shapely.geometry import Point as Point2D

from ...rules.deduction import Calibration
from ..model import BendingLine
from ..reliefs import bend_ends, ring, samples
from ..topo_gaps import near
from .bend_openings import BendOpening, cut_bends, load_calibration
from .common import check_positive, replace_contours, voids

Point = Tuple[float, float]

_STRAIGHT = 0.5     # degrees — an outline this near to 180° goes straight across the bend
_SHORT = 0.05       # mm — an opening shorter than this is noise of the drawing
_PARALLEL = math.sin(math.radians(5.0))   # an edge this near to the bend's direction runs along it
_BEYOND = 1.0       # mm — how far outside the part the cut starts
_NOISE = 1e-6       # mm, mm²


@dataclass(frozen=True)
class AngledEnd:
    """
    An end of a bend where the outline does not go straight across.

    at:      where the bend line meets the outline
    angle:   of the material there, in degrees, between the two sides of the
             outline up to the edges of the die; 180 = straight across
    length:  from `at` along the bend to `end`, the innermost point of the
             outline over the die, projected on the bend line
    """
    cluster: topo.Cluster
    bend: BendingLine
    at: Point
    angle: float
    length: float
    end: Point
    # the outline over the die, (inwards along the bend, off the bend), both sides
    outline: Tuple[Tuple[Point, ...], Tuple[Point, ...]] = dataclasses.field(repr=False)


def find_angled_ends(result: topo.Result, *, thickness: float,
                     calibration: Union[Calibration, str] = "default",
                     v_opening: Optional[float] = None) -> List[AngledEnd]:
    """
    Every end of a bend where the angle of the outline is not 180° and a side
    comes inwards over the die, half its opening on each side of the bend line.
    `v_opening=None`: the die of the calibration for the thickness; the default
    one knows none, and without a die the answer is empty. The bends must have
    been read (`features="all"`). Changes nothing.

    Not listed: an end where both sides go outwards (a corner of a box): nothing
    to open. Raises ValueError on a measure that is not a finite number > 0.
    """
    check_positive("find_angled_ends", "thickness", thickness)
    if v_opening is None:
        v_opening = load_calibration(calibration).v_opening_for_thickness(thickness)
        if v_opening is None:
            return []
    check_positive("find_angled_ends", "v_opening", v_opening)
    found = []
    for cluster in result.clusters:
        segments, _ = ring(cluster)
        for bend, out, at, index in _outer_ends(cluster, segments):
            sides = tuple(_clipped(_walk(segments, index, at, out, step), v_opening / 2.0)
                          for step in (1, -1))
            if any(len(side) < 2 for side in sides):
                continue
            length = max(u for side in sides for u, _ in side)
            angle = _angle(sides)
            if length <= _SHORT or abs(angle - 180.0) <= _STRAIGHT:
                continue
            found.append(AngledEnd(cluster, bend, at, angle, length, _along(at, out, -length), sides))
    return found


def open_angled_ends(result: topo.Result, opening: Optional[BendOpening] = None, *, thickness: float,
                     calibration: Union[Calibration, str] = "default", v_opening: Optional[float] = None,
                     at: Optional[Sequence[AngledEnd]] = None) -> topo.Result:
    """
    `opening` cut from the outline along the bend at every end of
    `find_angled_ends()`, or only at those in `at` (some of its answer on this
    same `result`, for example by `angle`). With `opening=None`, the default,
    nothing is cut: each one gives a warning only.

    The straight sides end at `AngledEnd.end` (plus the overhang), the round end
    of a stadium comes after. The bend line is cut there, its dashes dropped.

    Mutates `result` (`cluster.outer`, `bending_lines`, `warnings`) and returns
    it. Warnings: `bend-end-angled` (nothing was asked for),
    `bend-opening-skipped` (another cut in the way, or the part would come
    apart), `die-unknown` (an opening asked for without a die: nothing is cut).
    Raises ValueError, with `result` untouched, on a measure not valid.
    """
    ends = find_angled_ends(result, thickness=thickness, calibration=calibration, v_opening=v_opening)
    if at is not None:
        ends = list(at)
    elif opening is not None and v_opening is None and \
            load_calibration(calibration).v_opening_for_thickness(thickness) is None:
        result.warnings.append(topo.Diagnostic(
            "die-unknown", "no opening at the ends of the bends: pass v_opening, or a calibration with its dies"))
    if opening is None:
        result.warnings.extend(topo.Diagnostic(
            "bend-end-angled", f"the outline makes {e.angle:.1f}° at the end of a bend, "
            f"{e.length:.2f} mm of it over the die", points=[e.at, e.end]) for e in ends)
        return result
    width = load_calibration(calibration).opening_width(thickness) if opening.width is None else opening.width
    for end in ends:
        region = _region(end, opening, width)
        try:
            outer = _outer_without(end.cluster, region)
        except ValueError as error:
            result.warnings.append(topo.Diagnostic(
                "bend-opening-skipped", f"no opening at the end of the bend: {error}",
                points=[end.at, end.end]))
            continue
        cut_bends(end.cluster, region)
        replace_contours(end.cluster, {id(end.cluster.outer): outer})
    return result


def _outer_ends(cluster: topo.Cluster, segments: list) -> List[tuple]:
    """(bend, out, at, edge) for each end on the outline. Of the strokes of one bend
    that all reach the same point only the nearest ends there."""
    best = {}
    for bend in cluster.features("bending_lines"):
        for end in bend_ends(bend, segments):
            missing = min(math.dist(end.at, bend.start), math.dist(end.at, bend.end))
            key = next((k for k in best if math.dist(k[0], end.at) <= _SHORT
                        and k[1][0] * end.out[0] + k[1][1] * end.out[1] > 1.0 - 1e-4), (end.at, end.out))
            if key not in best or missing < best[key][0]:
                best[key] = (missing, (bend, end.out, end.at, end.index))
    return [found for _, found in best.values()]


def _walk(segments: list, index: int, at: Point, out: Point, step: int) -> List[Point]:
    """The outline from `at`, forwards (`step` 1) or backwards, as points
    (inwards along the bend, off the bend), once around."""
    points = []
    for k in range(len(segments) + 1):
        piece = samples(segments[(index + step * k) % len(segments)])[::step]
        if k == 0:      # from `at` on: what is farther along the edge
            done = _nearest(piece, at)
            piece = piece[done + 1:]
        points += piece
    local = [(0.0, 0.0)]
    for x, y in points:
        dx, dy = x - at[0], y - at[1]
        p = (-(dx * out[0] + dy * out[1]), dy * out[0] - dx * out[1])
        if math.dist(p, local[-1]) > _SHORT / 10.0:
            local.append(p)
    return local


def _nearest(piece: List[Point], at: Point) -> int:
    """The stretch of the polyline `piece` that `at` lies on."""
    def off(k):
        a, b = piece[k], piece[k + 1]
        return math.dist(a, at) + math.dist(at, b) - math.dist(a, b)
    return min(range(len(piece) - 1), key=off)


def _clipped(walk: List[Point], half: float) -> Tuple[Point, ...]:
    """`walk` up to where it is `half` off the bend, or to an edge that runs along
    the bend before that (a flange shorter than the die)."""
    out = [walk[0]]
    for a, b in zip(walk, walk[1:]):
        if len(out) > 1 and abs(b[1] - a[1]) <= _PARALLEL * math.dist(a, b):
            break
        if abs(b[1]) >= half:
            edge = math.copysign(half, b[1])
            k = (edge - a[1]) / (b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * k, edge))
            break
        out.append(b)
    if len(out) == 2 and abs(out[1][1]) <= _PARALLEL * math.dist(*out) and out[1][0] > 0:
        return tuple(out[:1])       # it goes back along the bend itself: a slit, no side to open
    return tuple(out)


def _angle(sides) -> float:
    """The angle of the material between the two sides, the outline counter-clockwise."""
    (fu, fv), (bu, bv) = sides[0][-1], sides[1][-1]
    # (inwards, off the bend) is a mirrored pair of axes: angles turn the other way
    return math.degrees(math.atan2(fv, fu) - math.atan2(bv, bu)) % 360.0


def _along(p: Point, direction: Point, by: float) -> Point:
    return p[0] + direction[0] * by, p[1] + direction[1] * by


def _region(end: AngledEnd, opening: BendOpening, width: float) -> list:
    """The closed ring to take away, from outside the part to the end of the opening."""
    half, length = width / 2.0, end.length + opening.overhang
    start = min(u for side in end.outline for u, _ in _clipped(list(side), half)) - _BEYOND
    ux, uy = (end.end[0] - end.at[0]) / end.length, (end.end[1] - end.at[1]) / end.length

    def at(u, v):
        return end.at[0] + ux * u - uy * v, end.at[1] + uy * u + ux * v

    line, corners = topo.primitives.LineSeg, [at(start, -half), at(length, -half), at(length, half), at(start, half)]
    if opening.shape == "stadium":
        turn = math.atan2(uy, ux)
        tip = topo.primitives.CircleSeg(center=at(length, 0.0), radius=half, ccw=True,
                                        start_angle=turn - math.pi / 2, end_angle=turn + math.pi / 2)
    else:
        tip = line(start=corners[1], end=corners[2])
    return [line(start=corners[0], end=corners[1]), tip,
            line(start=corners[2], end=corners[3]), line(start=corners[3], end=corners[0])]


def _outer_without(cluster: topo.Cluster, region: list):
    """A copy of the outer less `region`; ValueError if it is not a clean notch."""
    cut = topo.model.ClosedCurve(role="inner", segments=region)
    shape = topo.to_shapely(cut)
    taken = topo.to_shapely(cluster.outer).intersection(shape)
    if taken.area <= _NOISE:
        raise ValueError("it is already open.")
    if any(part.area > _NOISE for part in list(getattr(taken, "geoms", []))[1:]):
        raise ValueError("it would cut another side of the part.")
    if any(topo.to_shapely(v).intersects(shape) or near(v, cut) is not None for v in voids(cluster)):
        raise ValueError("another cut is in the way.")
    rings = topo.geometry.contour_minus(cluster.outer.segments, region)
    if len(rings) != 1:
        raise ValueError("the part would come apart.")
    styles = list(cluster.outer.styles or [])
    if len(styles) == len(cluster.outer.segments) and any(s is not None for s in styles):
        styles = [_style_of(s, cluster.outer.segments, styles) for s in rings[0]]
    else:
        styles = []
    return dataclasses.replace(cluster.outer, segments=rings[0], styles=styles)


def _style_of(segment, old: list, styles: list):
    """The style of the edge `segment` is a piece of; a new edge takes that of the nearest."""
    middle = Point2D(segment.point_at(sum(segment.t_range) / 2.0))
    return styles[min(range(len(old)), key=lambda k: LineString(samples(old[k])).distance(middle))]
