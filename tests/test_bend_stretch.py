"""
tests/test_bend_stretch.py

`bend_stretch(angles_deg, thickness, total=... | delta_k=...)` (MAP.md D98):
the length a bend adds when its K is raised, `angle_rad * t * ΔK`. A total
alone is spread with the same ΔK on every bend; `delta_k` sets each bend on
its own.
"""
import math
import unittest
import warnings

from snapbend import bend_stretch


class TestBendStretch(unittest.TestCase):

    def test_total_is_spread_with_one_delta_k(self):
        rows = bend_stretch([90, 45], thickness=2.0, total=3.0)
        dk = 3.0 / (2.0 * (math.pi / 2 + math.pi / 4))
        self.assertEqual([r.delta_k for r in rows], [dk, dk])
        self.assertAlmostEqual(sum(r.by for r in rows), 3.0, places=12)
        self.assertAlmostEqual(rows[0].by, 2 * rows[1].by, places=12)   # 90° takes twice 45°

    def test_two_90_degree_bends_split_the_total_in_half(self):
        rows = bend_stretch([90, 90], thickness=0.8, total=2.0)
        self.assertAlmostEqual(rows[0].by, 1.0, places=12)
        self.assertAlmostEqual(rows[1].by, 1.0, places=12)

    def test_each_bend_with_its_own_delta_k(self):
        rows = bend_stretch([90, 90], thickness=6.0, delta_k=[0.1, 0.0])
        self.assertAlmostEqual(rows[0].by, math.pi / 2 * 6.0 * 0.1, places=12)
        self.assertEqual(rows[1].by, 0.0)

    def test_new_k_from_the_current_k(self):
        rows = bend_stretch([90, 90], thickness=6.0, delta_k=[0.05, 0.0], k=[0.40, 0.42])
        self.assertAlmostEqual(rows[0].new_k, 0.45, places=12)
        self.assertAlmostEqual(rows[1].new_k, 0.42, places=12)
        self.assertIsNone(bend_stretch([90], thickness=6.0, delta_k=[0.05])[0].new_k)

    def test_warns_when_the_new_k_leaves_the_range(self):
        # 2 mm on two 90° bends of 0.8 mm: ΔK 0.796, K 0.496 -> 1.29
        with self.assertWarnsRegex(UserWarning, "bend 1 .*1.2918, outside"):
            rows = bend_stretch([90, 90], thickness=0.8, total=2.0, k=[0.496, 0.496])
        self.assertAlmostEqual(rows[0].by, 1.0, places=12)   # numbers still returned

    def test_warns_without_k_when_delta_k_is_wider_than_the_range(self):
        with self.assertWarnsRegex(UserWarning, "K unknown, but .* from any starting K"):
            bend_stretch([90, 90], thickness=0.8, total=2.0)

    def test_an_unknown_k_is_none(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            rows = bend_stretch([90, 90], thickness=2.0, delta_k=[0.1, 0.1], k=[None, 0.3])
        self.assertIsNone(rows[0].new_k)
        self.assertAlmostEqual(rows[1].new_k, 0.4, places=12)

    def test_a_negative_total_shortens(self):
        rows = bend_stretch([90, 90], thickness=6.0, total=-1.0, k=[0.4, 0.4])
        self.assertAlmostEqual(sum(r.by for r in rows), -1.0, places=12)
        self.assertLess(rows[0].new_k, 0.4)

    def test_a_plausible_stretch_is_silent(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            bend_stretch([90, 90], thickness=0.8, total=0.1, k=[0.35, 0.35])

    def test_needs_exactly_one_of_total_and_delta_k(self):
        with self.assertRaises(ValueError):
            bend_stretch([90], thickness=2.0)
        with self.assertRaises(ValueError):
            bend_stretch([90], thickness=2.0, total=1.0, delta_k=[0.1])

    def test_refuses_bad_input(self):
        for kwargs in (dict(angles_deg=[], thickness=2.0, total=1.0),
                       dict(angles_deg=[0], thickness=2.0, total=1.0),
                       dict(angles_deg=[190], thickness=2.0, total=1.0),
                       dict(angles_deg=[90], thickness=0.0, total=1.0),
                       dict(angles_deg=[90, 90], thickness=2.0, delta_k=[0.1]),
                       dict(angles_deg=[90, 90], thickness=2.0, total=1.0, k=[0.4])):
            with self.subTest(**kwargs), self.assertRaises(ValueError):
                bend_stretch(**kwargs)


if __name__ == "__main__":
    unittest.main()
