"""
tests/flat/test_trim.py

Tratteggio delle linee di piega (MAP.md D63): la piega resta una, con l'asse
intero in `geometry`; i tratti stanno in `dashes` e sono quello che topo
disegna. Le misure sono uguali per tutte o scelte da una regola del chiamante.
Accorciamento delle pieghe all'outer dopo che gli si è tolto materiale
(MAP.md D90).
"""
import math
import unittest

import topo
import topo_dxf
from snapbend.flat import ROLE_STYLES, LAYERS
from snapbend.flat.roles import BEND
from snapbend.flat import (LAYER_BENDING, DashPattern, clip_bending_lines, describe_features,
                           detect_flat, trim_bending_lines)


def _read(outline, bends):
    segments = topo.geometry.polygon(outline)
    segments += [topo.primitives.LineSeg(start=a, end=b) for a, b in bends]
    return detect_flat(topo.load_segments(segments), "bending")


def _plate():
    # lamiera 300x200 con una piega lunga 300 e una corta 200
    return _read([(0, 0), (300, 0), (300, 200), (0, 200)],
                 [((0, 100), (300, 100)), ((150, 0), (150, 200))])


def _by_length(result):
    return sorted(result.clusters[0].features("bending_lines"), key=lambda b: b.length)


class TestTrimBendingLines(unittest.TestCase):

    def test_same_pattern_for_every_bend(self):
        result = trim_bending_lines(_plate(), DashPattern(head=20, tail=20, middle=20, n_middle=1))
        for bl in _by_length(result):
            self.assertEqual(len(bl.dashes), 3)
            self.assertEqual([round(math.dist(a, b), 9) for a, b in bl.dashes], [20, 20, 20])

    def test_axis_stays_whole_and_bend_count_does_not_change(self):
        result = _plate()
        before = describe_features(result.clusters[0])["bending_lines"]
        trim_bending_lines(result, DashPattern(head=20, tail=20, middle=20, n_middle=2))
        short, long_ = _by_length(result)
        self.assertAlmostEqual(short.length, 200)
        self.assertAlmostEqual(long_.length, 300)
        self.assertEqual(describe_features(result.clusters[0])["bending_lines"], before)

    def test_dashes_are_what_topo_draws(self):
        result = trim_bending_lines(_plate(), DashPattern(head=10, tail=10, middle=10, n_middle=3))
        for bl in _by_length(result):
            self.assertEqual(len(bl.contours), 5)
            self.assertEqual(bl.to_dict()["dashes"][0][0], bl.dashes[0][0])

    def test_rule_chooses_per_bend_and_none_keeps_it_whole(self):
        rule = lambda bl: DashPattern(head=30, tail=30) if bl.length > 250 else None
        short, long_ = _by_length(trim_bending_lines(_plate(), rule))
        self.assertEqual(short.dashes, [])
        self.assertEqual(len(short.contours), 1)
        self.assertNotIn("dashes", short.to_dict())
        self.assertEqual(len(long_.dashes), 2)

    def test_covered_bend_stays_whole(self):
        result = trim_bending_lines(_plate(), DashPattern(head=100, tail=100, middle=50, n_middle=1))
        short, long_ = _by_length(result)
        self.assertEqual(short.dashes, [])
        self.assertEqual(len(long_.dashes), 3)

    def test_trimming_again_replaces_the_dashes(self):
        result = trim_bending_lines(_plate(), DashPattern(head=10, tail=10, middle=10, n_middle=4))
        trim_bending_lines(result, DashPattern(head=10, tail=10))
        for bl in _by_length(result):
            self.assertEqual(len(bl.dashes), 2)

    def test_dxf_has_one_line_per_dash(self):
        result = trim_bending_lines(_plate(), DashPattern(head=20, tail=20, middle=20, n_middle=1))
        lines = [e for e in topo_dxf.to_dxf(result.result, role_styles=ROLE_STYLES, layers=LAYERS).modelspace().query("LINE")
                 if e.dxf.layer == LAYER_BENDING]
        self.assertEqual(len(lines), 6)


