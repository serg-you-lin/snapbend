"""
tests/flat/test_change_length.py

`change_length(result, start, end, by)` (MAP.md D98, D100): the part cut along the line,
everything on its left moved rigidly by `by`, bridges where curves cross. A
bend line on the line moves by half; a hole beyond it keeps its shape and its
distance from the bend. Plates built through topo, so every measure is known.
"""
import math
import unittest

import topo
from snapbend.flat import detect_flat, change_length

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


class TestLonger(unittest.TestCase):

    def test_the_part_grows_by_by_across_the_line(self):
        result = change_length(_plate(), (0, 100), (300, 100), 2.0)   # left of +x is +y
        outer = result.clusters[0].outer
        self.assertEqual(outer.bbox, (0.0, 0.0, 300.0, 202.0))
        self.assertAlmostEqual(outer.area, 300 * 202, places=6)

    def test_the_bend_line_moves_by_half(self):
        bend = _one(change_length(_plate(), (0, 100), (300, 100), 2.0), "bending_lines")
        self.assertEqual((bend.start, bend.end), ((0.0, 101.0), (300.0, 101.0)))

    def test_a_hole_beyond_moves_whole_and_keeps_its_shape(self):
        hole = _one(change_length(_plate(), (0, 100), (300, 100), 2.0), "holes")
        self.assertEqual(hole.center, (150.0, 152.0))
        self.assertEqual(hole.diameter, 20.0)
        self.assertAlmostEqual(math.dist(hole.center, (150, 101)), 51.0)   # 50 from the bend, plus half

    def test_swapping_the_ends_moves_the_other_side(self):
        result = change_length(_plate(), (300, 100), (0, 100), 2.0)
        self.assertEqual(result.clusters[0].outer.bbox, (0.0, -2.0, 300.0, 200.0))
        self.assertEqual(_one(result, "holes").center, (150.0, 150.0))

    def test_a_slanted_line_moves_along_its_normal(self):
        result = change_length(_plate(), (0, 0), (300, 200), 1.0)
        outer = result.clusters[0].outer
        diagonal = math.hypot(300, 200)
        self.assertAlmostEqual(outer.area, 300 * 200 + diagonal * 1.0, places=6)

    def test_a_hole_crossed_by_the_line_is_bridged(self):
        # a 20x10 slot centred on the bend: it becomes 20x12
        slot = topo.geometry.polygon([(140, 95), (160, 95), (160, 105), (140, 105)])
        result = change_length(_plate(slot), (0, 100), (300, 100), 2.0)
        inners = [c for c in result.clusters[0].inners if c.bbox[1] < 100]
        self.assertEqual(len(inners), 1)
        self.assertEqual(inners[0].bbox, (140.0, 95.0, 160.0, 107.0))
        self.assertAlmostEqual(abs(inners[0].area), 20 * 12, places=6)

    def test_a_slot_resting_on_the_line_keeps_its_size(self):
        for name, y, moved in (("above", 60, 2), ("below", 40, 0)):
            with self.subTest(name):
                slot = topo.geometry.rectangle(40, 20, center=(150, y))
                doc = topo.load_segments(topo.geometry.rectangle(300, 200, center=(150, 100)) + slot)
                (inner,) = change_length(detect_flat(doc), (0, 50), (300, 50), 2.0).clusters[0].inners
                self.assertAlmostEqual(inner.area, 800, places=6)
                self.assertAlmostEqual(inner.bbox[1], y - 10 + moved, places=6)

    def test_a_flange_narrower_than_the_part_grows_from_either_side(self):
        # the two shoulders lie on the bend: 250 mm of the line are in the material on one side
        outline = [(0, 0), (400, 0), (400, 80), (325, 80), (325, 140), (75, 140), (75, 80), (0, 80)]
        for start, end, grown in (((75, 80), (325, 80), 250), ((325, 80), (75, 80), 400)):
            with self.subTest(start=start):
                result = detect_flat(topo.load_segments(topo.geometry.polygon(outline)))
                outer = change_length(result, start, end, 3.0).clusters[0].outer
                self.assertAlmostEqual(outer.area, 47000 + 3 * grown, places=6)
                self.assertAlmostEqual(outer.bbox[3] - outer.bbox[1], 143, places=6)

    def test_refuses_a_zero_by_and_a_point_line(self):
        for args in (((0, 100), (300, 100), 0.0), ((0, 100), (300, 100), float("inf")),
                     ((0, 100), (300, 100), float("nan")), ((5, 5), (5, 5), 1.0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                change_length(_plate(), *args)


class TestShorter(unittest.TestCase):
    A, B = (0, 100), (300, 100)

    def test_the_part_shrinks_and_everything_follows(self):
        result = change_length(_plate(), self.A, self.B, -2.0)
        outer = result.clusters[0].outer
        self.assertEqual(outer.bbox, (0.0, 0.0, 300.0, 198.0))
        self.assertAlmostEqual(outer.area, 300 * 198, places=6)
        bend, hole = _one(result, "bending_lines"), _one(result, "holes")
        self.assertEqual((bend.start, bend.end), ((0.0, 99.0), (300.0, 99.0)))
        self.assertEqual((hole.center, hole.diameter), ((150.0, 148.0), 20.0))

    def test_it_undoes_a_lengthening(self):
        for a, b in ((self.A, self.B), (self.B, self.A)):
            with self.subTest(a=a):
                result = change_length(_plate(), a, b, 2.0)
                bend = _one(result, "bending_lines")
                ends = (bend.start, bend.end) if a == self.A else (bend.end, bend.start)
                if ends[0][0] > ends[1][0] and a == self.A:
                    ends = ends[::-1]
                change_length(result, *ends, -2.0)
                outer, bend = result.clusters[0].outer, _one(result, "bending_lines")
                for got, want in zip(outer.bbox, (0, 0, 300, 200)):
                    self.assertAlmostEqual(got, want, places=9)
                self.assertAlmostEqual(outer.area, 300 * 200, places=6)
                self.assertAlmostEqual(bend.start[1], 100.0, places=9)
                self.assertAlmostEqual(_one(result, "holes").center[1], 150.0, places=9)

    def test_the_chain_stays_closed(self):
        segs = change_length(_plate(), self.A, self.B, -2.0).clusters[0].outer.segments
        for s, t in zip(segs, segs[1:] + segs[:1]):
            self.assertLess(math.dist(s.endpoints()[1], t.endpoints()[0]), 1e-9)

    def test_a_slot_across_the_line_gets_shorter(self):
        slot = topo.geometry.polygon([(20, 95), (40, 95), (40, 105), (20, 105)])
        result = change_length(_plate(slot), self.A, self.B, -2.0)
        (inner,) = [c for c in result.clusters[0].inners if c.bbox[0] == 20]
        self.assertEqual(inner.bbox, (20.0, 95.0, 40.0, 103.0))

    def test_refuses_what_is_in_the_strip_and_leaves_the_part_alone(self):
        ring = topo.geometry.polygon
        cases = {
            "hole": [CircleSeg(center=(50, 100), radius=3)],
            "big hole": [CircleSeg(center=(50, 100), radius=20)],
            "slot as high as the strip": ring([(20, 99), (40, 99), (40, 101), (20, 101)]),
            "slanted edges": ring([(20, 90), (40, 90), (50, 110), (30, 110)]),
        }
        for name, extra in cases.items():
            with self.subTest(name):
                part = _plate(extra)
                with self.assertRaisesRegex(ValueError, "cannot shorten"):
                    change_length(part, self.A, self.B, -2.0)
                self.assertEqual(part.clusters[0].outer.bbox, (0.0, 0.0, 300.0, 200.0))


class TestAnyDirection(unittest.TestCase):

    def test_turned_parts_with_rounded_coordinates(self):
        for decimals in (3, 4, 9):
            for angle in range(0, 360, 17):
                c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
                at = lambda x, y: (round(x * c - y * s, decimals), round(x * s + y * c, decimals))
                for by in (5.0, -5.0):
                    with self.subTest(decimals=decimals, angle=angle, by=by):
                        # one bend drawn as two collinear strokes
                        segs = topo.geometry.polygon([at(0, 0), at(300, 0), at(300, 200), at(0, 200)])
                        segs += [LineSeg(start=at(0, 100), end=at(120, 100)),
                                 LineSeg(start=at(180, 100), end=at(300, 100)),
                                 CircleSeg(center=at(150, 150), radius=10)]
                        part = detect_flat(topo.load_segments(segs), "all")
                        change_length(part, at(0, 100), at(300, 100), by)
                        outer = part.clusters[0].outer
                        self.assertAlmostEqual(outer.area / 300, 200 + by, delta=0.01)
                        self.assertLess(math.dist(_one(part, "holes").center, at(150, 150 + by)), 0.01)
                        for bend in part.clusters[0].features("bending_lines"):
                            for p in (bend.start, bend.end):
                                self.assertAlmostEqual(-p[0] * s + p[1] * c, 100 + by / 2, delta=0.01)
                        chain = outer.segments
                        for a, b in zip(chain, chain[1:] + chain[:1]):
                            self.assertLess(math.dist(a.endpoints()[1], b.endpoints()[0]), 1e-6)


if __name__ == "__main__":
    unittest.main()
