"""
tests/test_corners.py
---------------------
Chamfers and radii on the corners of a development (MAP.md D102):
`FlatGeometry.chamfer_corners()` / `round_corners()`.
"""

import copy
import math
import unittest

from snapbend import Bend, BentProfile, Cone, Cylinder, FlatGeometry


def profile(orientation="horizontal", flanges=(50, 80), width=200):
    return BentProfile(flanges=list(flanges), bends=[Bend(angle=90, radius=3)] * (len(flanges) - 1),
                       thickness=2, width=width, orientation=orientation).develop()


def area(flat):
    result = flat.to_topo_result()
    assert len(result.clusters) == 1 and not result.warnings, result.warnings
    return result.clusters[0].area


class TestCorners(unittest.TestCase):

    def test_chamfer_all_four(self):
        for orientation in ("horizontal", "vertical"):
            with self.subTest(orientation):
                flat = profile(orientation)
                full, box = area(flat), flat.to_topo_result().clusters[0].outer.bbox
                self.assertIs(flat.chamfer_corners(10), flat)
                self.assertAlmostEqual(full - area(flat), 4 * 50, places=6)
                self.assertEqual(flat.to_topo_result().clusters[0].outer.bbox, box)

    def test_round_all_four(self):
        for orientation in ("horizontal", "vertical"):
            with self.subTest(orientation):
                flat = profile(orientation)
                full = area(flat)
                flat.round_corners(10)
                self.assertAlmostEqual(full - area(flat), 400 - math.pi * 100, places=6)

    def test_corner_that_is_not_square(self):
        # equilateral triangle, side 100: a radius r removes 3*sqrt(3)*r^2 - pi*r^2
        for points in ([(0, 0), (100, 0), (50, 50 * math.sqrt(3))],
                       [(0, 0), (50, 50 * math.sqrt(3)), (100, 0)]):
            flat = FlatGeometry([{"type": "polygon", "points": points, "role": "outer"}], "triangle")
            full = area(flat)
            flat.round_corners(10)
            self.assertAlmostEqual(full - area(flat), (3 * math.sqrt(3) - math.pi) * 100, places=6)

    def test_chosen_corners_and_mixed_calls(self):
        flat = profile()
        full, end = area(flat), flat.meta["total_length"]
        flat.chamfer_corners(10, corners=[(0, 0), (0, 200)])
        flat.round_corners(20, corners=[(end, 0), (end, 200)])
        self.assertAlmostEqual(full - area(flat), 100 + 2 * (400 - math.pi * 100), places=6)

    def test_net_width_of_the_two_free_edges(self):
        for orientation in ("horizontal", "vertical"):
            with self.subTest(orientation):
                flat = profile(orientation)
                self.assertNotIn("net_width_first", flat.meta)
                start = (0, 0)
                end = flat.meta["total_length"]
                last = [(end, 0), (end, 200)] if orientation == "horizontal" else [(0, end), (200, end)]
                flat.chamfer_corners(10, corners=[start]).round_corners(15, corners=last)
                self.assertAlmostEqual(flat.meta["net_width_first"], 190)
                self.assertAlmostEqual(flat.meta["net_width_last"], 170)
                self.assertEqual(flat.meta["width"], 200)

    def test_fully_rounded_end(self):
        flat = profile(width=60)
        full, end = area(flat), flat.meta["total_length"]
        flat.round_corners(30, corners=[(end, 0), (end, 60)])
        self.assertAlmostEqual(full - area(flat), 1800 - math.pi * 450, places=6)
        self.assertEqual(flat.meta["net_width_last"], 0)

    def test_cylinder_has_no_net_width(self):
        flat = Cylinder(outer_diameter=150, height=500, thickness=2).develop()
        full = area(flat)
        self.assertAlmostEqual(full - area(flat.chamfer_corners(10)), 200, places=6)
        self.assertNotIn("net_width_first", flat.meta)

    def test_faceted_cone_with_chosen_corners(self):
        flat = Cone(top_outer_diameter=200, bottom_outer_diameter=150, height=100,
                    thickness=2, faceted=True, n_facets=8).develop()
        full = area(flat)
        outer = [e for e in flat.entities if e["role"] == "outer"]
        flat.round_corners(3, corners=[outer[-1]["start"], outer[-1]["end"]])
        self.assertLess(area(flat), full)

    def test_bend_lines_and_holes_stay(self):
        flat = profile().add_hole((20, 50), 10).chamfer_corners(10)
        cluster = flat.to_topo_result().clusters[0]
        self.assertEqual((len(cluster.features("holes")), len(cluster.features("bending_lines"))), (1, 1))


class TestRefused(unittest.TestCase):

    def check(self, flat, message, size, **kwargs):
        for method in ("chamfer_corners", "round_corners"):
            with self.subTest(method):
                before = copy.deepcopy((flat.entities, flat.meta))
                with self.assertRaisesRegex(ValueError, message):
                    getattr(flat, method)(size, **kwargs)
                self.assertEqual((flat.entities, flat.meta), before)

    def test_bad_size(self):
        for size in (0, -1, math.nan, math.inf):
            self.check(profile(), "positive number", size)

    def test_reaches_a_bend_line(self):
        flat = profile()
        self.check(flat, "reaches a bend line", flat.bends[0].position + 1)
        flat.chamfer_corners(flat.bends[0].position)   # up to the line, not past it

    def test_too_large_for_the_side(self):
        self.check(profile(width=60), "left", 31)

    def test_not_a_corner(self):
        self.check(profile(), "not a corner", 5, corners=[(25, 0)])
        # the first corner is good, the second is not: nothing changes
        self.check(profile(), "not a corner", 5, corners=[(0, 0), (1, 1)])

    def test_smooth_cone_has_an_arc_at_each_corner(self):
        flat = Cone(top_outer_diameter=200, bottom_outer_diameter=150, height=100, thickness=2).develop()
        self.check(flat, "say which", 5)
        side = next(e for e in flat.entities if e["type"] == "line")
        self.check(flat, "two straight sides", 5, corners=[side["start"]])

    def test_the_same_corner_twice(self):
        self.check(profile().chamfer_corners(10), "say which", 5)
        self.check(profile().chamfer_corners(10), "not a corner", 5, corners=[(0, 0)])

    def test_hole_eaten_by_the_corner_is_refused_on_export(self):
        flat = profile().add_hole((7, 7), 10).chamfer_corners(20)
        with self.assertRaisesRegex(ValueError, "not wholly inside"):
            flat.to_topo_result()


if __name__ == "__main__":
    unittest.main()
