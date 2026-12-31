"""
snapbend/flat/build.py
----------------------
From the curves of a recipe to its `FlatSheet`: the same reading as a drawing
(`detect_flat`), so both follow the same rules, and then what the recipe knows
and a drawing does not.
"""

from __future__ import annotations

import dataclasses
import math
from typing import Any, List, Sequence, Tuple

import topo

from ..model.bend_result import BendResult
from ..model.sheet import Sheet
from .detect import detect_flat
from .roles import BEND
from .sheet import FlatSheet

Point = Tuple[float, float]

_SAME = 1e-6    # mm — a bend line read back is the one that was drawn


def flat_from_segments(sheet: Sheet, outer: Sequence, bend_lines: Sequence[topo.primitives.LineSeg] = (),
                       bends: Sequence[BendResult] = (), **details: Any) -> FlatSheet:
    """
    `outer`: the topo primitives of the outline, head to tail. `bend_lines`: one
    each, `bends` what is known of it, in the same order. `details`:
    the other fields of `FlatSheet`. ValueError if it is not one part.
    """
    sheet.check_quantity()
    # the outer takes no role: it is the outermost contour, and an explicit role
    # would pass on to the inners added later
    doc = topo.load_segments(list(outer), source_path=sheet.label)
    if bend_lines:
        lines = topo.load_segments(list(bend_lines), role=BEND)
        doc = dataclasses.replace(doc, edges=[*doc.edges, *lines.edges])
    flat = detect_flat(doc, features="all", label=sheet.label, material=sheet.material,
                       thickness=sheet.thickness or None,      # 0 = the bare surface
                       grade=sheet.grade, quantity=sheet.quantity, calibration=sheet.calibration)
    if not flat.is_valid or len(flat.clusters) != 1:
        raise ValueError(f"'{sheet.label}' is not one valid part: " + " ".join(flat.errors))
    drawn = flat.bending_lines
    for segment, bend in zip(bend_lines, bends, strict=True):
        a, b = segment.endpoints()
        next(line for line in drawn
             if max(math.dist(line.start, a), math.dist(line.end, b)) <= _SAME
             or max(math.dist(line.start, b), math.dist(line.end, a)) <= _SAME).bend = bend
    return dataclasses.replace(flat, bends=list(bends), generated_outer=flat.clusters[0].outer, **details)


def flat_from_outline(outline: Sequence[Point], **sheet) -> FlatSheet:
    data = Sheet(**{"label": "flat_sheet", **sheet})
    if data.thickness is not None:
        data.known_thickness("FlatSheet")
    points = check_outline(outline)
    return flat_from_segments(data, topo.geometry.polygon(points), meta=outline_size(points))


def check_outline(outline: Sequence[Point]) -> List[Point]:
    """The corners as floats; ValueError if they enclose nothing."""
    points = [(float(x), float(y)) for x, y in outline]
    if len(points) < 3:
        raise ValueError("the outline needs at least 3 points.")
    if abs(signed_area(points)) < 1e-9:
        raise ValueError("the outline has no area.")
    return points


def signed_area(points: Sequence[Point]) -> float:
    """Positive counter-clockwise."""
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(points, [*points[1:], points[0]])) / 2.0


def outline_size(points: Sequence[Point]) -> dict:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return {"flat_length": max(xs) - min(xs), "flat_width": max(ys) - min(ys)}
