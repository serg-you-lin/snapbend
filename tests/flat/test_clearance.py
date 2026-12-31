"""
tests/flat/test_clearance.py

`widen_gaps(result, min_gap)` (MAP.md D92, D110): the gaps under `min_gap` are
widened by deforming the free-form curves (same knots, same control-point
count), two curves half each. The outer, holes, slots and windows never move,
and a curve with no room stays as drawn. Panels built like smoother's test
panels: a cubic spline with 4 aligned control points is straight there, so the
widths are known exactly.
"""
import math
import unittest

import topo
from snapbend.flat import FlatSheet, detect_flat, widen_gaps

fg = topo.geometry
BSpline = topo.primitives.BSplineSeg


def _closed_clamped(ring: list, start: int) -> BSpline:
    """Closed clamped cubic spline on the polygon `ring` (first point not repeated)."""
    P = ring[start:] + ring[:start]
    P = P + [P[0]]
    n = len(P)
    knots = [0.0] * 4 + [float(i) for i in range(1, n - 3)] + [float(n - 3)] * 4
    return BSpline(3, P, knots)


def _hourglass(cx: float, cy: float, w: float, T: float) -> BSpline:
    """Straight neck `w` wide inside one curve, a round lobe on each side.
    The left lobe ends in a sharp tip (triple control point), as in smoother's panel."""
    a, h, H = 1.5, w / 2, 1.5 * T + 1
    ring = [
        (0, -h), (a / 3, -h), (2 * a / 3, -h), (a, -h),
        (a + 2, -H), (a + 8, -H), (a + 10, 0), (a + 8, H), (a + 2, H),
        (a, h), (2 * a / 3, h), (a / 3, h), (0, h), (-a / 3, h), (-2 * a / 3, h), (-a, h),
        (-a - 2, H), (-a - 12, 0), (-a - 12, 0), (-a - 12, 0), (-a - 2, -H),
        (-a, -h), (-2 * a / 3, -h), (-a / 3, -h),
    ]
    return _closed_clamped([(cx + x, cy + y) for x, y in ring], 0)


def _slot(cx: float, cy: float, half_w: float, length: float = 10.0) -> BSpline:
    """Slot with straight walls (6 aligned control points a side), |y - cy| <= half_w."""
    L, s = length / 2, half_w
    xs = [-L + i * length / 5 for i in range(6)]
    ring = ([(x, -s) for x in xs] + [(L + s, -s), (L + s, s)]
            + [(x, s) for x in reversed(xs)] + [(-L - s, s), (-L - s, -s)])
    return _closed_clamped([(cx + x, cy + y) for x, y in ring], 3)


def _result(*inners) -> FlatSheet:
    segments = fg.rectangle(100, 100)
    for s in inners:
        segments += s if isinstance(s, list) else [s]
    return FlatSheet(result=topo.heal(topo.load_segments(segments)).faces())


def _narrowest(cluster) -> float:
    """The smallest gap left between the cuts of the cluster, measured again
    from scratch on every pair."""
    rings = [cluster.outer] + list(cluster.inners) + list(cluster.overlay_voids)
    found = [g.distance for i, a in enumerate(rings) for b in rings[i:]
             for g in (fg.gaps(a, within=50) if a is b else fg.gaps(a, b, within=50))]
    return min(found)


def _codes(result) -> list:
    return [w.code for w in result.warnings if w.code.startswith("gap-")]


class TestSplines(unittest.TestCase):

    def test_neck_inside_one_curve_is_opened(self):
        r = _result(_hourglass(0, 0, 0.5, 2.0))
        before = r.clusters[0].inners[0].segments[0]
        widen_gaps(r, 2.0)
        after = r.clusters[0].inners[0].segments[0]
        self.assertGreaterEqual(_narrowest(r.clusters[0]), 2.0)
        self.assertEqual(after.knots, before.knots)
        self.assertEqual(len(after.control_points), len(before.control_points))
        self.assertEqual(_codes(r), ["gap-widened"])

    def test_two_slots_move_half_each(self):
        g = 0.5
        r = _result(_slot(0, 0, 3), _slot(0, -6 - g, 3))
        widen_gaps(r, 2.0)
        self.assertGreaterEqual(_narrowest(r.clusters[0]), 2.0)
        a, b = r.clusters[0].inners
        # 1.5 mm missing: each wall leaves its place by about half of it,
        # and the narrowest place stays around the old middle
        for m in fg.gaps(a, b, within=2.5):
            self.assertGreater(m.on_a[1] - (-3), 0.5)
            self.assertGreater((-3 - g) - m.on_b[1], 0.5)
            self.assertAlmostEqual((m.on_a[1] + m.on_b[1]) / 2, -3 - g / 2, delta=0.1)

    def test_slot_near_the_outer_moves_alone(self):
        r = _result(_slot(0, 50 - 3 - 0.5, 3))
        outer = list(r.clusters[0].outer.segments)
        widen_gaps(r, 2.0)
        self.assertEqual(r.clusters[0].outer.segments, outer)
        self.assertGreaterEqual(_narrowest(r.clusters[0]), 2.0)

    def test_the_curve_away_from_the_gap_does_not_move(self):
        s = _slot(0, 0, 3)
        r = _result(s, _slot(0, -6.5, 3))
        widen_gaps(r, 2.0)
        P0 = s.control_points
        P1 = r.clusters[0].inners[0].segments[0].control_points
        top = [i for i, c in enumerate(P0) if c[1] > 2.9 and abs(c[0]) < 5.5]
        self.assertTrue(top)
        for i in top:
            self.assertEqual(tuple(P1[i]), tuple(P0[i]))


