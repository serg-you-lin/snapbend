"""
tests/flat/test_bend_openings.py
--------------------------------
Openings on the bend line beside the cuts too near it (MAP.md D114).
"""

import math
import tempfile
import unittest
from pathlib import Path

import topo
import topo_dxf

from snapbend import Calibration
from snapbend.flat import (
    LAYERS, ROLE_STYLES, BendOpening, describe_features, detect_flat, find_near_cuts, open_bends,
)

T = 3.0


def part(*holes, bends=(((0, 0), (200, 0)),), windows=(), turn=0.0, angle=90, **sheet):
    """A 200 × 100 plate, bend along the middle (y = 0); holes are (x, y, diameter)."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(p):
        return p[0] * c - p[1] * s, p[0] * s + p[1] * c

    def polygon(points):
        return {"type": "polygon", "points": [at(p) for p in points]}

    return detect_flat(topo.load_geometry([
        polygon([(0, -50), (200, -50), (200, 50), (0, 50)]),
        *(polygon(w) for w in windows),
        *({"type": "circle", "center": at((x, y)), "radius": d / 2} for x, y, d in holes),
        *({"type": "line", "start": at(a), "end": at(b), "role": "bending"} for a, b in bends),
    ]), features="all", **{"thickness": T, **sheet}).set_bends(angle)


def openings(result):
    return result.clusters[0].inners


def box(contour):
    x0, y0, x1, y1 = topo.to_shapely(contour).bounds
    return x0, y0, x1, y1


def codes(result):
    return [w.code for w in result.warnings if "bend" in w.code or w.code.startswith("cut-")]


class TestFind(unittest.TestCase):

    def test_distance_from_the_calibration(self):
        # r = t = 3, K DIN 0.325: half the bent zone is pi/4 * (3 + 0.975) = 3.122, plus 2t
        standard = Calibration.load("default")
        self.assertAlmostEqual(standard.min_cut_distance(3.0), 9.122, places=3)
        self.assertLess(standard.min_cut_distance(3.0, 45.0), 9.122)
        shop = Calibration({"nome": "x", "cava_per_spessore": {"3": 30}, "k_per_materiale": {"acciaio": 0.4}})
        with self.assertRaisesRegex(ValueError, "material"):
            shop.min_cut_distance(3.0)
        self.assertAlmostEqual(shop.min_cut_distance(3.0, material="acciaio"), math.pi / 4 * (5 + 1.2) + 6, places=6)
        measured = Calibration({"nome": "x", "cava_per_spessore": {"3": 18}, "misurati": [
            {"spessore": 3, "cava": 18, "angolo": 90, "accorciamento_esterno": 5.0}]})
        self.assertAlmostEqual(measured.min_cut_distance(3.0), (2 * 4.5 - 2.0) / 2 + 6, places=6)

    def test_border_to_line_not_centre(self):
        result = part((50, 12, 10), (100, 14, 10), (150, -13, 10))   # 7, exactly 9, 8
        found = find_near_cuts(result, min_distance=9)
        self.assertEqual([round(n.distance, 2) for n in found], [7.0, 8.0])

    def test_the_caller_sets_the_distance(self):
        result = part((50, 12, 10))
        self.assertEqual(find_near_cuts(result, min_distance=6), [])
        self.assertEqual(len(find_near_cuts(result, min_distance=7.5)), 1)
        self.assertEqual(len(find_near_cuts(result)), 1)
        self.assertEqual(find_near_cuts(result, min_distance=3), [])

    def test_the_widest_part_counts(self):
        # a triangle, tip at 5 mm from the line, 80 wide at the far side
        result = part(windows=[[(100, 5), (140, 45), (60, 45)]])
        (n,) = find_near_cuts(result)
        self.assertAlmostEqual(math.dist(n.start, n.end), 80.0, places=6)

    def test_a_cut_across_the_line_is_not_listed(self):
        self.assertEqual(find_near_cuts(part((50, 2, 10))), [])

    def test_wrong_measures(self):
        with self.assertRaises(ValueError):
            find_near_cuts(part((50, 12, 10), thickness=0))
        with self.assertRaises(ValueError):
            find_near_cuts(part((50, 12, 10)), min_distance=-1)
        with self.assertRaises(ValueError):
            part(angle=180)

    def test_the_angle_of_the_bend_counts(self):
        # 7.04 mm at 30 degrees, 9.12 at 90: a hole 8 from the line is near only the second
        for angle, found in ((30, 0), (90, 1)):
            self.assertEqual(len(find_near_cuts(part((50, 13, 10), angle=angle))), found)

    def test_what_nobody_said_is_asked(self):
        doc = topo.load_segments([*topo.geometry.rectangle(200, 100), *topo.geometry.circle(10, center=(10, 5))])
        self.assertEqual(find_near_cuts(detect_flat(doc, features="all")), [])     # no bend, nothing to ask
        for unknown, name in (({"thickness": None}, "thickness"), ({"angle": None}, "set_bends")):
            flat = part((50, 12, 10), **{**unknown, "angle": 90})
            if name == "set_bends":
                for line in flat.bending_lines:
                    line.bend = None
            with self.assertRaisesRegex(ValueError, name):
                find_near_cuts(flat)
            self.assertEqual(len(find_near_cuts(flat, min_distance=9)), 1)


class TestOpen(unittest.TestCase):

    def test_none_cuts_nothing(self):
        result = open_bends(part((50, 10, 10)))
        self.assertEqual(openings(result), [])
        self.assertEqual(codes(result), ["cut-near-bend"])

    def test_straight_sides_as_long_as_the_hole_is_wide(self):
        for shape, past in (("stadium", 0.5), ("rectangle", 0.0)):
            result = open_bends(part((50, 10, 10)), BendOpening(shape))
            (cut,) = openings(result)
            for got, expected in zip(box(cut), (45 - past, -0.5, 55 + past, 0.5)):
                self.assertAlmostEqual(got, expected, places=3)
            sides = [s for s in cut.segments if isinstance(s, topo.primitives.LineSeg)]
            self.assertAlmostEqual(max(math.dist(s.start, s.end) for s in sides), 10.0, places=3)
            self.assertEqual(topo.geometry.contour_shape(cut.segments).kind.value, shape)
            self.assertEqual(codes(result), [])

    def test_width_table(self):
        standard = Calibration.load("default")
        for thickness, width in ((0.5, 1.0), (3.0, 1.0), (4.0, 1.2), (6.0, 1.6), (8.0, 2.0), (25.0, 4.4)):
            self.assertAlmostEqual(standard.opening_width(thickness), width)
        self.assertEqual(Calibration({"nome": "no table"}).opening_width(4.0), 1.2)
        shop = Calibration({"nome": "x", "varco_per_spessore": {"6": 2, "10": 3}, "cava_per_spessore": {}})
        self.assertEqual((shop.opening_width(3), shop.opening_width(10)), (2.0, 3.0))
        result = open_bends(part((50, 10, 10), calibration=shop), BendOpening())
        self.assertAlmostEqual(box(openings(result)[0])[3], 1.0, places=6)

    def test_sizes_from_the_caller(self):
        result = open_bends(part(windows=[[(40, 5), (60, 5), (60, 30), (40, 30)]]),
                            BendOpening("rectangle", width=1, overhang=2))
        for got, expected in zip(box(openings(result)[-1]), (38, -0.5, 62, 0.5)):
            self.assertAlmostEqual(got, expected, places=6)

    def test_the_bend_line_is_cut_at_the_opening(self):
        for shape, past in (("stadium", 0.5), ("rectangle", 0.0)):
            result = part((50, 10, 10), (150, 10, 10), (100, 0, 10))
            before = len(result.clusters[0].features("bending_lines"))
            open_bends(result, BendOpening(shape))
            lines = result.clusters[0].features("bending_lines")
            self.assertEqual(len(lines), before + 2)
            ends = sorted(x for b in lines for x in (b.start[0], b.end[0]))
            for x in (45 - past, 55 + past, 145 - past, 155 + past):
                self.assertTrue(any(abs(x - e) < 1e-3 for e in ends), (x, ends))
            for b in lines:
                self.assertAlmostEqual(b.length, math.dist(b.start, b.end))
            self.assertEqual(describe_features(result.clusters[0])["bending_lines"], 1)

    def test_no_opening_no_cut_line(self):
        for hole, opening in (((50, 10, 10), None), ((50, 5.4, 10), BendOpening())):
            result = part(hole)
            before = result.clusters[0].features("bending_lines")[0]
            open_bends(result, opening)
            self.assertEqual(result.clusters[0].features("bending_lines"), [before])

    def test_slanted_bend(self):
        straight = open_bends(part((50, 10, 10)), BendOpening())
        turned = open_bends(part((50, 10, 10), turn=33), BendOpening())
        self.assertAlmostEqual(openings(straight)[0].area, openings(turned)[0].area, places=2)
        self.assertEqual(codes(turned), [])

    def test_neighbours_and_both_sides_become_one(self):
        result = open_bends(part((50, 10, 10), (61.5, 10, 10), (50, -10, 10), (150, 10, 10)),
                            BendOpening())
        self.assertEqual(len(openings(result)), 2)

    def test_only_those_asked_for(self):
        result = part((50, 10, 10), (150, 10, 10))
        near = [n for n in find_near_cuts(result) if n.start[0] > 100]
        open_bends(result, BendOpening(), at=near)
        self.assertEqual(len(openings(result)), 1)
        self.assertGreater(box(openings(result)[0])[0], 100)

    def test_no_room_is_said(self):
        # past the side of the part
        result = open_bends(part((5.2, 10, 10)), BendOpening())
        self.assertEqual(openings(result), [])
        self.assertEqual(codes(result), ["bend-opening-skipped"])

    def test_twice_is_once(self):
        result = open_bends(part((50, 10, 10)), BendOpening())
        open_bends(result, BendOpening())
        self.assertEqual(len(openings(result)), 1)
        self.assertEqual(codes(result), [])

    def test_through_a_dxf(self):
        result = open_bends(part((50, 10, 10)), BendOpening())
        self.assertTrue(result.is_valid)
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "part.dxf")
            topo_dxf.to_dxf(result.result, role_styles=ROLE_STYLES, layers=LAYERS, allow_invalid=False).saveas(path)
            again = detect_flat(topo_dxf.load_dxf(path), features="all")
        self.assertEqual(len(openings(again)), 1)
        self.assertEqual(describe_features(again.clusters[0])["bending_lines"], 1)
        self.assertEqual(find_near_cuts(again, min_distance=9.12), [])


class TestTouching(unittest.TestCase):
    """The opening would touch the cut it is for: 1 mm wide, so nearer than 0.5."""

    def test_only_said(self):
        result = open_bends(part((50, 5.4, 10)), BendOpening())
        self.assertEqual(codes(result), ["cut-touches-opening"])
        self.assertEqual(result.clusters[0].features("holes")[0].center, (50, 5.4))
        self.assertEqual(openings(result), [])

    def test_a_hole_moved_onto_the_line(self):
        for y in (5.4, -5.4):
            result = open_bends(part((50, y, 10), (150, 10, 10)), BendOpening(), move_touching=True)
            moved, other = result.clusters[0].features("holes")
            self.assertAlmostEqual(moved.center[0], 50, places=6)
            self.assertAlmostEqual(moved.center[1], math.copysign(5, y), places=6)
            self.assertAlmostEqual(moved.segments[0].center[1], moved.center[1], places=9)
            self.assertEqual(other.center, (150, 10))
            self.assertEqual(len(openings(result)), 1)      # the other hole has its opening
            self.assertEqual(codes(result), ["cut-moved"])

    def test_a_window_moved_cuts_the_line(self):
        result = part(windows=[[(40, 0.3), (60, 0.3), (60, 30), (40, 30)]])
        open_bends(result, BendOpening(), move_touching=True)
        self.assertEqual(codes(result), ["cut-moved"])
        for got, expected in zip(box(openings(result)[0]), (40, 0, 60, 29.7)):
            self.assertAlmostEqual(got, expected, places=6)
        ends = sorted((b.start[0], b.end[0]) for b in result.clusters[0].features("bending_lines"))
        for got, expected in zip(sum(ends, ()), (0, 40, 60, 200)):
            self.assertAlmostEqual(got, expected, places=6)
        self.assertEqual(describe_features(result.clusters[0])["bending_lines"], 1)
        self.assertEqual(find_near_cuts(result), [])
        self.assertTrue(result.is_valid)

    def test_slanted(self):
        result = open_bends(part((50, 5.4, 10), turn=33), BendOpening(), move_touching=True)
        (hole,) = result.clusters[0].features("holes")
        a = math.radians(33)
        self.assertAlmostEqual(-hole.center[0] * math.sin(a) + hole.center[1] * math.cos(a), 5.0, places=5)

    def test_a_countersink_counts_with_its_outer_diameter(self):
        result = part((50, 6.4, 6), (50, 6.4, 12))
        (hole,) = result.clusters[0].features("holes")
        self.assertEqual(hole.outer_diameter, 12)
        self.assertIs(find_near_cuts(result)[0].cut, hole)
        open_bends(result, BendOpening(), move_touching=True)
        (hole,) = result.clusters[0].features("holes")
        self.assertAlmostEqual(hole.center[1], 6.0, places=6)
        self.assertEqual((hole.diameter, hole.outer_diameter), (6, 12))

    def test_no_room_to_move(self):
        # the triangle below the line has its tip where the hole would arrive
        result = part((50, 5.4, 10), windows=[[(50, 0.2), (60, -20), (40, -20)]])
        open_bends(result, BendOpening(), move_touching=True)
        self.assertEqual(result.clusters[0].features("holes")[0].center, (50, 5.4))
        self.assertEqual(codes(result), ["cut-touches-opening"])

    def test_only_the_one_asked_for_moves(self):
        result = part((50, 5.4, 10), (150, 5.4, 10))
        near = [n for n in find_near_cuts(result) if n.start[0] > 100]
        open_bends(result, BendOpening(), at=near, move_touching=True)
        self.assertEqual([round(h.center[1], 6) for h in result.clusters[0].features("holes")], [5.4, 5.0])


if __name__ == "__main__":
    unittest.main()
