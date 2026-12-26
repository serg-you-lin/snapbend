"""
tests/flat/test_edit_read_part.py
---------------------------------
Holes, inner contours, chamfers and radii on a part already read (MAP.md
D103), and the same answer on a generated one.
"""

import math
import tempfile
import unittest
from pathlib import Path

import topo
import topo_dxf

from snapbend import Bend, BentProfile
from snapbend.flat import (
    add_hole, add_inner, chamfer_corners, change_length, detect_flat, round_corners, widen_gaps,
)

GEOMETRY = topo.geometry


def polygon(*points):
    return {"type": "polygon", "points": list(points)}


def rectangle(x0, y0, x1, y1):
    return polygon((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def circle(x, y, diameter):
    return {"type": "circle", "center": (x, y), "radius": diameter / 2}


def read(*entities):
    return detect_flat(topo.load_geometry(list(entities)), features="all")


def plate(*entities):
    return read(rectangle(0, 0, 200, 100), *entities)


def picture(result):
    """What an operation may change, to prove that a refusal changed nothing."""
    return [(c.area, len(c.inners), len(c.features("holes")), [s.endpoints() for s in c.outer.segments])
            for c in result.clusters]


class TestCutouts(unittest.TestCase):

    def test_hole(self):
        result = plate(circle(50, 50, 10))
        before = result.clusters[0].area
        self.assertIs(add_hole(result, (100, 50), 40), result)
        self.assertAlmostEqual(before - result.clusters[0].area, math.pi * 400, places=6)
        self.assertEqual(sorted(h.diameter for h in result.clusters[0].features("holes")), [10, 40])

    def test_inner_from_dicts_and_from_topo_segments(self):
        ring = GEOMETRY.polygon([(80, 20), (120, 20), (120, 60), (80, 60)])
        for contour in ([rectangle(80, 20, 120, 60)], ring):
            result = plate()
            add_inner(result, contour)
            (inner,) = result.clusters[0].inners
            self.assertAlmostEqual(result.clusters[0].area, 20000 - 1600, places=6)
            self.assertEqual(str(inner.role), str(topo.model.ContourRole.INNER))
            self.assertIs(inner.parent, result.clusters[0].outer)

    def test_a_circle_given_as_inner_stays_an_inner(self):
        result = add_inner(plate(), [circle(100, 50, 10)])
        self.assertEqual((len(result.clusters[0].inners), result.clusters[0].features("holes")), (1, []))

    def test_goes_to_the_part_it_lies_in(self):
        # two parts side by side, the second with an island in its window
        def drawing():
            return read(rectangle(0, 0, 200, 100), rectangle(300, 0, 480, 100),
                        rectangle(320, 10, 460, 90), rectangle(350, 30, 430, 70))
        for center, size in (((100, 50), 200 * 100), ((310, 50), 180 * 100 - 140 * 80), ((390, 50), 80 * 40)):
            with self.subTest(center):
                result = add_hole(drawing(), center, 5)
                (cluster,) = [c for c in result.clusters if c.features("holes")]
                self.assertAlmostEqual(cluster.area, size - math.pi * 6.25, places=6)

    def test_refused(self):
        # an existing hole, a window with an island, a countersink
        def drawing():
            return plate(circle(20, 20, 10), rectangle(60, 20, 120, 80), rectangle(80, 40, 100, 60),
                         circle(160, 50, 8), circle(160, 50, 16))
        self.assertEqual(drawing().clusters[0].features("holes")[-1].outer_diameter
                         or drawing().clusters[0].features("holes")[0].outer_diameter, 16)
        cases = {
            "off the part": ((300, 50), "inside a part"), "across the edge": ((0, 50), "inside a part"),
            "tangent to the edge": ((3, 50), "inside a part"), "on a hole": ((25, 20), "another cut"),
            "tangent to a hole": ((28, 20), "another cut"), "around a hole": ((20, 20), "another cut"),
            "in the window": ((70, 30), "another cut"), "across the island edge": ((80, 50), "another cut"),
            "on the rim of the countersink": ((160, 60), "another cut"),
        }
        for name, (center, message) in cases.items():
            with self.subTest(name):
                result = drawing()
                before = picture(result)
                with self.assertRaisesRegex(ValueError, message):
                    add_hole(result, center, 12 if name == "around a hole" else 6)
                self.assertEqual(picture(result), before)

    def test_bad_input(self):
        for call in (lambda r: add_hole(r, (50, 50), 0), lambda r: add_hole(r, (math.nan, 50), 5),
                     lambda r: add_inner(r, []),
                     lambda r: add_inner(r, [{"type": "line", "start": (50, 50), "end": (60, 50)}])):
            with self.assertRaises(ValueError):
                call(plate())


class TestConcentricButForTheRounding(unittest.TestCase):
    """topo's `gap` never returns on these two circles: a red here is a hang."""

    def washer(self):
        return read(circle(-1018, 165.6, 100), circle(-1018, 165.6 + 1.1e-13, 10))

    def test_a_washer_is_read(self):
        self.assertEqual(len(self.washer().clusters[0].features("holes")), 1)

    def test_a_hole_in_the_middle_of_a_disc(self):
        result = add_hole(read(circle(-1018, 165.6, 100)), (-1018, 165.6 + 1.1e-13), 10)
        self.assertAlmostEqual(result.clusters[0].area, math.pi * (2500 - 25), places=6)


class TestCorners(unittest.TestCase):

    def test_outer(self):
        for turn in (1, -1):
            points = [(0, 0), (200, 0), (200, 100), (0, 100)][::turn]
            with self.subTest(turn):
                result = read(polygon(*points))
                chamfer_corners(result, 10, [(0, 0), (200, 0)])
                round_corners(result, 20, [(200, 100), (0, 100)])
                self.assertAlmostEqual(result.clusters[0].area,
                                       20000 - 100 - 2 * (400 - math.pi * 100), places=6)

    def test_inner_corner_is_filled(self):
        result = plate(rectangle(80, 20, 120, 60))
        round_corners(result, 5, [(80, 20), (120, 20), (120, 60), (80, 60)])
        self.assertAlmostEqual(result.clusters[0].area, 20000 - 1600 + 100 - math.pi * 25, places=6)

    def test_corner_that_points_into_the_material(self):
        ell = polygon((0, 0), (200, 0), (200, 50), (100, 50), (100, 100), (0, 100))
        result = round_corners(read(ell), 10, [(100, 50)])
        self.assertAlmostEqual(result.clusters[0].area, 15000 + 100 - math.pi * 25, places=6)

    def test_inners_follow_the_new_outer(self):
        result = chamfer_corners(plate(rectangle(80, 20, 120, 60)), 10, [(0, 0)])
        self.assertIs(result.clusters[0].inners[0].parent, result.clusters[0].outer)

    def test_refused(self):
        bend = {"type": "line", "start": (30, 0), "end": (30, 100), "role": "bending"}
        notch = polygon((0, 0), (200, 0), (200, 100), (0, 100), (0, 60), (30, 12), (0, 50))
        cases = {
            "not a corner": (plate(), 5, (50, 0), "not a corner"),
            "side too short": (plate(), 101, (0, 0), "left"),
            "hole in the corner": (plate(circle(10, 10, 6)), 30, (0, 0), "another cut"),
            "hole on the cut": (plate(circle(15, 15, 6)), 30, (0, 0), "another cut"),
            "bend line": (plate(bend), 40, (0, 0), "bend line"),
            "edge of the same contour": (read(notch), 45, (0, 0), "another edge"),
        }
        for name, (result, size, corner, message) in cases.items():
            with self.subTest(name):
                before = picture(result)
                with self.assertRaisesRegex(ValueError, message):
                    # the first corner is good: nothing of it may stay
                    chamfer_corners(result, size, [corner])
                self.assertEqual(picture(result), before)

    def test_all_or_nothing(self):
        result = plate()
        before = picture(result)
        with self.assertRaises(ValueError):
            chamfer_corners(result, 5, [(0, 0), (7, 7)])
        self.assertEqual(picture(result), before)

    def test_hole_between_the_arc_and_its_chord_is_not_in_the_way(self):
        # radius 50: the arc passes 14.6*sqrt(2) from the corner, the chord 25*sqrt(2)
        result = round_corners(plate(circle(20, 20, 4)), 50, [(0, 0)])
        self.assertAlmostEqual(result.clusters[0].area,
                               20000 - (2500 - math.pi * 625) - math.pi * 4, places=6)


class TestSameAsGenerated(unittest.TestCase):

    def test_generated_then_changed_or_changed_after_reading(self):
        def profile():
            return BentProfile(flanges=[50, 80], bends=[Bend(angle=90, radius=3)],
                               thickness=2, width=200).develop()
        slot = [rectangle(80, 80, 100, 120)]
        generated = profile().chamfer_corners(10).add_hole((20, 50), 9).add_inner(slot)
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "part.dxf")
            profile().to_dxf(path, annotate=False)
            result = detect_flat(topo_dxf.load_dxf(path), features="all")
        end = profile().meta["total_length"]
        chamfer_corners(result, 10, [(0, 0), (end, 0), (end, 200), (0, 200)])
        add_hole(result, (20, 50), 9)
        add_inner(result, slot)

        a, b = generated.to_topo_result().clusters[0], result.clusters[0]
        self.assertAlmostEqual(a.area, b.area, places=3)
        for one, other in zip(a.outer.bbox, b.outer.bbox):
            self.assertAlmostEqual(one, other, places=3)
        self.assertEqual([len(c.features("bending_lines")) for c in (a, b)], [1, 1])

    def test_the_other_operations_take_the_changed_part(self):
        result = add_hole(chamfer_corners(plate(rectangle(80, 20, 120, 60)), 10, [(0, 0)]), (150, 50), 10)
        change_length(result, (60, 0), (60, 100), 5)
        self.assertAlmostEqual(result.clusters[0].area,
                               20000 - 50 - 1600 - math.pi * 25 + 500, places=6)
        self.assertIs(result.clusters[0].inners[0].parent, result.clusters[0].outer)

    def test_widen_gaps_keeps_the_parent_of_what_lies_deeper(self):
        # a contour nested in the one that moves: its parent is the moved one
        result = plate()
        points = [(1, 50), (1, 42), (3, 40), (12, 40), (21, 40), (21, 50), (21, 60), (12, 60), (3, 60), (1, 58), (1, 50)]
        moved = topo.Contour.from_segments([topo.primitives.BSplineSeg(
            3, points, [0.0] * 4 + [float(k) for k in range(1, 8)] + [8.0] * 4)], topo.model.ContourRole.INNER)
        result.clusters[0].inners.append(moved)
        result.clusters[0].update_tree()
        deeper = topo.Contour.from_segments(
            GEOMETRY.polygon([(8, 48), (12, 48), (12, 52), (8, 52)]),
            topo.model.ContourRole.INNER, depth=2, parent=moved)
        result.clusters[0].inners.append(deeper)
        widen_gaps(result, 2)
        self.assertIsNot(result.clusters[0].inners[0], moved)
        self.assertIs(deeper.parent, result.clusters[0].inners[0])


if __name__ == "__main__":
    unittest.main()
