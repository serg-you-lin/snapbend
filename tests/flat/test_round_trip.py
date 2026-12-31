"""
tests/flat/test_round_trip.py
-----------------------------
A drawing read, written and read back has the same parts, if the layers topo
writes texts and dimensions on are skipped (`topo_dxf.SKIP_LAYERS`): the lines
of a dimension are plain lines there, and touch the part they measure.
"""

import tempfile
import unittest
from pathlib import Path

import topo_dxf

from snapbend.flat import LAYERS, ROLE_STYLES, detect_flat

DRAWINGS = Path(__file__).resolve().parents[1] / "data" / "flat" / "golden_multipli"


class TestRoundTrip(unittest.TestCase):

    def test_dimensioned_drawings_keep_their_areas(self):
        for name in ("senza_linea_piega.dxf", "sviluppo_multiparte.dxf"):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                first = detect_flat(topo_dxf.load_dxf(str(DRAWINGS / name)), features="all")
                path = str(Path(folder) / "written.dxf")
                topo_dxf.to_dxf(first.result, role_styles=ROLE_STYLES, layers=LAYERS,
                                allow_invalid=False).saveas(path)
                again = detect_flat(topo_dxf.load_dxf(path, skip_layers=topo_dxf.SKIP_LAYERS),
                                    features="all")
                self.assertEqual(len(again.clusters), len(first.clusters))
                for a, b in zip(first.clusters, again.clusters):
                    self.assertAlmostEqual(a.area, b.area, places=2)


if __name__ == "__main__":
    unittest.main()
