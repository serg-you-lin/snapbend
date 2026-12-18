"""
tests/flat/test_bend_at_corner.py

Una piega senza layer che parte da uno spigolo dell'outer, collineare col
lato che arriva lì, è ancora una piega: il pezzo resta uno, l'outer è il
contorno intero, la piega va nella lane geometrica (topo MAP.md D110).
Prima la fusione collineare di topo univa piega e lato in una riga sola e
il pezzo diventava due rettangoli sovrapposti.
"""
import math
import unittest

import topo
from snapbend.flat import describe_features, detect_flat
from snapbend.flat.roles import BEND


def _read(outline, bends, extra=()):
    segments = topo.geometry.polygon(outline) + list(extra)
    segments += [topo.primitives.LineSeg(start=a, end=b) for a, b in bends]
    return detect_flat(topo.load_segments(segments), "bending")


class TestBendAtCorner(unittest.TestCase):

    def assertPart(self, result, area, bends):
        self.assertTrue(result.is_valid)
        self.assertEqual(len(result.clusters), 1)
        cluster = result.clusters[0]
        self.assertAlmostEqual(cluster.outer.area, area, places=6)
        self.assertEqual(len(cluster.features("bending_lines")), bends)
        self.assertEqual(result.loose, [])

    def test_vaschetta_quattro_pieghe_su_quattro_spigoli(self):
        # base 200x150, ali da 40: ogni spigolo concavo è l'estremo di due pieghe
        outline = [(0, -40), (200, -40), (200, 0), (240, 0), (240, 150), (200, 150),
                   (200, 190), (0, 190), (0, 150), (-40, 150), (-40, 0), (0, 0)]
        bends = [((0, 0), (200, 0)), ((200, 0), (200, 150)),
                 ((200, 150), (0, 150)), ((0, 150), (0, 0))]
        self.assertPart(_read(outline, bends), 58000, 4)

    def test_due_ali_uno_spigolo_e_due_estremi_a_meta_lato(self):
        outline = [(0, -30), (300, -30), (300, 0), (330, 0), (330, 120), (0, 120)]
        bends = [((0, 0), (300, 0)), ((300, 0), (300, 120))]
        self.assertPart(_read(outline, bends), 48600, 2)

    def test_ala_stretta_con_foro(self):
        outline = [(0, 0), (400, 0), (400, 80), (325, 80), (325, 140), (75, 140), (75, 80), (0, 80)]
        result = _read(outline, [((75, 80), (325, 80))], topo.geometry.circle(8, center=(200, 40)))
        self.assertPart(result, 47000, 1)
        self.assertEqual(len(result.clusters[0].inners), 1)


_TRAY = [(0, -40), (200, -40), (200, 0), (240, 0), (240, 150), (200, 150),
         (200, 190), (0, 190), (0, 150), (-40, 150), (-40, 0), (0, 0)]


def _read_labeled(outline, bends):
    """Pieghe col ruolo `bending` dal load, come un file col layer pieghe."""
    doc = topo.load_segments(topo.geometry.polygon(outline))
    doc.edges += topo.load_segments(bends, role=BEND).edges
    return detect_flat(doc)


class TestLabeledBendChain(unittest.TestCase):
    """
    Le pieghe etichettate che si toccano agli estremi: `heal` le unisce in una
    curva sola (un anello attorno alla base è una `ClosedCurve`). Ogni tratto
    dritto è una piega; prima l'anello andava in `KeyError: 'start'`.
    """

    def test_vaschetta_anello_di_pieghe_etichettate(self):
        bends = [topo.primitives.LineSeg(start=a, end=b) for a, b in
                 [((0, 0), (200, 0)), ((200, 0), (200, 150)),
                  ((200, 150), (0, 150)), ((0, 150), (0, 0))]]
        result = _read_labeled(_TRAY, bends)
        self.assertTrue(result.is_valid)
        self.assertEqual(result.loose, [])
        lines = result.clusters[0].features("bending_lines")
        self.assertEqual(sorted(round(b.length, 6) for b in lines), [150, 150, 200, 200])
        self.assertEqual(describe_features(result.clusters[0])["bending_lines"], 4)

    def test_polilinea_a_l_due_pieghe(self):
        outline = [(0, -30), (300, -30), (300, 0), (330, 0), (330, 120), (0, 120)]
        bends = [topo.primitives.LineSeg(start=(0, 0), end=(300, 0)),
                 topo.primitives.LineSeg(start=(300, 0), end=(300, 120))]
        result = _read_labeled(outline, bends)
        self.assertEqual(len(result.clusters[0].features("bending_lines")), 2)
        self.assertEqual(result.loose, [])

    def test_arco_con_ruolo_piega_resta_sciolto_con_avviso(self):
        arc = topo.primitives.CircleSeg(center=(100, 75), radius=20,
                                        start_angle=0.0, end_angle=math.pi / 2)
        result = _read_labeled(_TRAY, [arc])
        self.assertEqual(result.clusters[0].features("bending_lines"), [])
        self.assertEqual(len(result.loose), 1)
        self.assertIn("bend-not-straight", [w.code for w in result.warnings])


if __name__ == "__main__":
    unittest.main()
