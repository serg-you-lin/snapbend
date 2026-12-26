"""
snapbend/core/panel.py
----------------------
`FlatSheet`, an outline with no bends, and `BentPanel`, the same outline with
walls folded up on its sides: box, tray, lid, octagon (MAP.md D104, D105).

The panel is a star: a convex base and, on each side, a wall that may end in a
lip folded inwards. Every bend is at 90°. The coordinates of the flat pattern
are those of the base, which does not move: a point of the base has the same
coordinates on the folded part.

Inside this module every side has its own frame, on the outer faces of the
folded part: `x` along the side from its first outer corner, `u` across it as
`develop_chain()` counts it, from the middle of the base outwards.
"""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass, field, replace
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..model.geometry import FlatGeometry
from ..rules.deduction import default_radius, external_to_centerline_flange
from .bend import Bend, BendResult, FlatFlange, develop_chain
from .relief import Point, Relief, ReliefCorner, ReliefCut, RoundRelief, along, dot, minus
from .sheet import Sheet

_EPS = 1e-9
_RIGHT = 90.0
_LIPS = ("mitre", "full", "short")


@dataclass(kw_only=True)
class FlatSheet(Sheet):
    """A sheet with no bends. `outline`: its corners in order, either way round."""
    outline: List[Point]
    label: str = "flat_sheet"

    def _check(self) -> None:
        if self.thickness <= 0:
            raise ValueError("thickness must be greater than zero.")
        if len(self.outline) < 3:
            raise ValueError("the outline needs at least 3 points.")
        if abs(_area(self.outline)) < _EPS:
            raise ValueError("the outline has no area.")

    def _meta(self, points: Sequence[Point]) -> Dict[str, Any]:
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        return {"thickness": self.thickness, "material": self.material,
                "flat_length": max(xs) - min(xs), "flat_width": max(ys) - min(ys),
                **self._order_meta()}

    def develop(self) -> FlatGeometry:
        self._check()
        points = [(float(x), float(y)) for x, y in self.outline]
        return FlatGeometry(entities=[{"type": "polygon", "points": points, "role": "outer"}],
                            label=self.label, meta=self._meta(points))


@dataclass(kw_only=True)
class PanelSide:
    """
    What is folded on one side of a `BentPanel`.

    flanges: [wall] or [wall, lip]; the lip folds inwards, parallel to the base
    bends:   one per flange, the first between base and wall; None: 90° each
    covers:  at both ends the wall runs over the thickness of its neighbours,
             which stop against it
    lip:     where two lips meet: "mitre" cuts both along the bisector, "short"
             stops this one before the other, "full" leaves it whole
    """
    flanges: List[float]
    bends: Optional[List[Bend]] = None
    covers: bool = False
    lip: str = "mitre"


@dataclass
class FlatSide:
    """
    A side of a `BentPanel` on the flat pattern.

    index:   of the side of the base it is on
    flanges: the wall, then the lip
    bends:   their bends
    origin, direction, outward: the frame of the side, see `point()`
    """
    index: int
    flanges: List[FlatFlange]
    bends: List[BendResult]
    origin: Point
    direction: Point
    outward: Point

    def point(self, *, x: float, distance: float, flange: int = 0,
              measured_from: str = "start") -> Point:
        """
        A point of the folded part on the flat pattern: `x` along the side
        from its first outer corner, `distance` from the outer face where
        `flange` starts (for a wall, its height from under the base), or from
        its end with `measured_from="end"`; see `FlatFlange.position()`.
        """
        u = self.flanges[flange].position(distance, measured_from)
        return along(along(self.origin, self.direction, x), self.outward, u)


