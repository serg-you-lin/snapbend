"""
tests/flat/test_inner_distance.py

`detect_flat(min_inner_distance=...)`: un contorno interno senza ruolo più
vicino di N mm all'outer diventa un `Invalid` nell'overlay e non un foro.
Senza il parametro (default `None`) snapbend non decide niente.
An inner with a curved side that TOUCHES the outer is `Invalid` with no limit
(MAP.md D110); a ring of straight sides that touches is read as bends: see
`test_bend_at_corner`.
"""
import math
import unittest

import topo
import topo_dxf
from snapbend.flat import (
    LAYER_INVALID, LAYERS, ROLE_STYLES, detect_flat,
)

fg = topo.geometry


def _piece():
    # lamiera 100x100 centrata in (0,0): un foro Ø10 a 5 mm dal bordo sinistro
    # (centro x=-40, bordo del foro a x=-45) e uno Ø10 lontano da tutto
    segments = fg.rectangle(100, 100) + fg.circle(5, center=(-40, 0)) + fg.circle(5, center=(10, 0))
    return topo.load_segments(segments)


class TestMinInnerDistance(unittest.TestCase):

    def test_senza_limite_nessun_controllo(self):
        result = detect_flat(_piece(), "holes")
        self.assertEqual(len(result.clusters[0].features("holes")), 2)
        self.assertFalse([w for w in result.warnings if w.code == "inner-too-close"])

    def test_il_foro_vicino_e_invalido_quello_lontano_resta_foro(self):
        result = detect_flat(_piece(), "holes", min_inner_distance=8.0)
        cluster = result.clusters[0]
        self.assertEqual(len(cluster.features("holes")), 1)
        invalid = cluster.features("invalid")
        self.assertEqual([(i.reason, round(i.distance, 3)) for i in invalid], [("inner-too-close", 5.0)])
        self.assertEqual(len(cluster.inners), 0)   # via dagli inner, come un foro promosso
        self.assertEqual(len([w for w in result.warnings if w.code == "inner-too-close"]), 1)

    def test_il_limite_e_una_distanza_stretta(self):
        # il foro sta a 5 mm: un limite di 5 non lo invalida ("più vicino di")
        result = detect_flat(_piece(), "holes", min_inner_distance=5.0 - 1e-9)
        self.assertEqual(len(result.clusters[0].features("holes")), 2)

    def test_il_layer_nel_dxf(self):
        doc = _piece()
        result = detect_flat(doc, "holes", min_inner_distance=8.0)
        out = topo_dxf.to_dxf(result.result, role_styles=ROLE_STYLES, layers=LAYERS)
        self.assertIn(LAYER_INVALID, {e.dxf.layer for e in out.modelspace()})

    def test_l_area_netta_non_cambia(self):
        # un inner invalido resta un vuoto del pezzo: stessa area con o senza limite
        a = detect_flat(_piece(), "holes")
        b = detect_flat(_piece(), "holes", min_inner_distance=8.0)
        self.assertAlmostEqual(a.clusters[0].area, b.clusters[0].area, places=6)


class TestInnerOnTheEdge(unittest.TestCase):
    """A hole tangent to the edge is a fault of the drawing: `Invalid`, limit or not."""

    def read(self, *circles, **options):
        segments = fg.rectangle(100, 100)
        for circle in circles:
            segments += circle
        return detect_flat(topo.load_segments(segments), **options)

    def test_tangent_hole(self):
        for options in ({}, {"features": "all"}, {"features": "all", "min_inner_distance": 2.0}):
            with self.subTest(options):
                result = self.read(fg.circle(10, center=(-40, 0)), **options)
                cluster = result.clusters[0]
                self.assertEqual([i.reason for i in cluster.features("invalid")], ["inner-touches-outer"])
                self.assertEqual((cluster.inners, cluster.features("holes"), result.loose), ([], [], []))
                self.assertAlmostEqual(cluster.area, 10000 - 100 * math.pi, places=6)
                self.assertEqual([w.code for w in result.warnings].count("inner-touches-outer"), 1)

    def test_tangent_countersink_is_invalid_whole(self):
        result = self.read(fg.circle(10, center=(-40, 0)), fg.circle(5, center=(-40, 0)), features="all")
        cluster = result.clusters[0]
        self.assertEqual(sorted(i.is_void for i in cluster.features("invalid")), [False, True])
        self.assertEqual((cluster.inners, cluster.features("holes"), result.loose), ([], [], []))
        self.assertAlmostEqual(cluster.area, 10000 - 25 * math.pi, places=6)

    def test_hole_across_the_edge(self):
        # centre inside, on the edge, outside: always half in and half out
        for x in (-45, -50, -55):
            for circles in ([fg.circle(10, center=(x, 0))],
                            [fg.circle(10, center=(x, 0)), fg.circle(5, center=(x, 0))]):
                with self.subTest(x=x, circles=len(circles)):
                    result = self.read(*circles, features="all")
                    self.assertEqual(len(result.clusters), 1)
                    cluster = result.clusters[0]
                    self.assertEqual([i.reason for i in cluster.features("invalid")],
                                     ["inner-crosses-outer"] * len(circles))
                    self.assertEqual((cluster.inners, cluster.features("holes"), result.loose), ([], [], []))
                    self.assertAlmostEqual(cluster.area, 10000, places=6)
                    self.assertIn("inner-crosses-outer", [w.code for w in result.warnings])

    def test_a_disc_beside_the_part_is_a_part(self):
        for x in (-60, -70):   # touching from outside, apart
            with self.subTest(x):
                result = self.read(fg.circle(10, center=(x, 0)))
                self.assertEqual(len(result.clusters), 2)
                self.assertNotIn("inner-crosses-outer", [w.code for w in result.warnings])

    def test_the_other_parts_keep_their_loose_curves(self):
        # the disc goes away: the curve of the part after it follows its new index
        other = fg.rectangle(40, 40, center=(200, 0))
        line = [topo.primitives.LineSeg(start=(190, 0), end=(210, 0))]
        result = self.read(fg.circle(10, center=(-45, 0)), other, line)
        self.assertEqual([round(c.area) for c in result.clusters], [10000, 1600])
        self.assertEqual([c.cluster_ref for c in result.loose], [1])

    def test_it_goes_on_the_invalid_layer(self):
        out = topo_dxf.to_dxf(self.read(fg.circle(10, center=(-40, 0))).result, role_styles=ROLE_STYLES, layers=LAYERS)
        self.assertEqual([e.dxf.layer for e in out.modelspace() if e.dxftype() == "CIRCLE"], [LAYER_INVALID])


if __name__ == "__main__":
    unittest.main()
