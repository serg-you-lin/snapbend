"""
tests/flat/test_view_model_svg.py
---------------------------------
(arrivato da topo tests/unit/test_view_model_svg.py, topo MAP.md D88)
to_view_model()/to_svg() di topo sulla lettura di snapbend: fori, pieghe e
incisioni arrivano sotto `features` (topo D90).
"""

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import topo
import topo_dxf
from snapbend.flat import ROLE_STYLES, detect_flat

EXAMPLES = Path(__file__).resolve().parents[1] / "data" / "flat"
MULTI_PART   = EXAMPLES / "golden" / "example_4_polylines.dxf"
SPECIAL      = EXAMPLES / "rect_with_special_layers.dxf"
MULTIFEATURE = EXAMPLES / "Multifeature.dxf"

SPECIAL_LM = {"Piega": "bending", "bend": "bending", "MARK": "engrave",
              "special": "engrave", "Filettati": "threaded_hole", "Svasati": "countersink"}


def _result(path, name_roles=None):
    doc = topo_dxf.load_dxf(str(path), role_rules=topo.name_rules(name_roles or {}))
    return detect_flat(doc, features="all")


class TestViewModel(unittest.TestCase):

    def test_hole_carries_circle_metadata(self):
        vm = topo.experimental.to_view_model(_result(MULTI_PART).result, role_styles=ROLE_STYLES)
        holes = [h for p in vm["clusters"] for h in p["features"]["holes"]]
        self.assertTrue(holes)
        h = holes[0]
        self.assertIn(h["hole_type"], ("plain", "countersink", "threaded"))
        self.assertGreater(h["diameter"], 0)
        self.assertEqual(len(h["center"]), 2)

    def test_holes_render_as_circles(self):
        self.assertIn("<circle", topo.experimental.to_svg(_result(MULTI_PART).result, role_styles=ROLE_STYLES))

    def test_bending_and_engrave_geometry(self):
        vm = topo.experimental.to_view_model(_result(SPECIAL, SPECIAL_LM).result, role_styles=ROLE_STYLES)
        cluster = vm["clusters"][0]
        self.assertTrue(cluster["features"]["bending_lines"])
        self.assertTrue(cluster["features"]["engrave_lines"])
        for bl in cluster["features"]["bending_lines"]:
            self.assertFalse(bl["closed"])
            self.assertEqual([c["type"] for c in bl["curves"]], ["line"])
        # the two bends as drawn, side to side of the 200 mm part
        self.assertEqual([(bl["curves"][0]["start"], bl["curves"][0]["end"])
                          for bl in cluster["features"]["bending_lines"]],
                         [([0.0, 33.0], [200.0, 33.0]), ([0.0, 66.0], [200.0, 66.0])])
        self.assertEqual([c["type"] for c in cluster["features"]["engrave_lines"][0]["curves"]], ["line"])



@unittest.skipUnless(MULTIFEATURE.exists(), "Multifeature.dxf non tracciato")
class TestRichExample(unittest.TestCase):
    """Copertura extra sul file con tutte le feature (solo in locale)."""

    def test_all_feature_types_render(self):
        lm = {"Filettati": "threaded_hole", "Svasati": "countersink",
              "Piega": "bending", "MARK": "engrave"}
        result = _result(MULTIFEATURE, lm)
        svg = topo.experimental.to_svg(result.result, role_styles=ROLE_STYLES)
        ET.fromstring(svg)
        self.assertIn("#00ff00", svg)                       # outer
        self.assertTrue("#0000ff" in svg or "#00ffff" in svg)  # foro tipato
        vm = topo.experimental.to_view_model(result.result, role_styles=ROLE_STYLES)
        p = vm["clusters"][0]
        self.assertTrue(p["features"]["holes"] and p["features"]["bending_lines"] and p["features"]["engrave_lines"])



if __name__ == "__main__":
    unittest.main()
