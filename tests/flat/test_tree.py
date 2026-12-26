"""
tests/flat/test_tree.py

The tree of a cluster whose contours snapbend has changed is topo's
(`Cluster.update_tree`): `area` and `topo.to_shapely` agree after every edit,
and no contour keeps a `parent` that has left the cluster.
"""
import math
import unittest

import topo
from snapbend.flat import (
    add_hole, add_inner, add_tabs, chamfer_corners, change_length, detect_flat, widen_gaps,
)
from snapbend.flat.roles import COUNTERSINK, HOLE, THREADED_HOLE

fg = topo.geometry


def read(*shapes, features="all", **options):
    return detect_flat(topo.load_segments([s for shape in shapes for s in shape]), features, **options)


def squares(*sides):
    return [fg.rectangle(s, s) for s in sides]


def free_form_window(cx, cy, half):
    """A window of side `2 * half` as one closed clamped cubic spline: straight walls, round corners."""
    steps = [-0.6, -0.2, 0.2, 0.6]
    ring = ([(1, t) for t in steps] + [(1, 1)] + [(-t, 1) for t in steps] + [(-1, 1)]
            + [(-1, -t) for t in steps] + [(-1, -1)] + [(t, -1) for t in steps] + [(1, -1)])
    points = [(cx + half * x, cy + half * y) for x, y in ring + ring[:1]]
    n = len(points)
    return topo.primitives.BSplineSeg(
        3, points, [0.0] * 4 + [float(k) for k in range(1, n - 3)] + [float(n - 3)] * 4)


class TreeCase(unittest.TestCase):

    def assertTree(self, result, places=6):
        for cluster in result.clusters:
            self.assertAlmostEqual(cluster.area, topo.to_shapely(cluster).area, places=places)
            own = [cluster.outer, *cluster.inners]
            for inner in cluster.inners:
                self.assertTrue(any(inner.parent is c for c in own))


class TestTreeAfterAnEdit(TreeCase):

    def test_tabs_on_an_island_with_a_window(self):
        result = add_tabs(read(*squares(200, 120, 80, 40)))
        self.assertEqual(len(result.clusters), 1)
        self.assertAlmostEqual(result.clusters[0].area, 30560, places=6)
        self.assertTree(result)

    def test_tabs_on_an_island_in_an_island(self):
        result = add_tabs(read(*squares(200, 160, 120, 80, 40)))
        self.assertEqual([c.area for c in result.clusters], [24320])
        self.assertTree(result)

    def test_islands_split_at_every_level(self):
        result = read(*squares(200, 160, 120, 80, 40))
        self.assertEqual([c.area for c in result.clusters], [14400, 1600, 8000])
        self.assertTree(result)

    def test_every_operation_on_a_part_with_a_window(self):
        operations = {
            "add_inner": lambda r: add_inner(r, fg.rectangle(10, 10, center=(80, 80))),
            "change_length": lambda r: change_length(r, (70, -200), (70, 200), 5),
            "chamfer_corners": lambda r: chamfer_corners(r, 5, [(100, 100), (60, 60)]),
        }
        for name, operation in operations.items():
            with self.subTest(name):
                self.assertTree(operation(read(*squares(200, 120, 80, 40))))

    def test_widen_gaps_moves_a_window_with_an_island(self):
        # the window, a free-form curve, is 5 mm from the right edge
        result = read(fg.rectangle(200, 200), [free_form_window(55, 0, 40)],
                      fg.rectangle(40, 40, center=(55, 0)))
        before = result.clusters[0].inners[0]
        self.assertAlmostEqual(before.bbox[2], 95, places=6)
        widen_gaps(result, 8)
        self.assertIsNot(result.clusters[0].inners[0], before)
        self.assertLessEqual(result.clusters[0].inners[0].bbox[2], 92)
        self.assertTree(result, places=0)   # `to_shapely` samples the curve: 0.03 mm² here


class TestCountersinkTooClose(TreeCase):
    # a countersink 20/10 on a 200x200 plate, its ring 2 mm from the edge

    def part(self, features, **options):
        return read(fg.rectangle(200, 200), fg.circle(10, center=(88, 0)),
                    fg.circle(5, center=(88, 0)), features=features, **options)

    def test_it_is_invalid_and_no_hole_and_the_area_does_not_change(self):
        valid = self.part("all").clusters[0]
        for features in (None, "all"):
            with self.subTest(features=features):
                result = self.part(features, min_inner_distance=5)
                cluster = result.clusters[0]
                self.assertEqual((cluster.features("holes"), cluster.inners), ([], []))
                self.assertEqual(sorted((round(i.bbox[2] - i.bbox[0]), i.is_void)
                                        for i in cluster.features("invalid")), [(10, True), (20, False)])
                self.assertAlmostEqual(cluster.area, valid.area, places=6)
                self.assertAlmostEqual(cluster.area, 40000 - math.pi * 25, places=6)
                self.assertTree(result, places=1)

    def test_its_ring_is_still_a_cut_for_a_new_hole(self):
        result = self.part("all", min_inner_distance=5)
        with self.assertRaises(ValueError):
            add_hole(result, (80.5, 0), 2)


