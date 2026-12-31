"""
tests/flat/test_reliefs.py
--------------------------
Corner reliefs of a flat that was read: found, measured, replaced (MAP.md D113).
"""

import tempfile
import unittest
from pathlib import Path

import topo
import topo_dxf

from snapbend import BentPanel, OblongRelief, PanelSide, RoundRelief, SquareRelief
from snapbend.flat import add_hole, detect_flat, find_reliefs, replace_reliefs, trim_bending_lines, DashPattern

SHAPES = (RoundRelief(), SquareRelief(), OblongRelief())
T = 3.0


def box(relief, **options):
    return BentPanel.box(length=300, width=200, height=50, thickness=T, relief=relief, **options)


def read(panel):
    """Through a DXF without layers' help for the shape, as any cutting file."""
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "flat.dxf")
        panel.develop().to_dxf(path, annotate=False)
        return detect_flat(topo_dxf.load_dxf(path), features="all", thickness=T)


def drawn(*entities):
    return detect_flat(topo.load_geometry(list(entities)), features="all", thickness=T)


def line(p, q):
    return {"type": "line", "start": p, "end": q}


def picture(result):
    return [(c.area, [s.endpoints() for s in c.outer.segments],
             [(b.start, b.end, b.dashes) for b in c.features("bending_lines")]) for c in result.clusters]


def cross():
    """A tray with sharp corners: base 200 × 100, walls 40."""
    points = [(0, 0), (0, -40), (200, -40), (200, 0), (240, 0), (240, 100), (200, 100), (200, 140),
              (0, 140), (0, 100), (-40, 100), (-40, 0)]
    bends = [((0, 0), (200, 0)), ((200, 0), (200, 100)), ((200, 100), (0, 100)), ((0, 100), (0, 0))]
    return drawn({"type": "polygon", "points": points}, *(line(p, q) for p, q in bends))


class TestFind(unittest.TestCase):

    def test_shape_size_and_zone_of_a_box(self):
        zone = 3.122
        sizes = {"RoundRelief": ("diameter", 2 * zone), "SquareRelief": ("side", 2 * zone),
                 "OblongRelief": ("depth", 4.415)}
        for relief in SHAPES:
            with self.subTest(relief=relief):
                found = find_reliefs(read(box(relief)))
                self.assertEqual(len(found), 4)
                for corner in found:
                    self.assertIs(type(corner.shape), type(relief))
                    self.assertEqual(corner.problem, "")
                    self.assertAlmostEqual(corner.zone, zone, places=2)
                    name, size = sizes[type(relief).__name__]
                    self.assertAlmostEqual(getattr(corner.shape, name), size, places=2)

    def test_lips_are_not_corners_and_covering_walls_are(self):
        for options in ({"lip": 20}, {"gap": 0.5}):
            with self.subTest(options=options):
                self.assertEqual(len(find_reliefs(read(box(OblongRelief(), **options)))), 4)
        sides = [PanelSide(flanges=[50], covers=k % 2 == 0) for k in range(4)]
        panel = BentPanel.from_external(outline=[(0, 0), (300, 0), (300, 200), (0, 200)], sides=sides,
                                        thickness=T, relief=OblongRelief())
        self.assertEqual([type(c.shape) for c in find_reliefs(read(panel))], [OblongRelief] * 4)

    def test_sharp_corners(self):
        found = find_reliefs(cross())
        self.assertEqual(sorted(tuple(round(v, 6) + 0.0 for v in c.crossing) for c in found),
                         [(0, 0), (0, 100), (200, 0), (200, 100)])
        self.assertTrue(all(c.is_sharp and c.shape is None and not c.problem for c in found))

    def test_parallel_bends_have_no_corner(self):
        channel = drawn({"type": "polygon", "points": [(0, 0), (200, 0), (200, 100), (0, 100)]},
                        line((0, 30), (200, 30)), line((0, 70), (200, 70)))
        self.assertEqual(find_reliefs(channel), [])


