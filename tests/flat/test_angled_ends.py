"""
tests/flat/test_angled_ends.py
------------------------------
Openings where a bend meets the outline at an angle (MAP.md D118).
"""

import math
import tempfile
import unittest
from pathlib import Path

import topo
import topo_dxf

from snapbend import BentPanel, Calibration
from snapbend.flat import (
    LAYERS, ROLE_STYLES, BendOpening, describe_features, detect_flat, find_angled_ends, open_angled_ends,
)

T = 3.0
DIE = {"v_opening": 18}     # half of it 9

# a base 40 high over the bend (y = 0), the flange below comes in at 30/50 on the left, 45° on the right
FRAME = [(0, 0), (50, -30), (270, -30), (300, 0), (300, 40), (0, 40)]


def part(points=FRAME, bend=((0, 0), (300, 0)), holes=(), turn=0.0, **sheet):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(p):
        return p[0] * c - p[1] * s, p[0] * s + p[1] * c

    return detect_flat(topo.load_geometry([
        {"type": "polygon", "points": [at(p) for p in points]},
        {"type": "line", "start": at(bend[0]), "end": at(bend[1]), "role": "bending"},
        *({"type": "circle", "center": at((x, y)), "radius": d / 2} for x, y, d in holes),
    ]), features="all", **{"thickness": T, **sheet})


def codes(result):
    return [w.code for w in result.warnings if w.code.startswith("bend-")]


class TestFind(unittest.TestCase):

    def check(self, ends, *expected):
        got = sorted((round(e.length, 3), round(e.angle, 2)) for e in ends)
        self.assertEqual(got, sorted(expected))

    def test_the_drawing_of_a_frame(self):
        left = 90 + math.degrees(math.atan(30 / 50))
        for turn in (0, 33, 180):
            self.check(find_angled_ends(part(turn=turn), **DIE), (15.0, round(left, 2)), (9.0, 135.0))

    def test_same_with_the_flange_above(self):
        flipped = [(x, -y) for x, y in FRAME]
        self.assertEqual(sorted(round(e.length, 3) for e in find_angled_ends(part(flipped), **DIE)), [9.0, 15.0])

    def test_the_die(self):
        shop = Calibration({"nome": "x", "cava_per_spessore": {"3": 24}})
        # the caller's, then that of the bend, then the calibration for the thickness
        of_the_bend = part(calibration=shop).set_bends(90, cava=16)
        for ends, length in ((find_angled_ends(of_the_bend, v_opening=12), 6.0),
                             (find_angled_ends(of_the_bend), 8.0),
                             (find_angled_ends(part(calibration=shop)), 12.0)):
            self.assertAlmostEqual(min(e.length for e in ends), length, places=6)

    def test_no_die_nothing(self):
        self.assertEqual(find_angled_ends(part()), [])
        result = part()
        area = result.clusters[0].outer.area
        open_angled_ends(result, BendOpening())
        self.assertEqual(result.clusters[0].outer.area, area)
        self.assertIn("die-unknown", [w.code for w in result.warnings])

    def test_both_sides_coming_in(self):
        ends = find_angled_ends(part([(0, 0), (30, -30), (270, -30), (300, 0), (240, 30), (60, 30)]), **DIE)
        self.assertEqual([round(e.length, 3) for e in ends], [18.0, 18.0])     # the longer of the two

    def test_a_corner_a_little_off_the_line(self):
        moved = [(0, 2), (50, -28), (270, -28), (300, 2), (300, 40), (0, 40)]
        ends = find_angled_ends(part(moved, ((3.3333, 0), (298, 0))), **DIE)
        self.assertEqual(len(ends), 2)

    def test_straight_across_is_not_listed(self):
        rectangle = [(0, -30), (300, -30), (300, 40), (0, 40)]
        slanted = [(-30, -30), (270, -30), (340, 40), (40, 40)]
        self.assertEqual(find_angled_ends(part(rectangle), **DIE), [])
        self.assertEqual(find_angled_ends(part(slanted), **DIE), [])

    def test_nothing_on_a_box(self):
        flat = BentPanel.box(length=300, width=200, height=50, thickness=T).develop()
        self.assertEqual(find_angled_ends(flat, **DIE), [])

    def test_a_flange_shorter_than_the_die(self):
        ends = find_angled_ends(part([(0, 0), (5, -5), (295, -5), (300, 0), (300, 40), (0, 40)]), **DIE)
        self.assertEqual([round(e.length, 3) for e in ends], [5.0, 5.0])

    def test_wrong_measures(self):
        with self.assertRaises(ValueError):
            find_angled_ends(part(), v_opening=-1)
        with self.assertRaises(ValueError):
            find_angled_ends(part(thickness=0))


