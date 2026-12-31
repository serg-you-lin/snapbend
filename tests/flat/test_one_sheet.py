"""
tests/flat/test_one_sheet.py
----------------------------
One flat piece (MAP.md D119): made by a recipe, or written to DXF and read
again, every operation gives the same.
"""

import tempfile
import unittest
from pathlib import Path

import topo
import topo_dxf

from snapbend import Bend, BentPanel, BentProfile, Calibration, OblongRelief, RoundRelief
from snapbend.flat import (
    BendOpening, FlatSheet, add_hole, add_inner, chamfer_corners, change_length, detect_flat,
    open_angled_ends, open_bends, replace_reliefs, round_corners, trim_bending_lines, widen_gaps,
    DashPattern,
)

T = 3.0


def profile(**options):
    return BentProfile(flanges=[50, 80], bends=[Bend(angle=90, radius=3)], thickness=T, width=200, **options)


def box():
    return BentPanel.box(length=300, width=200, height=50, thickness=T, relief=RoundRelief())


def reread(flat, **sheet):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "part.dxf")
        flat.to_dxf(path, annotate=False)
        return detect_flat(topo_dxf.load_dxf(path), features="all", **sheet)


def notes(flat):
    with tempfile.TemporaryDirectory() as folder:
        drawing = flat.to_dxf(str(Path(folder) / "part.dxf"))
    return [t.dxf.text for t in drawing.modelspace().query("TEXT")]


class TestSameEitherWay(unittest.TestCase):

    def check(self, recipe, operation):
        made = recipe.develop()
        bend = made.bends[0]
        read = reread(made, thickness=T).set_bends(90, radius=bend.radius, k_factor=bend.k_factor)
        for flat in (made, read):
            self.assertIs(operation(flat), flat)
            self.assertTrue(flat.is_valid)
        a, b = made.clusters[0], read.clusters[0]
        self.assertAlmostEqual(a.area, b.area, places=2)
        difference = topo.to_shapely(a.outer).symmetric_difference(topo.to_shapely(b.outer))
        self.assertLess(difference.area, 0.05)
        self.assertEqual((len(a.inners), len(a.features("holes"))), (len(b.inners), len(b.features("holes"))))
        lengths = [sorted(line.length for line in flat.bending_lines) for flat in (made, read)]
        self.assertEqual(len(lengths[0]), len(lengths[1]))
        for one, other in zip(*lengths):
            self.assertAlmostEqual(one, other, places=2)
        self.assertEqual(sorted(w.code for w in made.warnings), sorted(w.code for w in read.warnings))

    def test_every_operation(self):
        line = profile().develop().bending_lines[0]
        x = line.start[0]
        width = profile().develop().meta["total_length"]
        operations = {
            "hole": lambda f: add_hole(f, (20, 50), 9),
            "inner": lambda f: add_inner(f, topo.geometry.rectangle(20, 30, center=(20, 60))),
            "chamfer": lambda f: chamfer_corners(f, 10, [(0, 0), (width, 200)]),
            "round": lambda f: round_corners(f, 10, [(0, 0)]),
            "length": lambda f: change_length(f, (0, 120), (width, 120), 25),
            "length on the bend": lambda f: change_length(f, line.start, line.end, 5),
            "gaps": lambda f: widen_gaps(f, 2),
            "trim": lambda f: trim_bending_lines(f, DashPattern(head=15, tail=15)),
            "openings": lambda f: open_bends(add_hole(f, (x + 10, 100), 10), BendOpening()),
            "ends": lambda f: open_angled_ends(f, BendOpening(), v_opening=18),
        }
        for name, operation in operations.items():
            with self.subTest(name):
                self.check(profile(), operation)

    def test_reliefs(self):
        self.check(box(), lambda f: replace_reliefs(f, OblongRelief()))


class TestWhatIsKnown(unittest.TestCase):

    def test_a_drawing_says_nothing_of_the_sheet(self):
        flat = reread(profile(material="S235").develop())
        self.assertEqual((flat.thickness, flat.material, flat.bends), (None, None, []))
        self.assertTrue(all(line.bend is None for line in flat.bending_lines))
        self.assertEqual(notes(flat), [])

    def test_header_with_what_the_caller_said(self):
        flat = reread(profile().develop(), thickness=T, material="S235", label="lid").set_bends(90, radius=3)
        text = notes(flat)
        self.assertEqual(text[0], "LID")
        for part in ("thickness = 3.000", "material = S235", "90.00"):
            self.assertTrue(any(part in line for line in text), (part, text))

    def test_the_bends_of_a_recipe_are_on_their_lines(self):
        flat = BentProfile(flanges=[50, 80, 40], bends=[Bend(angle=90), Bend(angle=45)],
                           thickness=2, width=100).develop()
        by_place = sorted(flat.bending_lines, key=lambda line: line.start[0])
        self.assertEqual([line.bend.angle for line in by_place], [90, 45])
        for line, bend in zip(by_place, flat.bends):
            self.assertIs(line.bend, bend)

    def test_strokes_of_one_bend_share_what_is_known(self):
        flat = profile().develop()
        x = flat.bending_lines[0].start[0]
        read = reread(open_bends(add_hole(flat, (x + 10, 100), 10), BendOpening()))
        read.set_bends(60)
        self.assertGreaterEqual(len(read.bending_lines), 2)
        self.assertEqual(len(read.bends), 1)
        self.assertEqual(read.bends[0].angle, 60)

    def test_set_bends_on_some_lines(self):
        read = reread(BentProfile(flanges=[50, 80, 40], bends=[Bend(angle=90)] * 2, thickness=2, width=100).develop())
        one, other = read.bending_lines
        read.set_bends(30, lines=[one])
        self.assertEqual((one.bend.angle, other.bend), (30, None))

    def test_from_outline_and_quantity(self):
        with self.assertRaises(ValueError):
            FlatSheet.from_outline([(0, 0), (10, 0), (10, 10)], quantity=0)
        flat = FlatSheet.from_outline([(0, 0), (10, 0), (10, 10)])
        self.assertIsNone(flat.thickness)


class TestNothingStaleAfterALengthChange(unittest.TestCase):

    def test_away_from_the_bend(self):
        flat = profile().develop()
        deduction = flat.bends[0].deduction
        end = flat.meta["total_length"]
        change_length(flat, (end - 10, 0), (end - 10, 200), 7)
        self.assertEqual((flat.flanges, flat.sides), ([], []))
        self.assertEqual(flat.meta, {"length_changed": [7]})
        self.assertIsNone(flat.bends[0].position)
        self.assertEqual(flat.bends[0].deduction, deduction)

    def test_on_the_bend(self):
        flat = profile(calibration=Calibration.load("default")).develop()
        line = flat.bending_lines[0]
        change_length(flat, line.start, line.end, 7)
        (bend,) = flat.bends
        self.assertEqual((bend.rule, bend.angle, bend.k_factor, bend.deduction), ("changed", 90, None, None))
        self.assertIs(flat.bending_lines[0].bend, bend)
        self.assertTrue(notes(flat))


if __name__ == "__main__":
    unittest.main()