class TestReplace(unittest.TestCase):

    def test_every_shape_becomes_the_box_generated_with_the_other(self):
        for old in SHAPES:
            for new in SHAPES:
                with self.subTest(old=old, new=new):
                    result, wanted = read(box(old)), read(box(new))
                    self.assertIs(replace_reliefs(result, new), result)
                    got, want = result.clusters[0], wanted.clusters[0]
                    self.assertAlmostEqual(got.area, want.area, places=2)
                    a, b = topo.to_shapely(got.outer), topo.to_shapely(want.outer)
                    self.assertLess(a.symmetric_difference(b).area, 0.05)
                    lengths = [sorted(x.length for x in c.features("bending_lines")) for c in (got, want)]
                    for p, q in zip(*lengths):
                        self.assertAlmostEqual(p, q, places=2)
                    self.assertEqual([w for w in result.warnings if w.code.startswith("relief")], [])

    def test_written_and_read_again(self):
        result = replace_reliefs(read(box(RoundRelief())), OblongRelief(width=4, depth=6))
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "changed.dxf")
            topo_dxf.to_dxf(result.result).saveas(path)
            again = detect_flat(topo_dxf.load_dxf(path), features="all")
        for corner in find_reliefs(again):
            self.assertAlmostEqual(corner.shape.width, 4, places=2)
            self.assertAlmostEqual(corner.shape.depth, 6, places=2)

    def test_a_rule_chooses_corner_by_corner(self):
        result = read(box(RoundRelief()))
        replace_reliefs(result, lambda c: OblongRelief(width=3) if c.crossing[0] < 150 else None)
        shapes = sorted((c.crossing[0] < 150, type(c.shape).__name__) for c in find_reliefs(result))
        self.assertEqual(shapes, [(False, "RoundRelief")] * 2 + [(True, "OblongRelief")] * 2)

    def test_a_sharp_corner_gets_one(self):
        result = replace_reliefs(cross(), RoundRelief(diameter=10))
        self.assertAlmostEqual(result.clusters[0].area, 44000 - 4 * 0.75 * 3.14159265 * 25, places=3)
        self.assertEqual(sorted(round(b.length, 6) for b in result.clusters[0].features("bending_lines")),
                         [90, 90, 190, 190])
        self.assertEqual([w.code for w in result.warnings if w.code.startswith("relief")],
                         ["relief-unchecked"] * 4)

    def test_smaller_than_before_warns_and_dashes_are_dropped(self):
        result = read(box(RoundRelief()))
        trim_bending_lines(result, DashPattern(head=10, tail=10, middle=5, n_middle=1))
        replace_reliefs(result, RoundRelief(diameter=4))
        self.assertEqual([w.code for w in result.warnings if w.code.startswith("relief")],
                         ["relief-smaller"] * 4)
        self.assertTrue(all(not b.dashes for b in result.clusters[0].features("bending_lines")))

    def test_refused_and_untouched(self):
        def beside_a_hole():
            return add_hole(read(box(RoundRelief())), (12, 12), 6)
        def nobody_said():
            flat = read(box(RoundRelief()))
            flat.thickness = None
            return flat
        cases = [(nobody_said, OblongRelief(), "thickness is not known"),
                 (cross, RoundRelief(), "zone is not known"),
                 (lambda: read(box(RoundRelief())), RoundRelief(diameter=120), "whole wall edge|cross itself"),
                 (beside_a_hole, RoundRelief(diameter=24), "another cut is in the way")]
        for build, relief, message in cases:
            with self.subTest(message=message):
                result = build()
                before = picture(result)
                with self.assertRaisesRegex(ValueError, message):
                    replace_reliefs(result, relief)
                self.assertEqual(picture(result), before)

    def test_a_wall_that_goes_on_beside_its_neighbour(self):
        # the left wall runs down past the base: its edge is parallel to its own bend
        result = drawn({"type": "polygon", "points": [
            (-40, -60), (-4, -60), (-4, 3), (3, 3), (3, -4), (0.5, -4), (0.5, -50), (100, -50),
            (100, 80), (-40, 80)]}, line((3, 0), (100, 0)), line((0, 3), (0, 80)))
        (corner,) = find_reliefs(result)
        self.assertIn("does not cross its own bend line", corner.problem)
        self.assertGreater(corner.zone, 2)
        before = picture(result)
        replace_reliefs(result, RoundRelief(diameter=8))   # one shape for all: this corner is left
        self.assertEqual([w.code for w in result.warnings if w.code.startswith("relief")], ["relief-kept"])
        with self.assertRaisesRegex(ValueError, "does not cross its own bend line"):
            replace_reliefs(result, lambda c: RoundRelief(diameter=8))   # asked for by a rule
        self.assertEqual(picture(result), before)


if __name__ == "__main__":
    unittest.main()
