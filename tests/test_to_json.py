import json
import os
import tempfile
import unittest

from snapbend import Bend, BentProfile, Cone, Cylinder


class TestToJson(unittest.TestCase):
    """`flat.to_json` scrive il JSON dal Result in memoria, spessore da `.meta`."""

    def _read(self, flat, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "p.json")
            flat.to_json(path, **kwargs)
            with open(path, encoding="utf-8") as f:
                return json.load(f)

    def _carica(self, flat, **kwargs):
        return self._read(flat, **kwargs)["clusters"][0]

    def test_generator_is_in_the_header(self):
        data = self._read(Cylinder(outer_diameter=150, height=500, thickness=2).develop(), grade="S275JR")
        self.assertEqual(data["generator"], "snapbend")
        self.assertEqual(data["source_format"], "geometry")
        self.assertNotIn("generator", data["clusters"][0])

    def test_cylinder_prende_lo_spessore_dal_meta(self):
        flat = Cylinder(outer_diameter=150, height=500, thickness=2,
                        faceted=True, n_facets=8).develop()
        cluster = self._carica(flat, grade="S275JR", quantity=3)
        self.assertEqual(cluster["thickness_mm"], 2.0)
        self.assertEqual(cluster["grade"], "S275JR")
        self.assertEqual(cluster["quantity"], 3)
        self.assertEqual(cluster["bend_count"], 7)

    def test_cone_liscio_senza_pieghe(self):
        flat = Cone(top_outer_diameter=200, bottom_outer_diameter=150,
                    height=100, thickness=2).develop()
        self.assertEqual(self._carica(flat, grade="S275JR")["bend_count"], 0)

    def test_quantity_si_moltiplica_per_split(self):
        # D83: un cono in due metà = due pezzi per ogni cono
        flat = Cone(top_outer_diameter=100, bottom_outer_diameter=250,
                    height=300, thickness=2, split=2).develop()
        self.assertEqual(self._carica(flat, grade="S275JR")["quantity"], 2)
        self.assertEqual(self._carica(flat, grade="S275JR", quantity=3)["quantity"], 6)

    def test_grade_and_quantity_from_the_generator(self):
        # D96: the generator carries grade and whole parts, to_json reads them
        flat = Cone(top_outer_diameter=100, bottom_outer_diameter=250, height=300,
                    thickness=2, split=2, grade="S275JR", quantity=3).develop()
        cluster = self._carica(flat)
        self.assertEqual(cluster["grade"], "S275JR")
        self.assertEqual(cluster["quantity"], 6)

    def test_to_json_arguments_win_over_the_generator(self):
        flat = BentProfile(flanges=[50, 80, 50], bends=[Bend(angle=90), Bend(angle=90)],
                           thickness=2, width=300, grade="S275JR", quantity=3).develop()
        cluster = self._carica(flat, grade="S355JR", quantity=5)
        self.assertEqual(cluster["grade"], "S355JR")
        self.assertEqual(cluster["quantity"], 5)

    def test_without_grade_it_stays_nd(self):
        flat = Cylinder(outer_diameter=150, height=500, thickness=2).develop()
        self.assertNotIn("grade", flat.meta)
        self.assertNotIn("quantity", flat.meta)
        cluster = self._carica(flat)
        self.assertEqual(cluster["grade"], "N/D")
        self.assertEqual(cluster["quantity"], 1)

    def test_quantity_below_one_is_refused(self):
        with self.assertRaises(ValueError):
            Cylinder(outer_diameter=150, height=500, thickness=2, quantity=0).develop()

    def test_spessore_zero_resta_nd(self):
        flat = Cylinder(outer_diameter=150, height=500).develop()
        with self.assertWarns(UserWarning):
            cluster = self._carica(flat, grade="S275JR")
        self.assertEqual(cluster["thickness_mm"], "N/D")


if __name__ == "__main__":
    unittest.main()