class TestFaultyDrawings(TreeCase):
    """Two contours that cross, or the same one twice, elsewhere in the part:
    `heal()` accepts them, so an edit that has nothing to do with them works."""

    CROSSED = (fg.rectangle(200, 200), fg.circle(10, center=(-70, 70)), fg.circle(10, center=(-60, 70)))
    ISLAND = (fg.rectangle(80, 80), fg.rectangle(40, 40))

    def test_two_circles_that_cross(self):
        result = read(*self.CROSSED, *self.ISLAND, features=None)
        self.assertEqual(len(result.clusters), 2)
        self.assertEqual([i.depth for i in result.clusters[0].inners], [1, 1, 1])
        add_inner(change_length(result, (0, -200), (0, 200), 5), fg.rectangle(10, 10, center=(80, -80)))
        self.assertEqual(result.clusters[0].outer.area, 205 * 200)
        self.assertEqual([i.depth for i in result.clusters[0].inners], [1, 1, 1, 1])

    def test_a_hole_drawn_on_two_layers(self):
        """One hole, taken from the area once and written once."""
        doc = topo.load_segments([s for shape in (fg.rectangle(200, 200), *self.ISLAND,
                                                  fg.circle(10, center=(70, 70))) for s in shape])
        doc.edges += topo.load_segments(fg.circle(10, center=(70, 70)), role=HOLE).edges
        result = detect_flat(doc)
        part, island = result.clusters
        self.assertEqual(len(part.features("holes")), 1)
        self.assertAlmostEqual(part.area, 200 * 200 - 80 * 80 - math.pi * 10 ** 2, places=6)
        self.assertEqual(island.area, 40 * 40)
        self.assertEqual(result.loose, [])
        self.assertIn("repeated-contour", [w.code for w in result.warnings])


class TestAssignedRoles(unittest.TestCase):
    """What `faces()` puts in `loose` with a role (topo D391, D392; MAP.md D108)."""

    def _read(self, *drawn):
        """A 200x200 square and the (segments, role) of `drawn`, every lane on."""
        doc = topo.load_segments(fg.rectangle(200, 200))
        for segments, role in drawn:
            doc.edges += topo.load_segments(segments, role=role).edges
        return detect_flat(doc, "all")

    def test_the_copy_of_a_hole_is_not_loose(self):
        circle = fg.circle(10, center=(70, 70))
        for role in ("inner", "unknown", COUNTERSINK, THREADED_HOLE):
            with self.subTest(role=role):
                result = self._read((circle, HOLE), (circle, role))
                self.assertEqual(result.loose, [])
                self.assertEqual(len(result.clusters[0].features("holes")), 1)
                self.assertIn("repeated-contour", [w.code for w in result.warnings])

    def test_the_copy_of_a_countersink_ring_is_not_loose(self):
        result = self._read((fg.circle(5), "unknown"), (fg.circle(10), "unknown"), (fg.circle(10), "inner"))
        self.assertEqual([h.outer_diameter for h in result.clusters[0].features("holes")], [20])
        self.assertEqual(result.loose, [])

    def test_a_line_with_an_assigned_role_is_no_bend(self):
        line = [topo.primitives.LineSeg((-100, 20), (100, 20))]
        for role, bends in (("unknown", 1), ("inner", 0), ("outer", 0)):
            with self.subTest(role=role):
                result = self._read((line, role))
                self.assertEqual(len(result.clusters[0].features("bending_lines")), bends)
                self.assertEqual(len(result.loose), 1 - bends)

    def test_an_open_hole_stays_loose_with_a_warning(self):
        line = [topo.primitives.LineSeg((-50, 20), (50, 20))]
        result = self._read((line, HOLE))
        self.assertEqual([c.role for c in result.loose], [HOLE])
        self.assertIn("open-hole", [w.code for w in result.warnings])
        self.assertEqual(result.clusters[0].area, 200 * 200)


if __name__ == "__main__":
    unittest.main()