@dataclass(kw_only=True)
class BentPanel(FlatSheet):
    """
    outline: the base, convex, its sides at centerline like the flanges of
             `BentProfile`. With the outside dimensions of a drawing use
             `from_external()` or `box()`.
    sides:   one per side of the base (side k goes from point k to the next),
             None where there is no wall; at least one wall
    gap:     between two walls that meet edge to edge, or two mitred lips
    short_margin: how far a shortened wall stops from the one that covers it,
             and a "short" lip from the other lip
    cover_margin: how far a wall that covers stops from the outer face of its
             neighbour; at 0 it is flush with it
    relief:  shape of the corner reliefs, None for a sharp corner

    `develop()` warns (UserWarning, and `flat.warnings`) when two walls or
    lips would be in the same place on the folded part.
    """
    sides: List[Optional[PanelSide]]
    gap: float = 0.0
    short_margin: float = 0.0
    cover_margin: float = 0.0
    relief: Optional[Relief] = field(default_factory=RoundRelief)
    label: str = "bent_panel"

    @classmethod
    def from_external(cls, *, outline: List[Point], sides: List[Optional[PanelSide]],
                      thickness: float, **options) -> "BentPanel":
        """The same panel from its outside dimensions: the base over the walls,
        the wall from under the base, the lip from outside the wall."""
        if len(sides) != len(outline):
            raise ValueError(f"{len(outline)} sides of the base, {len(sides)} given in `sides`.")
        half = math.copysign(thickness / 2.0, _area(outline))
        center = _offset(outline, [half if side else 0.0 for side in sides])
        return cls(outline=center, thickness=thickness, **options, sides=[
            side and replace(side, flanges=[
                external_to_centerline_flange(length, thickness, _RIGHT,
                                              _RIGHT if i < len(side.flanges) - 1 else None)
                for i, length in enumerate(side.flanges)])
            for side in sides])

    @classmethod
    def box(cls, *, length: float, width: float, height: float, thickness: float,
            lip: Optional[float] = None, **options) -> "BentPanel":
        """Four equal walls on a rectangular base, outside dimensions."""
        flanges = [height] if lip is None else [height, lip]
        return cls.from_external(
            outline=[(0.0, 0.0), (length, 0.0), (length, width), (0.0, width)],
            sides=[PanelSide(flanges=list(flanges)) for _ in range(4)],
            thickness=thickness, **options)

    # ------------------------------------------------------------------

    def develop(self) -> FlatGeometry:
        self._check()
        outline, sides = list(self.outline), list(self.sides)
        if len(sides) != len(outline):
            raise ValueError(f"{len(outline)} sides of the base, {len(sides)} given in `sides`.")
        if not any(sides):
            raise ValueError("no side has a wall: that is a FlatSheet.")
        for name in ("gap", "short_margin", "cover_margin"):
            value = getattr(self, name)
            if not (math.isfinite(value) and value >= 0):
                raise ValueError(f"{name} must be a finite number >= 0, got {value!r}.")
        if _area(outline) < 0:
            outline.reverse()
            sides = [sides[(len(sides) - 2 - k) % len(sides)] for k in range(len(sides))]
        for k, p in enumerate(outline):
            before, after = minus(p, outline[k - 1]), minus(outline[(k + 1) % len(outline)], p)
            turn = before[0] * after[1] - before[1] * after[0]
            if turn < 1e-6 * math.hypot(*before) * math.hypot(*after):
                raise ValueError(f"point {k}: the base must be convex, with no point along a side.")
        calibration = self._resolved_calibration()
        if calibration.data.get("metodo") == "inside_sum":
            raise ValueError("inside_sum has no outer faces, and the corners of a panel need them.")

        walls = self._walls(outline, sides, calibration)
        corners = [self._corner(walls[k - 1], walls[k], k) for k in range(len(walls))]
        ring: List[Any] = []
        bend_lines: List[Tuple[Point, Point]] = []
        for k, wall in enumerate(walls):
            here, after = corners[k], corners[(k + 1) % len(walls)]
            ring += here.tokens()
            if not wall.bent:
                continue
            _check_room(wall, here, after)
            ring += [wall.at(x, u) for x, u in wall.outline()]
            bend_lines.append((here.bend_b_start, after.bend_a_end))
            if wall.lip:
                u = wall.bends[1].position
                d = u - wall.lip.origin
                bend_lines.append((wall.at(wall.lip_start(d), u), wall.at(wall.length - wall.lip_end(d), u)))

        entities = _ring_entities(ring)
        points = [p for p in ring if isinstance(p, tuple)]
        entities += [{"type": "line", "start": a, "end": b, "role": "bending"} for a, b in bend_lines]
        found = _overlaps(walls, self.thickness)
        for text in found:
            warnings.warn(f"{self.label}: {text}", UserWarning, stacklevel=2)
        meta = self._meta(points)
        if found:
            meta["WARNING"] = "; ".join(found)
        bent = [w for w in walls if w.bent]
        return FlatGeometry(
            entities=entities, label=self.label, meta=meta, warnings=found,
            bends=[b for w in bent for b in w.bends],
            sides=[FlatSide(index=w.index, flanges=w.flanges, bends=w.bends,
                            origin=along(w.corner, w.outward, -w.reach),
                            direction=w.direction, outward=w.outward) for w in bent])

    def _walls(self, outline, sides, calibration) -> List["_Wall"]:
        t, n = self.thickness, len(outline)
        outer = _offset(outline, [-t / 2.0 if side else 0.0 for side in sides])
        middle = (sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n)
        walls = []
        for k, side in enumerate(sides):
            a, b = outer[k], outer[(k + 1) % n]
            length = math.dist(a, b)
            direction = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
            wall = _Wall(index=k, corner=a, direction=direction, length=length, side=side)
            walls.append(wall)
            if side is None:
                continue
            where = f"side {k}"
            if len(side.flanges) not in (1, 2):
                raise ValueError(f"{where}: a wall, or a wall and a lip; got {len(side.flanges)} flanges.")
            if side.lip not in _LIPS:
                raise ValueError(f"{where}: lip must be one of {_LIPS}, got {side.lip!r}.")
            bends = side.bends if side.bends is not None else [Bend(angle=_RIGHT) for _ in side.flanges]
            if any(abs(bend.angle - _RIGHT) > 1e-6 for bend in bends):
                raise ValueError(f"{where}: only bends at 90° for now.")
            wall.reach = dot(minus(a, middle), wall.outward)
            try:
                wall.bends, flanges = develop_chain(
                    [wall.reach - t / 2.0, *side.flanges], bends,
                    thickness=t, calibration=calibration, material=self.material)
            except ValueError as exc:
                raise ValueError(f"{where} (flange 0 is the base): {exc}") from exc
            wall.flanges = flanges[1:]
        return walls

    def _corner(self, a: "_Wall", b: "_Wall", k: int) -> "_Corner":
        """The corner between wall `a`, that ends there, and wall `b`; sets how
        far from it their walls and lips stop."""
        where, t = f"corner {k}", self.thickness
        back = (-a.direction[0], -a.direction[1])
        angle = math.acos(max(-1.0, min(1.0, dot(back, b.direction))))
        if not (a.bent and b.bent):
            point = b.corner
            return _Corner(point, point, [],
                           _meet(a.at(0.0, a.fold), a.direction, point, b.direction) if a.bent else point,
                           _meet(b.at(0.0, b.fold), b.direction, point, a.direction) if b.bent else point)

        slack = self.gap / (2.0 * math.sin(angle / 2.0))
        inner = t / math.tan(angle / 2.0) + slack
        if a.side.covers and b.side.covers:
            raise ValueError(f"{where}: both walls cover, only one can.")
        if a.side.covers or b.side.covers:
            if abs(math.degrees(angle) - _RIGHT) > 1e-6:
                raise ValueError(f"{where}: a wall can cover its neighbour only at 90°.")
            a.end = self.cover_margin if a.side.covers else t + self.short_margin
            b.start = self.cover_margin if b.side.covers else t + self.short_margin
        else:
            a.end = b.start = inner
        a.lip_end = _lip_limit(a, b, angle, max(a.end, inner), t, self.short_margin, slack)
        b.lip_start = _lip_limit(b, a, angle, max(b.start, inner), t, self.short_margin, slack)

        foot_a, foot_b = a.at(a.length - a.end, a.fold), b.at(b.start, b.fold)
        crossing = _meet(foot_a, a.direction, foot_b, b.direction)
        if self.relief is None:
            sharp = _meet(foot_a, a.outward, foot_b, b.outward)
            if all(dot(minus(sharp, foot), w.outward) <= _EPS for foot, w in ((foot_a, a), (foot_b, b))):
                return _Corner(sharp, sharp, [], foot_a, foot_b)
            path = [{"type": "line", "start": foot_a, "end": crossing},
                    {"type": "line", "start": crossing, "end": foot_b}]
            return _Corner(foot_a, foot_b, path, foot_a, foot_b)
        try:
            return _Corner.of(self.relief.cut(ReliefCorner(
                crossing=crossing, foot_a=foot_a, foot_b=foot_b, out_a=a.outward, out_b=b.outward,
                bend_a=back, bend_b=b.direction, zone=max(a.zone(t), b.zone(t)), thickness=t)))
        except ValueError as exc:
            raise ValueError(f"{where}: {exc}") from exc


