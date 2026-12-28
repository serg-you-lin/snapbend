"""
snapbend/core/relief.py
-----------------------
Corner reliefs of a `BentPanel` (MAP.md D105): the cut where two bend lines
meet, so that neither wall is held by the bend of the other. `Relief` is the
abstract shape; round, square and oblong are its three forms. Pure math.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

Point = Tuple[float, float]
_EPS = 1e-9


def along(p: Point, direction: Point, distance: float) -> Point:
    return p[0] + direction[0] * distance, p[1] + direction[1] * distance


def dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1]


def minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


@dataclass(frozen=True)
class ReliefCorner:
    """
    A corner of the base between two walls, on the flat; `a` is the wall that
    ends there and `b` the one that starts, going counter-clockwise.

    crossing:       where the two bend lines meet
    foot_a, foot_b: where the end edge of each wall meets its bend line
    out_a, out_b:   unit vectors, along those edges and away from the base
    bend_a, bend_b: unit vectors, along the bend lines and away from the corner
    zone:           how far the bent metal reaches on each side of a bend line
    thickness:      of the sheet
    On a flat that was read (MAP.md D113) the last two may be None, not known: a
    relief that needs one to compute its size raises ValueError.
    """
    crossing: Point
    foot_a: Point
    foot_b: Point
    out_a: Point
    out_b: Point
    bend_a: Point
    bend_b: Point
    zone: Optional[float]
    thickness: Optional[float]

    def known(self, name: str, size: str) -> float:
        """`zone` or `thickness`, which `size` is computed from."""
        value = getattr(self, name)
        if value is None:
            raise ValueError(f"the {name} is not known here: give the {size} of the relief.")
        return value

    @property
    def outward(self) -> Point:
        """The bisector, away from the base."""
        x, y = self.bend_a[0] + self.bend_b[0], self.bend_a[1] + self.bend_b[1]
        size = math.hypot(x, y)
        return -x / size, -y / size

    @property
    def half_angle(self) -> float:
        """Half the angle of the base at this corner, radians."""
        return math.acos(max(-1.0, min(1.0, dot(self.bend_a, self.bend_b)))) / 2.0


@dataclass(frozen=True)
class ReliefCut:
    """
    start, end:         where the cut leaves the edge of wall `a` and meets that of `b`
    entities:           the cut from `start` to `end` (schema of `FlatGeometry.entities`)
    bend_a_end, bend_b_start: where the two bend lines now stop
    """
    start: Point
    end: Point
    entities: List[Dict[str, Any]]
    bend_a_end: Point
    bend_b_start: Point


class Relief(ABC):
    """
    The shape of a corner relief. A new shape says three things about itself:
    whether a point is in it, where a ray from inside leaves it, and its border
    on the side of the base. Sizes left at None are computed from the bend.
    """

    @abstractmethod
    def contains(self, corner: ReliefCorner, p: Point) -> bool: ...

    @abstractmethod
    def _exit(self, corner: ReliefCorner, p: Point, direction: Point) -> Point: ...

    @abstractmethod
    def _border(self, corner: ReliefCorner, start: Point, end: Point) -> List[Dict[str, Any]]: ...

    def cut(self, corner: ReliefCorner) -> ReliefCut:
        """Raises ValueError if the size given does not free both walls."""
        if not (self.contains(corner, corner.foot_a) and self.contains(corner, corner.foot_b)):
            raise ValueError(
                f"{self} is too small: it does not reach the end of both walls on their bend lines.")
        start = self._exit(corner, corner.foot_a, corner.out_a)
        end = self._exit(corner, corner.foot_b, corner.out_b)
        return ReliefCut(
            start=start, end=end, entities=self._border(corner, start, end),
            bend_a_end=self._exit(corner, corner.crossing, corner.bend_a),
            bend_b_start=self._exit(corner, corner.crossing, corner.bend_b))


def _check_sizes(**sizes: Optional[float]) -> None:
    for name, value in sizes.items():
        if value is not None and not (math.isfinite(value) and value > 0):
            raise ValueError(f"{name} must be a positive number, got {value!r}.")


@dataclass(frozen=True, kw_only=True)
class RoundRelief(Relief):
    """A disc on the crossing of the bend lines. `diameter=None`: as wide as the
    bend, or more if the walls ask for it."""
    diameter: Optional[float] = None

    def __post_init__(self):
        _check_sizes(diameter=self.diameter)

    def _radius(self, corner: ReliefCorner) -> float:
        if self.diameter is not None:
            return self.diameter / 2.0
        return max(corner.known("zone", "diameter"), math.dist(corner.crossing, corner.foot_a),
                   math.dist(corner.crossing, corner.foot_b))

    def contains(self, corner, p):
        return math.dist(p, corner.crossing) <= self._radius(corner) + _EPS

    def _exit(self, corner, p, direction):
        from_center = minus(p, corner.crossing)
        b = dot(from_center, direction)
        c = dot(from_center, from_center) - self._radius(corner) ** 2
        return along(p, direction, -b + math.sqrt(max(b * b - c, 0.0)))

    def _border(self, corner, start, end):
        def angle(p: Point) -> float:
            return math.degrees(math.atan2(p[1] - corner.crossing[1], p[0] - corner.crossing[0]))
        first = angle(start)
        # clockwise: the material stays on the left of the outline
        return [{"type": "arc", "center": corner.crossing, "radius": self._radius(corner),
                 "start_angle": first, "end_angle": first - (first - angle(end)) % 360.0, "ccw": False}]


@dataclass(frozen=True, kw_only=True)
class SquareRelief(Relief):
    """A square on the crossing, sides parallel to the bend lines (a rhombus where
    they are not at 90°). `side=None`: as wide as the bend, or more if the
    walls ask for it."""
    side: Optional[float] = None

    def __post_init__(self):
        _check_sizes(side=self.side)

    @staticmethod
    def _offsets(corner: ReliefCorner, v: Point) -> Point:
        """How far the vector `v` goes across bend line a and bend line b,
        positive away from the base."""
        ax, ay = corner.bend_a
        bx, by = corner.bend_b
        return -(v[0] * ay - v[1] * ax), v[0] * by - v[1] * bx

    def _half(self, corner: ReliefCorner) -> float:
        if self.side is not None:
            return self.side / 2.0
        feet = (self._offsets(corner, minus(p, corner.crossing)) for p in (corner.foot_a, corner.foot_b))
        return max(corner.known("zone", "side"), *(abs(d) for foot in feet for d in foot))

    def contains(self, corner, p):
        half = self._half(corner)
        return all(abs(d) <= half + _EPS for d in self._offsets(corner, minus(p, corner.crossing)))

    def _exit(self, corner, p, direction):
        half = self._half(corner)
        steps = [(math.copysign(half, rate) - at) / rate
                 for at, rate in zip(self._offsets(corner, minus(p, corner.crossing)),
                                     self._offsets(corner, direction)) if abs(rate) > _EPS]
        return along(p, direction, max(min(steps), 0.0))

    def _border(self, corner, start, end):
        half = self._half(corner)
        sine = math.sin(2.0 * corner.half_angle)

        def vertex(across_a: float, across_b: float) -> Point:
            return along(along(corner.crossing, corner.bend_a, -across_b * half / sine),
                         corner.bend_b, -across_a * half / sine)
        points = [start, vertex(1, -1), vertex(-1, -1), vertex(-1, 1), end]
        # an edge that leaves the square from its inner side skips that vertex
        if abs(self._offsets(corner, minus(start, corner.crossing))[1] + half) < 1e-6:
            del points[1]
        if abs(self._offsets(corner, minus(end, corner.crossing))[0] + half) < 1e-6:
            del points[-2]
        return [{"type": "line", "start": p, "end": q} for p, q in zip(points, points[1:])]


@dataclass(frozen=True, kw_only=True)
class OblongRelief(Relief):
    """
    A parabola on the bisector: tip in the base, open towards the corner. It
    frees the bends taking away less metal than a disc, so there is less to
    fill with the weld.

    depth: from the crossing of the bend lines to the tip. None: to where both
           bends end.
    width: at the crossing. None: the thickness, or more if the walls ask for it.
    """
    width: Optional[float] = None
    depth: Optional[float] = None

    def __post_init__(self):
        _check_sizes(width=self.width, depth=self.depth)

    def _depth(self, corner: ReliefCorner) -> float:
        if self.depth is not None:
            return self.depth
        return corner.known("zone", "depth") / math.sin(corner.half_angle)

    def _local(self, corner: ReliefCorner, v: Point) -> Point:
        """(along the axis, across it)."""
        u = corner.outward
        return dot(v, u), u[0] * v[1] - u[1] * v[0]

    def _from_tip(self, corner: ReliefCorner, p: Point) -> Point:
        s, w = self._local(corner, minus(p, corner.crossing))
        return s + self._depth(corner), w

    def _opening(self, corner: ReliefCorner) -> float:
        """The `c` of across² = c · along."""
        depth = self._depth(corner)
        if self.width is not None:
            return (self.width / 2.0) ** 2 / depth
        opening = (corner.known("thickness", "width") / 2.0) ** 2 / depth
        for foot in (corner.foot_a, corner.foot_b):
            s, w = self._from_tip(corner, foot)
            if s > _EPS:
                opening = max(opening, w * w / s)
        return opening

    def contains(self, corner, p):
        s, w = self._from_tip(corner, p)
        return s > _EPS and w * w <= self._opening(corner) * s + _EPS

    def _exit(self, corner, p, direction):
        # (w + k·dw)² = c·(s + k·ds), the root ahead of an inside point
        c = self._opening(corner)
        s, w = self._from_tip(corner, p)
        ds, dw = self._local(corner, direction)
        half_b, free = w * dw - c * ds / 2.0, min(w * w - c * s, 0.0)
        return along(p, direction, (-half_b + math.sqrt(half_b ** 2 - dw * dw * free)) / (dw * dw))

    def _border(self, corner, start, end):
        # across² = c · along: the focus is c / 4 from the tip, the parameter is `across`
        tip = along(corner.crossing, corner.outward, -self._depth(corner))
        return [{"type": "parabola", "vertex": tip,
                 "focus": along(tip, corner.outward, self._opening(corner) / 4.0),
                 "start_param": self._from_tip(corner, start)[1],
                 "end_param": self._from_tip(corner, end)[1]}]