class TestHolesNeverMove(unittest.TestCase):

    def assertUnmoved(self, result, min_gap):
        cluster = result.clusters[0]
        before = [list(c.segments) for c in [cluster.outer, *cluster.inners, *cluster.overlay_voids]]
        area = cluster.area
        widen_gaps(result, min_gap)
        self.assertEqual([list(c.segments) for c in [cluster.outer, *cluster.inners, *cluster.overlay_voids]], before)
        self.assertEqual(cluster.area, area)
        self.assertEqual(set(_codes(result)), {"gap-too-narrow"})

    def test_hole_near_the_edge(self):
        self.assertUnmoved(_result(fg.circle(5, center=(-44.5, 0))), 2.0)

    def test_two_holes_close_together(self):
        self.assertUnmoved(_result(fg.circle(5, center=(-5.5, 0)), fg.circle(5, center=(5.5, 0))), 3.0)

    def test_a_hole_read_by_detect_flat(self):
        self.assertUnmoved(detect_flat(
            topo.load_segments(fg.rectangle(100, 100) + fg.circle(5, center=(-44.5, 0))), "holes"), 2.0)

    def test_hole_in_a_strip_too_narrow_for_the_request(self):
        # 5 mm above and below; up to D109 it came out at 8 and 2, on the edge, or out of the part
        for min_gap in (8, 10, 12):
            with self.subTest(min_gap):
                self.assertUnmoved(FlatSheet(result=topo.heal(topo.load_segments(
                    fg.rectangle(200, 30) + fg.circle(10))).faces()), min_gap)

    def test_window_with_no_room(self):
        self.assertUnmoved(FlatSheet(result=topo.heal(topo.load_segments(
            fg.rectangle(80, 80) + fg.rectangle(40, 40))).faces()), 45)

    def test_a_gap_exactly_as_asked_is_no_warning(self):
        r = FlatSheet(result=topo.heal(topo.load_segments(fg.rectangle(200, 30) + fg.circle(10))).faces())
        widen_gaps(r, 5.0)
        self.assertEqual(_codes(r), [])

    def test_the_curve_moves_away_from_the_hole(self):
        r = _result(_slot(0, 0, 3), fg.circle(5, center=(0, 8.5)))
        hole = next(c for c in r.clusters[0].inners if len(c.segments[0].endpoints()) == 0
                    or isinstance(c.segments[0], topo.primitives.CircleSeg))
        widen_gaps(r, 2.0)
        self.assertTrue(any(c is hole for c in r.clusters[0].inners))
        self.assertGreaterEqual(_narrowest(r.clusters[0]), 2.0)
        self.assertEqual(_codes(r), ["gap-widened"])

    def test_a_curve_with_no_room_stays_as_drawn(self):
        # 0.5 mm from a hole on each side: 5 mm each would push its two walls across each other
        r = _result(_slot(0, 0, 3), fg.circle(5, center=(0, 8.5)), fg.circle(5, center=(0, -8.5)))
        self.assertUnmoved(r, 5.0)

    def test_a_narrow_slot_of_lines_and_arcs_is_reported_not_moved(self):
        stadium = fg.stadium(10, 1)
        r = _result(stadium)
        segments = list(r.clusters[0].inners[0].segments)
        widen_gaps(r, 2.0)
        self.assertEqual(r.clusters[0].inners[0].segments, segments)
        self.assertIn("gap-too-narrow", _codes(r))


class TestArguments(unittest.TestCase):

    def test_nothing_to_do(self):
        r = _result(fg.circle(5))
        inner = r.clusters[0].inners[0]
        widen_gaps(r, 2.0)
        self.assertIs(r.clusters[0].inners[0], inner)
        self.assertEqual(_codes(r), [])

    def test_min_gap_must_be_a_positive_number(self):
        for bad in (0, -1.0, math.nan, math.inf, None):
            with self.assertRaises(ValueError):
                widen_gaps(_result(fg.circle(5)), bad)


if __name__ == "__main__":
    unittest.main()