# ---------------------------------------------------------------------------
# One side of the base
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class _LipLimit:
    """How far from the corner a lip stops, at each depth from the outer face:
    `least`, or `base + slope * depth` where that is more."""
    least: float = 0.0
    base: float = 0.0
    slope: float = 0.0

    def __call__(self, depth: float) -> float:
        return max(self.least, self.base + self.slope * depth)

    @property
    def turn(self) -> Optional[float]:
        """The depth where one takes over from the other."""
        return (self.least - self.base) / self.slope if abs(self.slope) > _EPS else None


@dataclass
class _Wall:
    """`start`, `end`: how far from its two outer corners the wall stops; the
    same for the lip, as functions of the depth from the outer face."""
    index: int
    corner: Point
    direction: Point
    length: float
    side: Optional[PanelSide]
    reach: float = 0.0           # u of the outer face
    flanges: List[FlatFlange] = field(default_factory=list)
    bends: List[BendResult] = field(default_factory=list)
    start: float = 0.0
    end: float = 0.0
    lip_start: _LipLimit = _LipLimit()
    lip_end: _LipLimit = _LipLimit()

    @property
    def bent(self) -> bool:
        return self.side is not None

    @property
    def outward(self) -> Point:
        return self.direction[1], -self.direction[0]

    @property
    def fold(self) -> float:
        """u of the bend line between base and wall."""
        return self.bends[0].position

    @property
    def lip(self) -> Optional[FlatFlange]:
        return self.flanges[1] if len(self.flanges) == 2 else None

    def at(self, x: float, u: float) -> Point:
        return along(along(self.corner, self.direction, x), self.outward, u - self.reach)

    def zone(self, thickness: float) -> float:
        """How far from the bend line the base starts to bend."""
        radius = self.bends[0].radius or default_radius(thickness)
        return max(radius + thickness - (self.reach - self.fold), thickness / 2.0)

    def lip_depths(self, first: float) -> List[float]:
        """Depths from `first` to the edge of the lip, with those where one of
        its two ends changes direction."""
        last = self.lip.external
        turns = [limit.turn for limit in (self.lip_start, self.lip_end)
                 if limit.turn is not None and first + _EPS < limit.turn < last - _EPS]
        return sorted({first, *turns, last})

    def outline(self) -> List[Tuple[float, float]]:
        """(x, u) of the free edges, from the start of the wall to its end."""
        if self.lip is None:
            top = self.flanges[0].end
            return [(self.start, top), (self.length - self.end, top)]
        fold, origin = self.bends[1].position, self.lip.origin
        depths = self.lip_depths(fold - origin)
        self._check_lip(depths)
        return ([(self.start, fold)] + [(self.lip_start(d), d + origin) for d in depths]
                + [(self.length - self.lip_end(d), d + origin) for d in reversed(depths)]
                + [(self.length - self.end, fold)])

    def _check_lip(self, depths: List[float]) -> None:
        if any(self.lip_start(d) >= self.length - self.lip_end(d) - _EPS for d in depths):
            raise ValueError(f"side {self.index}: the lip is too deep, its two ends meet before its edge.")

    def solids(self, thickness: float) -> List[Tuple[str, List[Point], float, float]]:
        """The folded wall and lip: name, plan (counter-clockwise), from which
        height to which; outer dimensions, bends taken as sharp."""
        def plan(x: float, depth: float) -> Point:
            return along(along(self.corner, self.direction, x), self.outward, -depth)
        height, right = self.flanges[0].external, self.length - self.end
        out = [("wall", [plan(self.start, 0.0), plan(right, 0.0), plan(right, thickness),
                         plan(self.start, thickness)], 0.0, height)]
        if self.lip:
            depths = self.lip_depths(0.0)
            out.append(("lip", [plan(self.lip_start(d), d) for d in reversed(depths)]
                        + [plan(self.length - self.lip_end(d), d) for d in depths],
                        height - thickness, height))
        return out


