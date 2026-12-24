"""
tests/test_cutouts.py
---------------------
Holes and inner contours added to a generated part (MAP.md D101):
`FlatGeometry.add_hole()` / `add_inner()`, and the check on export.
"""

import math
import tempfile
import unittest
from pathlib import Path

import ezdxf

from snapbend import Bend, BentProfile, Cone, Cylinder


def profile(orientation="horizontal"):
    return BentProfile(flanges=[50, 80], bends=[Bend(angle=90, radius=3)],
                       thickness=2, width=200, orientation=orientation).develop()


def rectangle(x0, y0, x1, y1):
    return [{"type": "polygon", "points": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]}]


def layers(flat):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "part.dxf")
        flat.to_dxf(path, annotate=False)
        return sorted((e.dxftype(), e.dxf.layer) for e in ezdxf.readfile(path).modelspace())


class TestAdd(unittest.TestCase):

    def test_hole_removes_its_area_and_goes_on_the_hole_layer(self):
        flat = profile()
        full = flat.to_topo_result().clusters[0].area
        self.assertIs(flat.add_hole((20, 50), 10), flat)
        cluster = flat.to_topo_result().clusters[0]
        self.assertAlmostEqual(full - cluster.area, math.pi * 25, places=6)
        self.assertEqual([h.diameter for h in cluster.features("holes")], [10])
        self.assertIn(("CIRCLE", "Hole"), layers(flat))

    def test_a_large_hole_stays_a_hole(self):
        cluster = profile().add_hole((85, 100), 40).to_topo_result().clusters[0]
        self.assertEqual(len(cluster.features("holes")), 1)

    def test_inner_goes_on_the_inner_layer(self):
        flat = profile()
        full = flat.to_topo_result().clusters[0].area
        flat.add_inner(rectangle(60, 20, 90, 60))
        self.assertAlmostEqual(full - flat.to_topo_result().clusters[0].area, 1200, places=6)
        found = layers(flat)
        self.assertEqual(found.count(("LWPOLYLINE", "InnerContour")), 1)
        self.assertEqual(found.count(("LWPOLYLINE", "OuterContour")), 1)

    def test_inner_made_of_lines_and_arcs(self):
        slot = [
            {"type": "line", "start": (70, 40), "end": (90, 40)},
            {"type": "arc", "center": (90, 45), "radius": 5, "start_angle": -90, "end_angle": 90},
            {"type": "line", "start": (90, 50), "end": (70, 50)},
            {"type": "arc", "center": (70, 45), "radius": 5, "start_angle": 90, "end_angle": 270},
        ]
        flat = profile()
        full = flat.to_topo_result().clusters[0].area
        flat.add_inner(slot)
        self.assertAlmostEqual(full - flat.to_topo_result().clusters[0].area,
                               200 + math.pi * 25, places=6)

    def test_the_dicts_of_the_caller_are_not_touched(self):
        mine = rectangle(60, 20, 90, 60)
        profile().add_inner(mine)
        self.assertNotIn("role", mine[0])

    def test_position_of_a_flange_gives_the_hole_in_both_orientations(self):
        for orientation in ("horizontal", "vertical"):
            with self.subTest(orientation):
                flat = profile(orientation)
                u = flat.flanges[1].position(30)
                flat.add_hole((u, 60) if orientation == "horizontal" else (60, u), 8)
                cluster = flat.to_topo_result().clusters[0]
                self.assertEqual(len(cluster.features("holes")), 1)
                self.assertEqual(len(cluster.features("bending_lines")), 1)

    def test_a_hole_on_a_bend_is_the_callers_choice(self):
        flat = profile()
        flat.add_hole((flat.bends[0].position, 50), 10)
        self.assertEqual(len(flat.to_topo_result().clusters[0].features("holes")), 1)

    def test_cone_and_cylinder(self):
        cone = Cone(top_outer_diameter=200, bottom_outer_diameter=150, height=100, thickness=2).develop()
        radius = (cone.meta["inner_radius"] + cone.meta["outer_radius"]) / 2
        cylinder = Cylinder(outer_diameter=150, height=500, thickness=2).develop()
        for flat, center in ((cone, (0, radius)), (cylinder, (100, 100))):
            with self.subTest(flat.label):
                flat.add_hole(center, 20)
                self.assertEqual(len(flat.to_topo_result().clusters[0].features("holes")), 1)


class TestRefused(unittest.TestCase):

    def check(self, flat, message):
        with self.assertRaisesRegex(ValueError, message):
            flat.to_topo_result()

    def test_not_inside_the_part(self):
        for name, x in (("outside", 300), ("across the edge", 0), ("tangent", 5)):
            with self.subTest(name):
                self.check(profile().add_hole((x, 50), 10), r"cutouts\[0\] \(hole\) is not wholly inside")
        self.check(profile().add_inner(rectangle(0, 20, 10, 60)), "not wholly inside")

    def test_larger_than_the_part(self):
        self.check(profile().add_inner(rectangle(-50, -50, 400, 400)), "not wholly inside")

    def test_touching_or_nested(self):
        self.check(profile().add_hole((20, 50), 10).add_hole((24, 50), 10), r"cutouts\[1\].*cutouts\[0\]")
        self.check(profile().add_hole((20, 50), 10).add_hole((20, 50), 10), "touches or overlaps")
        self.check(profile().add_inner(rectangle(60, 20, 90, 60)).add_hole((75, 40), 5), "touches or overlaps")

    def test_open_contour(self):
        self.check(profile().add_inner([
            {"type": "line", "start": (60, 20), "end": (70, 20)},
            {"type": "line", "start": (70, 20), "end": (70, 40)},
        ]), "not one closed contour")

    def test_two_contours_in_one_call(self):
        self.check(profile().add_inner(rectangle(60, 20, 70, 30) + rectangle(80, 20, 90, 30)),
                   "not one closed contour")

    def test_bad_numbers_leave_the_part_as_it_was(self):
        flat = profile()
        before = len(flat.entities)
        for center, diameter in (((20, 50), 0), ((20, 50), -1), ((20, 50), math.nan), ((math.inf, 50), 5)):
            with self.subTest(center=center, diameter=diameter), self.assertRaises(ValueError):
                flat.add_hole(center, diameter)
        with self.assertRaises(ValueError):
            flat.add_inner([])
        self.assertEqual((len(flat.entities), flat.cutouts), (before, []))


if __name__ == "__main__":
    unittest.main()
