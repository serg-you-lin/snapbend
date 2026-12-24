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
from snapbend.flat.roles import HOLE

fg = topo.geometry


def read(*shapes, features="all", **options):
    return detect_flat(topo.load_segments([s for shape in shapes for s in shape]), features, **options)


def squares(*sides):
    return [fg.rectangle(s, s) for s in sides]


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
        # the window is 5 mm from the right edge
        result = read(fg.rectangle(200, 200), fg.rectangle(80, 80, center=(55, 0)),
                      fg.rectangle(40, 40, center=(55, 0)))
        widen_gaps(result, 8)
        self.assertAlmostEqual(result.clusters[0].inners[0].bbox[2], 92, delta=0.0011)
        self.assertTree(result)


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

    @unittest.expectedFailure   # `TODO.md`, "Richieste a topo"
    def test_a_hole_drawn_on_two_layers(self):
        doc = topo.load_segments([s for shape in (fg.rectangle(200, 200), *self.ISLAND,
                                                  fg.circle(10, center=(70, 70))) for s in shape])
        doc.edges += topo.load_segments(fg.circle(10, center=(70, 70)), role=HOLE).edges
        self.assertEqual(len(detect_flat(doc).clusters), 2)


if __name__ == "__main__":
    unittest.main()
