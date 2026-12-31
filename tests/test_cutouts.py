"""
tests/test_cutouts.py
---------------------
Holes and inner contours added to a generated part (MAP.md D101):
`snapbend.add_hole(flat, )` / `add_inner()` on what `develop()` gives.
"""

import math
import tempfile
import unittest
from pathlib import Path

import ezdxf
import topo

from snapbend import Bend, BentProfile, Cone, Cylinder
from snapbend.flat import add_hole, add_inner


def profile(orientation="horizontal"):
    return BentProfile(flanges=[50, 80], bends=[Bend(angle=90, radius=3)],
                       thickness=2, width=200, orientation=orientation).develop()


def rectangle(x0, y0, x1, y1):
    return topo.geometry.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def layers(flat):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "part.dxf")
        flat.to_dxf(path, annotate=False)
        return sorted((e.dxftype(), e.dxf.layer) for e in ezdxf.readfile(path).modelspace())


class TestAdd(unittest.TestCase):

    def test_hole_removes_its_area_and_goes_on_the_hole_layer(self):
        flat = profile()
        full = flat.clusters[0].area
        self.assertIs(add_hole(flat, (20, 50), 10), flat)
        cluster = flat.clusters[0]
        self.assertAlmostEqual(full - cluster.area, math.pi * 25, places=6)
        self.assertEqual([h.diameter for h in cluster.features("holes")], [10])
        self.assertIn(("CIRCLE", "Hole"), layers(flat))

    def test_a_large_hole_stays_a_hole(self):
        cluster = add_hole(profile(), (85, 100), 40).clusters[0]
        self.assertEqual(len(cluster.features("holes")), 1)

    def test_inner_goes_on_the_inner_layer(self):
        flat = profile()
        full = flat.clusters[0].area
        add_inner(flat, rectangle(60, 20, 90, 60))
        self.assertAlmostEqual(full - flat.clusters[0].area, 1200, places=6)
        found = layers(flat)
        self.assertEqual(found.count(("LWPOLYLINE", "InnerContour")), 1)
        self.assertEqual(found.count(("LWPOLYLINE", "OuterContour")), 1)

    def test_inner_made_of_lines_and_arcs(self):
        slot = topo.geometry.stadium(30, 10, center=(80, 45))
        flat = profile()
        full = flat.clusters[0].area
        add_inner(flat, slot)
        self.assertAlmostEqual(full - flat.clusters[0].area,
                               200 + math.pi * 25, places=6)

    def test_position_of_a_flange_gives_the_hole_in_both_orientations(self):
        for orientation in ("horizontal", "vertical"):
            with self.subTest(orientation):
                flat = profile(orientation)
                u = flat.flanges[1].position(30)
                add_hole(flat, (u, 60) if orientation == "horizontal" else (60, u), 8)
                cluster = flat.clusters[0]
                self.assertEqual(len(cluster.features("holes")), 1)
                self.assertEqual(len(cluster.features("bending_lines")), 1)

    def test_a_hole_on_a_bend_is_the_callers_choice(self):
        flat = profile()
        add_hole(flat, (flat.bends[0].position, 50), 10)
        self.assertEqual(len(flat.clusters[0].features("holes")), 1)

    def test_cone_and_cylinder(self):
        cone = Cone(top_outer_diameter=200, bottom_outer_diameter=150, height=100, thickness=2).develop()
        radius = (cone.meta["inner_radius"] + cone.meta["outer_radius"]) / 2
        cylinder = Cylinder(outer_diameter=150, height=500, thickness=2).develop()
        for flat, center in ((cone, (0, radius)), (cylinder, (100, 100))):
            with self.subTest(flat.label):
                add_hole(flat, center, 20)
                self.assertEqual(len(flat.clusters[0].features("holes")), 1)


class TestRefused(unittest.TestCase):
    """At once, with the part as it was: nothing wrong ever reaches the file."""

    def check(self, message, operation, *arguments, on=None):
        flat = on or profile()
        before = flat.clusters[0].area
        with self.assertRaisesRegex(ValueError, message):
            operation(flat, *arguments)
        self.assertEqual(flat.clusters[0].area, before)

    def test_not_inside_the_part(self):
        for name, x in (("outside", 300), ("across the edge", 0), ("tangent", 5)):
            with self.subTest(name):
                self.check("not wholly inside", add_hole, (x, 50), 10)
        self.check("not wholly inside", add_inner, rectangle(0, 20, 10, 60))
        self.check("not wholly inside", add_inner, rectangle(-50, -50, 400, 400))

    def test_touching_or_nested(self):
        self.check("touches or overlaps", add_hole, (24, 50), 10, on=add_hole(profile(), (20, 50), 10))
        self.check("touches or overlaps", add_hole, (20, 50), 10, on=add_hole(profile(), (20, 50), 10))
        self.check("touches or overlaps", add_hole, (75, 40), 5, on=add_inner(profile(), rectangle(60, 20, 90, 60)))

    def test_not_one_closed_contour(self):
        for contour in ([], rectangle(60, 20, 70, 30)[:2], rectangle(60, 20, 70, 30) + rectangle(80, 20, 90, 30)):
            self.check("not one closed contour", add_inner, contour)

    def test_bad_numbers(self):
        for center, diameter in (((20, 50), 0), ((20, 50), -1), ((20, 50), math.nan), ((math.inf, 50), 5)):
            with self.subTest(center=center, diameter=diameter):
                self.check("", add_hole, center, diameter)


if __name__ == "__main__":
    unittest.main()
