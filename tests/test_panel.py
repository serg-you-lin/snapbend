"""
tests/test_panel.py
-------------------
`FlatSheet` and `BentPanel` (MAP.md D104, D105): the flat pattern of a base with
walls on its sides, the corner reliefs, the design errors it reports.
"""

import math
import tempfile
import unittest
import warnings
from pathlib import Path

import topo
import topo_dxf

from snapbend import (Bend, BentPanel, BentProfile, Calibration, FlatSheet, OblongRelief, PanelSide,
                      RoundRelief, Sheet, SquareRelief, Cone, Cylinder)

RELIEFS = (None, RoundRelief(), SquareRelief(), OblongRelief())


def rectangle(length, width):
    return [(0.0, 0.0), (length, 0.0), (length, width), (0.0, width)]


def polygon(n, side):
    radius = side / 2.0 / math.sin(math.pi / n)
    return [(radius * math.cos(math.tau * k / n), radius * math.sin(math.tau * k / n)) for k in range(n)]


def cluster(flat):
    result = flat.to_topo_result()
    assert len(result.clusters) == 1 and not result.warnings, result.warnings
    return result.clusters[0]


def quiet(panel):
    """Developed, failing on any warning."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return panel.develop()


class TestFlatSheet(unittest.TestCase):

    def test_the_outline_as_given(self):
        flat = FlatSheet(outline=rectangle(300, 200), thickness=2).develop()
        self.assertAlmostEqual(cluster(flat).area, 60000)
        self.assertEqual(flat.bends, [])

    def test_a_concave_outline_and_the_usual_features(self):
        shape = [(0, 0), (100, 0), (100, 50), (50, 50), (50, 100), (0, 100)]
        flat = FlatSheet(outline=shape, thickness=2).develop().chamfer_corners(10).add_hole((25, 25), 10)
        self.assertAlmostEqual(cluster(flat).outer.area, 7500 - 5 * 50 + 50, places=6)

    def test_every_generator_is_a_sheet_and_takes_names_only(self):
        for generator in (FlatSheet, BentPanel, BentProfile, Cone, Cylinder):
            self.assertTrue(issubclass(generator, Sheet))
            with self.assertRaises(TypeError):
                generator(1, 2)
        with self.assertRaises(TypeError):
            Bend(90)

    def test_refuses(self):
        for kwargs in (dict(outline=rectangle(10, 10), thickness=0),
                       dict(outline=[(0, 0), (1, 0)], thickness=1),
                       dict(outline=[(0, 0), (1, 0), (2, 0)], thickness=1)):
            with self.subTest(**kwargs), self.assertRaises(ValueError):
                FlatSheet(**kwargs).develop()


class TestSameAsProfile(unittest.TestCase):
    """A rectangular panel with walls on two opposite sides is a U."""

    def check(self, walls, thickness, bend, calibration="default"):
        """`walls`: (left, right) flange lists, centerline, from the base out."""
        left, right = walls
        base, width = 300.0, 120.0
        flanges = [*reversed(left), base, *right]
        profile = BentProfile(flanges=flanges, bends=[bend] * (len(flanges) - 1), thickness=thickness,
                              width=width, calibration=calibration).develop()
        sides = [None, PanelSide(flanges=right, bends=[bend] * len(right)),
                 None, PanelSide(flanges=left, bends=[bend] * len(left))]
        panel = quiet(BentPanel(outline=rectangle(base, width), sides=sides, thickness=thickness,
                                calibration=calibration))
        # the panel stays where its base is, the profile starts at 0
        shift = min(x for x, _ in panel.entities[0]["points"])
        moved = sorted((round(x - shift, 9), round(y, 9)) for x, y in panel.entities[0]["points"])
        self.assertEqual(moved, sorted((round(x, 9), round(y, 9)) for x, y in profile.entities[0]["points"]))

        def lines(flat, dx):
            return sorted(tuple(sorted((round(p[0] - dx, 9), round(p[1], 9)) for p in (e["start"], e["end"])))
                          for e in flat.entities if e["role"] == "bending")
        self.assertEqual(lines(panel, shift), lines(profile, 0.0))
        self.assertEqual(sorted(b.deduction for b in panel.bends), sorted(b.deduction for b in profile.bends))

    def test_u(self):
        for thickness in (1, 2, 3, 5):
            with self.subTest(thickness=thickness):
                self.check(([50.0], [80.0]), thickness, Bend(angle=90))

    def test_u_with_lips_is_a_c(self):
        self.check(([50.0, 20.0], [80.0, 25.0]), 2, Bend(angle=90))

    def test_explicit_radius_and_k(self):
        self.check(([50.0], [80.0]), 3, Bend(angle=90, radius=6, k_factor=0.42))

    def test_measured_calibration(self):
        measured = Calibration({"nome": "x", "cava_per_spessore": {"2": 16}, "misurati": [
            {"spessore": 2, "cava": 16, "angolo": 90, "accorciamento_esterno": 3.9}]})
        self.check(([50.0], [80.0]), 2, Bend(angle=90), measured)


class TestBox(unittest.TestCase):

    def test_outside_dimensions_come_back(self):
        flat = quiet(BentPanel.box(length=300, width=200, height=50, lip=20, thickness=2))
        # base, two walls and two lips on each axis: outside dimensions less four external deductions
        lost = sum(b.deduction + 2.0 for b in flat.bends[:4])
        self.assertAlmostEqual(flat.meta["flat_length"], 300 + 2 * 70 - lost, places=9)
        self.assertAlmostEqual(flat.meta["flat_width"], 200 + 2 * 70 - lost, places=9)
        self.assertEqual([round(f.external, 9) for f in flat.sides[0].flanges], [50, 20])

    def test_every_relief_gives_one_part_with_all_its_bends(self):
        for relief in RELIEFS:
            for lip, bends in ((None, 4), (20, 8)):
                for thickness in (1, 2, 5):
                    with self.subTest(relief=relief, lip=lip, thickness=thickness):
                        flat = quiet(BentPanel.box(length=300, width=200, height=50, lip=lip,
                                                   thickness=thickness, relief=relief))
                        self.assertEqual(len(cluster(flat).features("bending_lines")), bends)

    def test_round_relief_removes_a_disc_from_the_sharp_box(self):
        # with a gap that puts both feet on the crossing there is a clean three
        # quarters of a disc; here the walls start `off` beyond the bend lines
        sharp = cluster(BentPanel.box(length=300, width=200, height=50, thickness=2, relief=None).develop()).area
        cut = cluster(BentPanel.box(length=300, width=200, height=50, thickness=2,
                                    relief=RoundRelief(diameter=10)).develop()).area
        off = 2.0 - (2.0 / 2 + BentPanel.box(length=300, width=200, height=50, thickness=2)
                     .develop().bends[0].setback)
        # the void quarter: x > -off and y > -off, seen from the centre of the disc
        r = 5.0
        void = math.pi * r * r / 4 + 2 * (off * math.sqrt(r * r - off * off) / 2 + r * r * math.asin(off / r) / 2) + off * off
        self.assertAlmostEqual((sharp - cut) / 4, math.pi * r * r - void, places=6)

    def test_oblong_is_a_parabola_in_the_outer(self):
        flat = BentPanel.box(length=300, width=200, height=50, thickness=3,
                             relief=OblongRelief(width=6, depth=10)).develop()
        self.assertEqual([e["type"] for e in flat.entities if e["type"] in ("spline", "parabola")], ["parabola"] * 4)
        outer = cluster(flat).outer
        arches = [s for s in outer.segments if isinstance(s, topo.primitives.ParabolaSeg)]
        self.assertEqual(len(arches), 4)
        for arch in arches:
            # 6 wide where it is 10 deep: across² = 4·f·along
            self.assertAlmostEqual(math.dist(arch.vertex, arch.focus), 3 ** 2 / 10 / 4, places=9)
        self.assertEqual(sum(isinstance(s, topo.primitives.BSplineSeg) for s in outer.segments), 0)

    def test_oblong_written_and_read_back_keeps_its_area(self):
        flat = BentPanel.box(length=300, width=200, height=50, thickness=3, relief=OblongRelief()).develop()
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "box.dxf")
            flat.to_dxf(path, annotate=False)
            back = topo.heal(topo_dxf.load_dxf(path)).faces()
        self.assertAlmostEqual(back.clusters[0].area, cluster(flat).area, places=6)

    def test_oblong_takes_less_than_round_and_square(self):
        area = {type(r).__name__: cluster(BentPanel.box(length=300, width=200, height=50, thickness=3,
                                                        relief=r).develop()).area for r in RELIEFS}
        self.assertGreater(area["NoneType"], area["OblongRelief"])
        self.assertGreater(area["OblongRelief"], area["RoundRelief"])
        self.assertGreater(area["RoundRelief"], area["SquareRelief"])

    def test_a_wall_that_covers_is_as_long_as_the_box(self):
        sides = [PanelSide(flanges=[50], covers=k % 2 == 0) for k in range(4)]
        for relief in RELIEFS:
            with self.subTest(relief=relief):
                flat = quiet(BentPanel.from_external(outline=rectangle(300, 200), sides=sides, thickness=2,
                                                     short_margin=0.5, relief=relief))
                points = [p for e in flat.entities if e["role"] == "outer"
                          for p in (e.get("points") or [e[k] for k in ("start", "end") if k in e])]
                low, left = min(y for _, y in points), min(x for x, _ in points)
                # drawn on the base from (0, 0): the outer faces are there
                self.assertAlmostEqual(min(x for x, y in points if y == low), 0.0)
                self.assertAlmostEqual(max(x for x, y in points if y == low), 300.0)
                self.assertAlmostEqual(min(y for x, y in points if x == left), 2.5)
                self.assertEqual(len(cluster(flat).features("bending_lines")), 4)

    def walls_of(self, covers, **margins):
        """Length of the walls of sides 0 and 1 of a 300 x 200 box, 2 thick."""
        flat = quiet(BentPanel.from_external(
            outline=rectangle(300, 200), thickness=2, **margins,
            sides=[PanelSide(flanges=[50], covers=covers and k % 2 == 0) for k in range(4)]))
        points = [p for e in flat.entities if e["role"] == "outer"
                  for p in (e.get("points") or [e[k] for k in ("start", "end") if k in e])]
        low, right = min(y for _, y in points), max(x for x, _ in points)
        along_x = [x for x, y in points if abs(y - low) < 1e-9]
        along_y = [y for x, y in points if abs(x - right) < 1e-9]
        return [round(max(v) - min(v), 9) for v in (along_x, along_y)]

    def test_each_margin_moves_only_its_own_wall(self):
        self.assertEqual(self.walls_of(True), [300, 196])
        self.assertEqual(self.walls_of(True, short_margin=0.5), [300, 195])
        self.assertEqual(self.walls_of(True, cover_margin=0.5), [299, 196])
        self.assertEqual(self.walls_of(True, gap=0.5), [300, 196])
        # edge to edge no wall is short and none covers
        self.assertEqual(self.walls_of(False, short_margin=0.5, cover_margin=0.5), self.walls_of(False))

    def test_short_margin_of_a_lip(self):
        lengths = []
        for margin in (0.0, 0.5):
            flat = quiet(BentPanel.from_external(
                outline=rectangle(300, 200), thickness=2, short_margin=margin,
                sides=[PanelSide(flanges=[50, 20], lip="full" if k % 2 == 0 else "short")
                       for k in range(4)]))
            points = [p for e in flat.entities if e["role"] == "outer"
                      for p in (e.get("points") or [e[k] for k in ("start", "end") if k in e])]
            right = max(x for x, _ in points)
            edge = [y for x, y in points if abs(x - right) < 1e-9]
            lengths.append(max(edge) - min(edge))
        # 200 less the two lips of 20 it stops against, then 0.5 at each end
        self.assertAlmostEqual(lengths[0], 160.0, places=9)
        self.assertAlmostEqual(lengths[1], 159.0, places=9)

    def test_clockwise_outline_is_the_same_part(self):
        sides = [PanelSide(flanges=[40 + 10 * k]) if k != 2 else None for k in range(4)]
        outline = rectangle(300, 200)
        one = quiet(BentPanel.from_external(outline=outline, sides=sides, thickness=2))
        # reversed, side k runs between the points of side 2 - k
        other = quiet(BentPanel.from_external(outline=outline[::-1], thickness=2,
                                              sides=[sides[(2 - k) % 4] for k in range(4)]))
        self.assertAlmostEqual(cluster(one).area, cluster(other).area, places=6)
        for a, b in zip(cluster(one).outer.bbox, cluster(other).outer.bbox):
            self.assertAlmostEqual(a, b, places=9)

    def test_a_point_of_a_wall_on_the_flat(self):
        flat = quiet(BentPanel.box(length=300, width=200, height=50, thickness=2))
        side = flat.sides[0]
        x, y = side.point(x=30, distance=10, measured_from="end")
        self.assertAlmostEqual(x, 30)
        self.assertAlmostEqual(y, cluster(flat).outer.bbox[1] + 10)
        flat.add_hole((x, y), 6)
        self.assertEqual(len(cluster(flat).features("holes")), 1)


class TestOtherBases(unittest.TestCase):

    def test_polygons_with_walls_and_lips(self):
        for n in (3, 5, 6, 8):
            for relief in RELIEFS:
                for lip in ([], [15.0]):
                    with self.subTest(n=n, relief=relief, lip=bool(lip)):
                        flat = quiet(BentPanel.from_external(
                            outline=polygon(n, 120), thickness=2, relief=relief,
                            sides=[PanelSide(flanges=[40.0, *lip]) for _ in range(n)]))
                        self.assertEqual(len(cluster(flat).features("bending_lines")), n * (1 + len(lip)))

    def test_walls_on_some_sides_only(self):
        for n in (3, 4, 8):
            for relief in RELIEFS:
                with self.subTest(n=n, relief=relief):
                    sides = [PanelSide(flanges=[40.0]) if k < 2 else None for k in range(n)]
                    flat = quiet(BentPanel.from_external(outline=polygon(n, 120), sides=sides,
                                                         thickness=2, relief=relief))
                    self.assertEqual(len(cluster(flat).features("bending_lines")), 2)


class TestDesignErrors(unittest.TestCase):

    def lips(self, *kinds, width=200, depth=20.0):
        return BentPanel.from_external(
            outline=rectangle(300, width), thickness=2,
            sides=[PanelSide(flanges=[50.0, depth], lip=kind) for kind in kinds])

    def test_two_whole_lips_overlap(self):
        with self.assertWarnsRegex(UserWarning, "lip of side 0 and lip of side 1 overlap"):
            flat = self.lips("full", "full", "full", "full").develop()
        self.assertEqual(len(flat.warnings), 4)
        # 20 deep, less the 2 of the wall: 18 x 18 at each corner
        self.assertIn("(324.0 mm2", flat.warnings[0])
        self.assertIn("overlap", flat.meta["WARNING"])

    def test_one_short_or_both_mitred_do_not(self):
        for kinds in (("mitre",) * 4, ("full", "short", "full", "short"), ("short",) * 4):
            with self.subTest(kinds=kinds):
                self.assertEqual(quiet(self.lips(*kinds)).warnings, [])

    def test_lips_of_opposite_sides(self):
        # 200 wide, two lips of 110: they cross in the middle
        with self.assertWarnsRegex(UserWarning, "lip of side 0 and lip of side 2 overlap"):
            BentPanel.from_external(outline=rectangle(300, 200), thickness=2, sides=[
                PanelSide(flanges=[50.0, 110.0]), None, PanelSide(flanges=[50.0, 110.0]), None]).develop()

    def test_a_lip_over_a_lower_wall_is_fine_and_through_a_higher_one_is_not(self):
        def panel(height):
            return BentPanel.from_external(outline=rectangle(300, 100), thickness=2, sides=[
                PanelSide(flanges=[50.0, 120.0]), None, PanelSide(flanges=[height]), None])
        self.assertEqual(quiet(panel(40.0)).warnings, [])
        with self.assertWarnsRegex(UserWarning, "lip of side 0 and wall of side 2"):
            panel(60.0).develop()

    def test_refuses(self):
        wall = PanelSide(flanges=[50.0])
        cover = PanelSide(flanges=[50.0], covers=True)
        base = dict(outline=rectangle(300, 200), thickness=2, sides=[wall] * 4)
        cases = {
            "FlatSheet": dict(sides=[None] * 4),
            "3 given": dict(sides=[wall] * 3),
            "only one can": dict(sides=[cover] * 4),
            "convex": dict(outline=[(0, 0), (300, 0), (100, 50), (0, 200)]),
            "only bends at 90": dict(sides=[PanelSide(flanges=[50.0], bends=[Bend(angle=60)])] * 4),
            "too small": dict(relief=RoundRelief(diameter=0.1)),
            "whole height": dict(relief=RoundRelief(diameter=120)),
            "gap": dict(gap=-1),
            "short_margin": dict(short_margin=-1),
            "cover_margin": dict(cover_margin=math.nan),
            "a wall, or a wall and a lip": dict(sides=[PanelSide(flanges=[50.0, 20.0, 10.0])] * 4),
            "troppo corta": dict(sides=[PanelSide(flanges=[0.5])] * 4),
            "lip must be": dict(sides=[PanelSide(flanges=[50.0, 20.0], lip="mitred")] * 4),
            "inside_sum": dict(calibration="inside_sum"),
        }
        for message, change in cases.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                BentPanel(**{**base, **change}).develop()
        with self.assertRaisesRegex(ValueError, "too deep"):
            BentPanel.box(length=100, width=100, height=50, lip=60, thickness=2).develop()
        for bad in (0, -1, math.nan):
            with self.assertRaises(ValueError):
                RoundRelief(diameter=bad)


if __name__ == "__main__":
    unittest.main()