def _remove(result, region):
    """L'outer del pezzo meno `region` (contorno chiuso), come fa un consumer."""
    cluster = result.clusters[0]
    old = cluster.outer
    rings = topo.geometry.contour_minus(old.segments, region)
    assert len(rings) == 1
    cluster.outer = topo.Contour.from_segments(rings[0], role=old.role,
                                               depth=old.depth, parent=old.parent)


class TestClipBendingLines(unittest.TestCase):

    def test_disco_su_un_capo_accorcia_la_piega_del_raggio(self):
        result = _plate()
        _remove(result, topo.geometry.circle(5, center=(150, 0)))
        clip_bending_lines(result)
        short, long_ = _by_length(result)
        self.assertAlmostEqual(short.length, 195, places=6)
        self.assertEqual({tuple(round(v, 6) for v in p) for p in (short.start, short.end)},
                         {(150, 5), (150, 200)})
        self.assertAlmostEqual(long_.length, 300, places=6)
        warnings = [w for w in result.warnings if w.code == "bend-shortened"]
        self.assertEqual(len(warnings), 1)
        self.assertIn("5.00 mm", warnings[0].message)

    def test_intaglio_che_attraversa_la_piega_la_divide(self):
        result = _plate()
        _remove(result, topo.geometry.polygon([(-1, 40), (160, 40), (160, 60), (-1, 60)]))
        clip_bending_lines(result)
        lengths = sorted(round(b.length, 6) for b in result.clusters[0].features("bending_lines"))
        self.assertEqual(lengths, [40, 140, 300])
        # fra i due pezzi c'è il fuori, non carne: un colpo solo (MAP.md D91)
        self.assertEqual(describe_features(result.clusters[0])["bending_lines"], 2)

    def test_tratti_collineari_con_carne_in_mezzo_restano_due_pieghe(self):
        # due tratti etichettati sulla stessa retta, lamiera fra loro: due colpi
        doc = topo.load_segments(topo.geometry.polygon([(0, 0), (300, 0), (300, 200), (0, 200)]))
        doc.edges += topo.load_segments(
            [topo.primitives.LineSeg(start=(150, 0), end=(150, 80)),
             topo.primitives.LineSeg(start=(150, 120), end=(150, 200))], role=BEND).edges
        result = detect_flat(doc)
        self.assertEqual(describe_features(result.clusters[0])["bending_lines"], 2)

    def test_piega_tutta_nel_vuoto_sparisce(self):
        result = _plate()
        # via la metà destra: la piega corta (x=150) sparisce, la lunga resta 0..140
        _remove(result, topo.geometry.polygon([(140, -1), (301, -1), (301, 201), (140, 201)]))
        clip_bending_lines(result)
        self.assertEqual([round(b.length, 6) for b in _by_length(result)], [140])
        self.assertEqual(sorted(w.code for w in result.warnings if w.code.startswith("bend-")),
                         ["bend-removed", "bend-shortened"])

    def test_outer_intatto_nessun_cambio(self):
        result = _plate()
        before = [(b.start, b.end) for b in _by_length(result)]
        clip_bending_lines(result)
        self.assertEqual([(b.start, b.end) for b in _by_length(result)], before)
        self.assertFalse([w for w in result.warnings if w.code.startswith("bend-")])

    def test_i_tratteggi_di_una_piega_accorciata_si_azzerano(self):
        result = _plate()
        trim_bending_lines(result, DashPattern(head=20, tail=20))
        _remove(result, topo.geometry.circle(5, center=(150, 0)))
        clip_bending_lines(result)
        short, long_ = _by_length(result)
        self.assertEqual(short.dashes, [])
        self.assertTrue(long_.dashes)


if __name__ == "__main__":
    unittest.main()
