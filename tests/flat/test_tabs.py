"""
tests/flat/test_tabs.py

Tabs keep an island in its window (MAP.md D93): the tabbed island becomes
material of the part around it, the window and the island's outer become the
closed cuts left between the tabs.
"""
import unittest

import topo
from snapbend.flat import add_tabs, detect_flat

fg = topo.geometry


def _read(segments):
    return detect_flat(topo.load_segments(segments), "all")


def _codes(result):
    return [w.code for w in result.warnings]


class TestAddTabs(unittest.TestCase):

    def test_isola_diventa_materiale_del_pezzo(self):
        # piastra 200x120, finestra 120x80, isola 70x40 con un foro Ø10
        result = _read(fg.rectangle(200, 120) + fg.rectangle(120, 80) + fg.rectangle(70, 40)
                       + fg.circle(5, center=(20, 0)))
        self.assertEqual(len(result.clusters), 2)
        add_tabs(result)
        self.assertEqual(len(result.clusters), 1)
        plate = result.clusters[0]
        self.assertEqual(len(plate.inners), 4)                    # 4 linguette, 4 tagli chiusi
        self.assertEqual([h.diameter for h in plate.features("holes")], [10.0])
        # l'area dei tagli è l'anello meno le 4 linguette larghe 2: due lunghe 25, due lunghe 20
        ring = 120 * 80 - 70 * 40
        self.assertAlmostEqual(sum(c.area for c in plate.inners), ring - 2 * (2 * 25 + 2 * 20), places=6)
        self.assertIn("island-tabbed", _codes(result))

    def test_outer_mai_linguettato(self):
        result = _read(fg.rectangle(200, 120) + fg.circle(10))
        outer = list(result.clusters[0].outer.segments)
        add_tabs(result)
        self.assertEqual(result.clusters[0].outer.segments, outer)
        self.assertEqual(len(result.clusters[0].inners) + len(result.clusters[0].features("holes")), 1)

    def test_fratello_piu_vicino_del_padre(self):
        # due quadrati 60x60 a 8 mm l'uno dall'altro, a 10 mm dalla finestra
        result = _read(fg.rectangle(200, 120) + fg.rectangle(160, 80)
                       + fg.rectangle(60, 60, center=(-34, 0)) + fg.rectangle(60, 60, center=(34, 0)))
        add_tabs(result)
        self.assertEqual(len(result.clusters), 1)
        self.assertNotIn("tab-rejected", _codes(result))
        # la linguetta di mezzo passa fra i due fratelli: il taglio fra loro è spezzato
        middle = [c for c in result.clusters[0].inners if c.contains((0, 20)) or c.contains((0, -20))]
        self.assertEqual(len(middle), 2)

    def test_isola_dentro_isola(self):
        result = _read(fg.rectangle(300, 200) + fg.rectangle(240, 160) + fg.rectangle(200, 120)
                       + fg.rectangle(120, 80) + fg.rectangle(70, 40))
        self.assertEqual(len(result.clusters), 3)
        add_tabs(result)
        self.assertEqual(len(result.clusters), 1)
        self.assertEqual(len(result.clusters[0].inners), 8)
        self.assertTrue(all(c.depth == 1 for c in result.clusters[0].inners))

    def test_isola_piccola_cade(self):
        result = _read(fg.rectangle(200, 120) + fg.rectangle(40, 30) + fg.rectangle(5, 4))
        add_tabs(result)
        self.assertEqual(len(result.clusters), 2)
        self.assertIn("island-not-tabbed", _codes(result))

    def test_isola_tonda(self):
        result = _read(fg.rectangle(200, 120) + fg.circle(40) + fg.circle(30))
        add_tabs(result, width=3.0, count=3)
        self.assertEqual(len(result.clusters), 1)
        self.assertEqual(len(result.clusters[0].inners), 3)

    def test_curve_sciolte_rinumerate(self):
        # una seconda piastra con un tratto sciolto: tolta l'isola, il suo indice scala
        mark = topo.primitives.LineSeg(start=(390, 0), end=(410, 0))
        result = _read(fg.rectangle(200, 120) + fg.rectangle(120, 80) + fg.rectangle(70, 40)
                       + fg.rectangle(50, 50, center=(400, 0)) + [mark])
        second = next(k for k, c in enumerate(result.clusters) if c.outer.bbox[0] > 300)
        curves = [c for c in result.loose if c.cluster_ref == second]
        self.assertTrue(curves)
        add_tabs(result)
        self.assertEqual(len(result.clusters), 2)
        new = next(k for k, c in enumerate(result.clusters) if c.outer.bbox[0] > 300)
        self.assertTrue(all(c.cluster_ref == new for c in curves))

    def test_argomenti(self):
        result = _read(fg.rectangle(100, 100))
        for bad in (0, -1, float("nan")):
            with self.assertRaises(ValueError):
                add_tabs(result, width=bad)
        with self.assertRaises(ValueError):
            add_tabs(result, count=0)


if __name__ == "__main__":
    unittest.main()
