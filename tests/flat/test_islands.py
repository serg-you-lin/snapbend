"""
tests/flat/test_islands.py

Un contorno a profondità pari dentro un foro è un pezzo a sé (MAP.md D88):
tagliato il foro, cade. Il fondo di una svasatura (cerchio concentrico al
foro, Ø sotto la soglia di foratura) resta una svasatura.
"""
import unittest

import topo
from snapbend.flat import detect_flat

fg = topo.geometry


def _sheet():
    # piastra 200x100: finestra 60x60 con dentro un quadratino 20x20 forato Ø6,
    # un foro Ø10, una svasatura 30/10.
    # Anello Ø60 a parte, con foro Ø40 e dentro un disco Ø34 concentrico.
    segments = (
        fg.rectangle(200, 100)
        + fg.rectangle(60, 60, center=(-50, 0)) + fg.rectangle(20, 20, center=(-50, 0))
        + fg.circle(3, center=(-50, 0))
        + fg.circle(5, center=(40, 0))
        + fg.circle(15, center=(60, 30)) + fg.circle(5, center=(60, 30))
        + fg.circle(30, center=(400, 0)) + fg.circle(20, center=(400, 0))
        + fg.circle(17, center=(400, 0))
    )
    return topo.load_segments(segments)


def _by_width(result):
    return {round(c.outer.bbox[2] - c.outer.bbox[0]): c for c in result.clusters}


class TestIslands(unittest.TestCase):

    def test_quattro_pezzi(self):
        # piastra, anello, quadratino, disco
        self.assertEqual(sorted(_by_width(detect_flat(_sheet(), "all"))), [20, 34, 60, 200])

    def test_il_foro_dell_isola_e_dell_isola(self):
        parts = _by_width(detect_flat(_sheet(), "holes"))
        self.assertEqual([h.diameter for h in parts[20].features("holes")], [6.0])
        self.assertNotIn(6.0, [h.diameter for h in parts[200].features("holes")])

    def test_la_svasatura_resta_svasatura(self):
        plate = _by_width(detect_flat(_sheet(), "holes"))[200]
        types = sorted((h.diameter, h.hole_type) for h in plate.features("holes"))
        self.assertEqual(types, [(10.0, "countersink"), (10.0, "plain")])

    def test_disco_concentrico_grande_e_un_pezzo(self):
        # Ø34 >= soglia di foratura: non è il fondo di una svasatura
        parts = _by_width(detect_flat(_sheet(), "holes"))
        self.assertFalse(parts[60].features("holes"))
        self.assertEqual(len(parts[60].inners), 1)      # il foro Ø40, vuoto

    def test_profondita_ricontate(self):
        for cluster in detect_flat(_sheet(), "holes").clusters:
            self.assertEqual(cluster.outer.depth, 0)
            self.assertIsNone(cluster.outer.parent)
            self.assertTrue(all(i.depth == 1 for i in cluster.inners))

    def test_l_area_della_piastra_non_conta_l_isola(self):
        plate = _by_width(detect_flat(_sheet(), "holes"))[200]
        import math
        expected = 200 * 100 - 60 * 60 - math.pi * 5 ** 2 - math.pi * 5 ** 2
        self.assertAlmostEqual(plate.area, expected, places=3)

    def test_la_piega_dell_isola_e_dell_isola(self):
        # una linea da lato a lato del quadratino 40x40 nella finestra: piega sua
        segments = (fg.rectangle(200, 100) + fg.rectangle(60, 60) + fg.rectangle(40, 40)
                    + [topo.primitives.LineSeg((-20, 0), (20, 0))])
        parts = _by_width(detect_flat(topo.load_segments(segments), "bending"))
        self.assertEqual(len(parts[40].features("bending_lines")), 1)
        self.assertFalse(parts[200].features("bending_lines"))

    def test_isola_dentro_isola(self):
        # piastra / finestra / isola 40x40 / finestra 20x20 / isola 10x10
        segments = (fg.rectangle(200, 100) + fg.rectangle(60, 60) + fg.rectangle(40, 40)
                    + fg.rectangle(20, 20) + fg.rectangle(10, 10))
        parts = _by_width(detect_flat(topo.load_segments(segments), "holes"))
        self.assertEqual(sorted(parts), [10, 40, 200])
        self.assertEqual([i.depth for i in parts[40].inners], [1])


if __name__ == "__main__":
    unittest.main()