def _lip_limit(wall: _Wall, other: _Wall, angle: float, least: float,
               thickness: float, short_margin: float, slack: float) -> _LipLimit:
    """
    Where the lip of `wall` stops at its corner with `other`: never nearer than
    `least`, and beyond the bisector (mitre), or `other`'s lip (short), or
    `other`'s wall.
    """
    if wall.lip is None:
        return _LipLimit()
    if other.lip is not None and wall.side.lip == "mitre":
        slope, base = 1.0 / math.tan(angle / 2.0), slack
    else:
        # the points at distance `clear` from the outer face of `other`
        short = other.lip is not None and wall.side.lip == "short"
        clear = other.lip.external + short_margin if short else thickness + slack * math.sin(angle)
        slope, base = math.cos(angle) / math.sin(angle), clear / math.sin(angle)
    return _LipLimit(least, base, slope)


# ---------------------------------------------------------------------------
# Corners and outline
# ---------------------------------------------------------------------------

@dataclass
class _Corner:
    start: Point
    end: Point
    entities: List[Dict[str, Any]]
    bend_a_end: Point
    bend_b_start: Point

    @classmethod
    def of(cls, cut: ReliefCut) -> "_Corner":
        return cls(cut.start, cut.end, cut.entities, cut.bend_a_end, cut.bend_b_start)

    def tokens(self) -> List[Any]:
        """Points, and between two of them the curve that joins them, if any."""
        out: List[Any] = [self.start]
        for i, entity in enumerate(self.entities):
            if entity["type"] != "line":
                out.append(entity)
            out.append(entity["end"] if entity["type"] == "line" and i < len(self.entities) - 1 else self.end)
        return out


