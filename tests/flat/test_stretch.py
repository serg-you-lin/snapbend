"""
tests/flat/test_stretch.py

`stretch(result, start, end, by)` (MAP.md D98): the part cut along the line,
everything on its left moved rigidly by `by`, bridges where curves cross. A
bend line on the line moves by half; a hole beyond it keeps its shape and its
distance from the bend. Plates built through topo, so every measure is known.
"""
import math
import unittest

import topo
from snapbend.flat import detect_flat, stretch

LineSeg = topo.primitives.LineSeg
CircleSeg = topo.primitives.CircleSeg


def _plate(extra=()):
    """300x200 plate, a bend across it at y=100, a Ø20 hole at (150, 150)."""
    segments = topo.geometry.polygon([(0, 0), (300, 0), (300, 200), (0, 200)])
    segments += [LineSeg(start=(0, 100), end=(300, 100)),
                 CircleSeg(center=(150, 150), radius=10)]
    segments += list(extra)
    return detect_flat(topo.load_segments(segments), "all")


def _one(result, name):
    (item,) = result.clusters[0].features(name)
    return item


class TestStretch(unittest.TestCase):

    def test_the_part_grows_by_by_across_the_line(self):
        result = stretch(_plate(), (0, 100), (300, 100), 2.0)   # left of +x is +y
        outer = result.clusters[0].outer
        self.assertEqual(outer.bbox, (0.0, 0.0, 300.0, 202.0))
        self.assertAlmostEqual(outer.area, 300 * 202, places=6)

    def test_the_bend_line_moves_by_half(self):
        bend = _one(stretch(_plate(), (0, 100), (300, 100), 2.0), "bending_lines")
        self.assertEqual((bend.start, bend.end), ((0.0, 101.0), (300.0, 101.0)))

    def test_a_hole_beyond_moves_whole_and_keeps_its_shape(self):
        hole = _one(stretch(_plate(), (0, 100), (300, 100), 2.0), "holes")
        self.assertEqual(hole.center, (150.0, 152.0))
        self.assertEqual(hole.diameter, 20.0)
        self.assertAlmostEqual(math.dist(hole.center, (150, 101)), 51.0)   # 50 from the bend, plus half

    def test_swapping_the_ends_moves_the_other_side(self):
        result = stretch(_plate(), (300, 100), (0, 100), 2.0)
        self.assertEqual(result.clusters[0].outer.bbox, (0.0, -2.0, 300.0, 200.0))
        self.assertEqual(_one(result, "holes").center, (150.0, 150.0))

    def test_a_slanted_line_moves_along_its_normal(self):
        result = stretch(_plate(), (0, 0), (300, 200), 1.0)
        outer = result.clusters[0].outer
        diagonal = math.hypot(300, 200)
        self.assertAlmostEqual(outer.area, 300 * 200 + diagonal * 1.0, places=6)

    def test_a_hole_crossed_by_the_line_is_bridged(self):
        # a 20x10 slot centred on the bend: it becomes 20x12
        slot = topo.geometry.polygon([(140, 95), (160, 95), (160, 105), (140, 105)])
        result = stretch(_plate(slot), (0, 100), (300, 100), 2.0)
        inners = [c for c in result.clusters[0].inners if c.bbox[1] < 100]
        self.assertEqual(len(inners), 1)
        self.assertEqual(inners[0].bbox, (140.0, 95.0, 160.0, 107.0))
        self.assertAlmostEqual(abs(inners[0].area), 20 * 12, places=6)

    def test_refuses_a_non_positive_by_and_a_point_line(self):
        for args in (((0, 100), (300, 100), 0.0), ((0, 100), (300, 100), -1.0),
                     ((0, 100), (300, 100), float("nan")), ((5, 5), (5, 5), 1.0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                stretch(_plate(), *args)


if __name__ == "__main__":
    unittest.main()