class TestOpen(unittest.TestCase):

    def test_none_cuts_nothing(self):
        result = part()
        area = result.clusters[0].outer.area
        open_angled_ends(result, **DIE)
        self.assertEqual(result.clusters[0].outer.area, area)
        self.assertEqual(codes(result), ["bend-end-angled"] * 2)

    def test_the_cut(self):
        for shape, tip in (("rectangle", 0.0), ("stadium", 0.5)):
            for turn in (0, 33):
                result = part(turn=turn)
                before = topo.to_shapely(result.clusters[0].outer)
                open_angled_ends(result, BendOpening(shape), **DIE)
                self.assertEqual(codes(result), [])
                self.assertTrue(result.is_valid)
                gone = before.difference(topo.to_shapely(result.clusters[0].outer))
                # 1 mm wide, less the corner of the slanted side below the line
                round_end = math.pi * 0.5 ** 2 / 2 if tip else 0.0
                expected = (15 + 9) * 1.0 + 2 * round_end - 0.5 ** 2 * (50 / 30) / 2 - 0.5 ** 2 / 2
                self.assertAlmostEqual(gone.area, expected, places=2)
                (bend,) = result.clusters[0].features("bending_lines")
                self.assertAlmostEqual(bend.length, 300 - 15 - 9 - 2 * tip, places=5)

    def test_the_caller_chooses_by_angle(self):
        result = part()
        near_45 = [e for e in find_angled_ends(result, **DIE) if abs(e.angle - 135) < 1]
        open_angled_ends(result, BendOpening(), **DIE, at=near_45)
        (bend,) = result.clusters[0].features("bending_lines")
        self.assertAlmostEqual(bend.length, 300 - 9.5, places=5)

    def test_a_hole_in_the_way(self):
        result = open_angled_ends(part(holes=[(12, 3, 6)]), BendOpening(), **DIE)
        self.assertEqual(codes(result), ["bend-opening-skipped"])

    def test_twice_is_once(self):
        for shape in ("stadium", "rectangle"):
            result = open_angled_ends(part(), BendOpening(shape), **DIE)
            area = result.clusters[0].outer.area
            open_angled_ends(result, BendOpening(shape), **DIE)
            self.assertAlmostEqual(result.clusters[0].outer.area, area, places=9)

    def test_real_drawings(self):
        data = Path(__file__).resolve().parent.parent / "data" / "flat" / "golden"
        for name, count in (("lineette_bastarde.dxf", 4), ("Linee_piegatura.dxf", 14)):
            result = detect_flat(topo_dxf.load_dxf(str(data / name)), features="all", thickness=T)
            bends = [describe_features(c)["bending_lines"] for c in result.clusters]
            self.assertEqual(len(find_angled_ends(result, **DIE)), count)
            open_angled_ends(result, BendOpening(), **DIE)
            self.assertEqual(codes(result), [])
            self.assertTrue(result.is_valid)
            self.assertEqual([describe_features(c)["bending_lines"] for c in result.clusters], bends)

    def test_through_a_dxf(self):
        result = open_angled_ends(part(), BendOpening(), **DIE)
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "part.dxf")
            topo_dxf.to_dxf(result.result, role_styles=ROLE_STYLES, layers=LAYERS, allow_invalid=False).saveas(path)
            again = detect_flat(topo_dxf.load_dxf(path), features="all")
        self.assertAlmostEqual(again.clusters[0].outer.area, result.clusters[0].outer.area, places=3)
        self.assertEqual(describe_features(again.clusters[0])["bending_lines"], 1)


if __name__ == "__main__":
    unittest.main()