def _check_room(wall: _Wall, here: _Corner, after: _Corner) -> None:
    """The two corners leave some wall between them, and the reliefs stop
    before the end of the wall, or its second bend."""
    left = dot(minus(after.bend_a_end, here.bend_b_start), wall.direction)
    if left <= _EPS or wall.start >= wall.length - wall.end - _EPS:
        raise ValueError(f"side {wall.index}: too short, nothing is left between its two corners.")
    top = wall.bends[1].position if wall.lip else wall.flanges[0].end
    for p in (here.end, after.start):
        if dot(minus(p, wall.corner), wall.outward) + wall.reach >= top - _EPS:
            raise ValueError(f"side {wall.index}: the corner relief takes the whole height of the wall.")


def _ring_entities(ring: List[Any]) -> List[Dict[str, Any]]:
    """The outer, from points and curves in order; a polygon if it has no curve."""
    clean: List[Any] = []
    for token in ring:
        if not (isinstance(token, tuple) and clean and isinstance(clean[-1], tuple)
                and math.dist(token, clean[-1]) < 1e-9):
            clean.append(token)
    if isinstance(clean[0], tuple) and isinstance(clean[-1], tuple) and math.dist(clean[0], clean[-1]) < 1e-9:
        clean.pop()

    def straight(k: int) -> bool:
        a, p, b = clean[k - 1], clean[k], clean[(k + 1) % len(clean)]
        if not all(isinstance(q, tuple) for q in (a, p, b)):
            return False
        cross = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])
        return abs(cross) < 1e-9 * math.dist(a, p) * math.dist(p, b) and dot(minus(p, a), minus(b, p)) > 0

    clean = [token for k, token in enumerate(clean) if not straight(k)]
    if all(isinstance(token, tuple) for token in clean):
        return [{"type": "polygon", "points": clean, "role": "outer"}]
    out = []
    for k, token in enumerate(clean):
        following = clean[(k + 1) % len(clean)]
        if not isinstance(token, tuple):
            out.append({**token, "role": "outer"})
        elif isinstance(following, tuple):
            out.append({"type": "line", "start": token, "end": following, "role": "outer"})
    return out


