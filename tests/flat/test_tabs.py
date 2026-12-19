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
        add_tabs(result, min_size=6)
        self.assertEqual(len(result.clusters), 2)
        self.assertIn("island-not-tabbed", _codes(result))

    def test_misura_minima_di_default_1_mm(self):
        # 5x4 sta sopra 1 mm: prende le linguette; 0.8x0.8 sta sotto: cade
        result = _read(fg.rectangle(200, 120) + fg.rectangle(40, 30, center=(-50, 0)) + fg.rectangle(5, 4, center=(-50, 0))
                       + fg.rectangle(20, 20, center=(50, 0)) + fg.rectangle(0.8, 0.8, center=(50, 0)))
        add_tabs(result)
        self.assertEqual(len(result.clusters), 2)
        self.assertLess(result.clusters[1].outer.bbox[2] - result.clusters[1].outer.bbox[0], 1)

    def test_isola_piccola_in_loose(self):
        result = _read(fg.rectangle(200, 120) + fg.rectangle(40, 30) + fg.rectangle(5, 4))
        loose_before = len(result.loose)
        add_tabs(result, min_size=6, small_to_loose=True)
        self.assertEqual(len(result.clusters), 1)
        self.assertEqual(len(result.loose), loose_before + 1)
        curve = result.loose[-1]
        self.assertEqual(curve.role, topo.model.ContourRole.UNKNOWN)
        self.assertEqual(curve.cluster_ref, 0)
        self.assertEqual(_codes(result), ["island-to-loose"])
        self.assertEqual(len(result.clusters[0].inners), 1)   # la finestra resta intera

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

    def test_punti_del_chiamante(self):
        # due linguette scelte a mano: una sul lato destro dell'isola, una sulla finestra in alto
        result = _read(fg.rectangle(200, 120) + fg.rectangle(120, 80) + fg.rectangle(70, 40))
        add_tabs(result, points=[(35, 0), (0, 40), (500, 500)])
        self.assertEqual(len(result.clusters), 1)
        self.assertEqual(len(result.clusters[0].inners), 2)
        self.assertIn("tab-point-unused", _codes(result))

    def test_punti_isola_senza_punti_cade(self):
        result = _read(fg.rectangle(200, 120) + fg.rectangle(160, 80)
                       + fg.rectangle(60, 60, center=(-40, 0)) + fg.rectangle(20, 20, center=(40, 0)))
        add_tabs(result, points=[(-70, 0)])
        self.assertEqual(len(result.clusters), 2)       # piastra con la grande, la piccola cade
        self.assertIn("island-not-tabbed", _codes(result))

    def test_isola_piccola_e_ostacolo(self):
        # la piccola sta fra la grande e la finestra: la linguetta a destra della grande
        # non la attraversa
        result = _read(fg.rectangle(200, 120) + fg.rectangle(160, 80)
                       + fg.rectangle(60, 40, center=(-30, 0)) + fg.rectangle(4, 4, center=(25, 0)))
        add_tabs(result, min_size=6)
        small = [c for c in result.clusters if c.outer.bbox[2] - c.outer.bbox[0] < 5]
        self.assertEqual(len(small), 1)
        for cut in result.clusters[0].inners:
            self.assertFalse(topo.to_shapely(cut).intersects(topo.to_shapely(small[0].outer).boundary)
                             and not topo.to_shapely(cut).contains(topo.to_shapely(small[0].outer)))

    def test_argomenti(self):
        result = _read(fg.rectangle(100, 100))
        for bad in (0, -1, float("nan")):
            with self.assertRaises(ValueError):
                add_tabs(result, width=bad)
        with self.assertRaises(ValueError):
            add_tabs(result, count=0)
        with self.assertRaises(ValueError):
            add_tabs(result, min_size=-1)


P = topo.primitives


def _closed_by_chord(curve):
    a, b = curve.endpoints()
    return [curve, P.LineSeg(start=tuple(b), end=tuple(a))]


# un'isola per primitiva di topo, chiusa da una corda dove serve
_ISLANDS = {
    "stadium": lambda: fg.stadium(100, 40),
    "ellipse": lambda: fg.ellipse(100, 50),
    "bspline": lambda: _closed_by_chord(P.BSplineSeg(3, [(-50, 0), (-50, 60), (50, 60), (50, 0)],
                                                     [0, 0, 0, 0, 1, 1, 1, 1])),
    "parabola": lambda: _closed_by_chord(P.ParabolaSeg((0, -30), (0, -20), -40, 40)),
    "hyperbola": lambda: _closed_by_chord(P.HyperbolaSeg((0, -60), (30, 0), 1.0, -1.2, 1.2)),
    "formula": lambda: _closed_by_chord(P.FormulaSeg("t", "40*cos(t/30)", -45, 45)),
    "clothoid": lambda: _closed_by_chord(P.ClothoidSeg((-40, -20), 0.0, 60.0, 0.0, 100.0)),
}


class TestPrimitives(unittest.TestCase):

    def test_ogni_primitiva(self):
        for name, build in _ISLANDS.items():
            with self.subTest(primitive=name):
                ring = build()
                result = _read(fg.rectangle(320, 320) + fg.rectangle(220, 220) + ring)
                self.assertEqual(len(result.clusters), 2)
                island_area = result.clusters[1].outer.area
                add_tabs(result)
                self.assertEqual(len(result.clusters), 1)
                self.assertEqual(len(result.clusters[0].inners), 4)
                self.assertEqual(_codes(result), ["island-tabbed"])
                # i tagli stanno tutti nell'anello fra finestra e isola
                self.assertLess(sum(c.area for c in result.clusters[0].inners), 220 * 220 - island_area)


if __name__ == "__main__":
    unittest.main()