# ---------------------------------------------------------------------------
# The folded part
# ---------------------------------------------------------------------------

def _overlaps(walls: List[_Wall], thickness: float) -> List[str]:
    """Walls and lips of different sides that share some space once folded."""
    solids = [(w.index, *solid) for w in walls if w.bent for solid in w.solids(thickness)]
    found = []
    for i, (side_a, name_a, plan_a, low_a, high_a) in enumerate(solids):
        for side_b, name_b, plan_b, low_b, high_b in solids[i + 1:]:
            if side_a == side_b or min(high_a, high_b) - max(low_a, low_b) <= 1e-6:
                continue
            area = _shared_area(plan_a, plan_b)
            if area > 1e-6:
                found.append(f"{name_a} of side {side_a} and {name_b} of side {side_b} "
                             f"overlap once folded ({area:.1f} mm2 seen from above)")
    return found


def _shared_area(a: List[Point], b: List[Point]) -> float:
    """Area common to two convex, counter-clockwise polygons."""
    piece = list(a)
    for p, q in zip(b, b[1:] + b[:1]):
        edge = minus(q, p)
        size = math.hypot(*edge)
        if size < _EPS:
            continue
        inside = [(edge[0] * (r[1] - p[1]) - edge[1] * (r[0] - p[0])) / size for r in piece]
        kept: List[Point] = []
        for k, r in enumerate(piece):
            before = k - 1
            if (inside[before] > 0) != (inside[k] > 0):
                share = inside[before] / (inside[before] - inside[k])
                kept.append(along(piece[before], minus(r, piece[before]), share))
            if inside[k] > 0:
                kept.append(r)
        piece = kept
        if len(piece) < 3:
            return 0.0
    return abs(_area(piece))


# ---------------------------------------------------------------------------
# Plane geometry
# ---------------------------------------------------------------------------

def _area(points: Sequence[Point]) -> float:
    """Signed: positive counter-clockwise."""
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(points, [*points[1:], points[0]])) / 2.0


def _meet(p: Point, d: Point, q: Point, e: Point) -> Point:
    """Where the line through `p` along `d` meets the one through `q` along `e`."""
    cross = d[0] * e[1] - d[1] * e[0]
    return along(p, d, ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / cross)


def _offset(points: Sequence[Point], distances: Sequence[float]) -> List[Point]:
    """Each side moved to its left by its own distance."""
    n, lines = len(points), []
    for k, distance in enumerate(distances):
        a, b = points[k], points[(k + 1) % n]
        size = math.dist(a, b)
        if size < _EPS:
            raise ValueError(f"the outline has two equal points in a row, at {k}.")
        d = ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
        lines.append((along(a, (-d[1], d[0]), distance), d))
    for k in range(n):
        d, e = lines[k - 1][1], lines[k][1]
        if abs(d[0] * e[1] - d[1] * e[0]) < 1e-6:
            raise ValueError(f"point {k} of the outline is on a straight side.")
    return [_meet(*lines[k - 1], *lines[k]) for k in range(n)]
