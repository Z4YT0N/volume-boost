import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import boost_logic as bl


class TestBoostLogic(unittest.TestCase):
    def test_100_percent_is_zero_db(self):
        self.assertAlmostEqual(bl.percent_to_db(100), 0.0, places=3)

    def test_200_percent_is_about_6db(self):
        self.assertAlmostEqual(bl.percent_to_db(200), 6.0206, places=3)

    def test_400_percent_is_about_12db(self):
        self.assertAlmostEqual(bl.percent_to_db(400), 12.0412, places=3)

    def test_db_to_percent_roundtrip(self):
        for p in (100, 150, 200, 333, 400):
            self.assertAlmostEqual(bl.db_to_percent(bl.percent_to_db(p)), p, places=2)

    def test_clamp_below_min(self):
        self.assertEqual(bl.clamp_percent(50), bl.MIN_PERCENT)

    def test_clamp_above_max(self):
        self.assertEqual(bl.clamp_percent(9000), bl.MAX_PERCENT)

    def test_clamp_within_range(self):
        self.assertEqual(bl.clamp_percent(250), 250)

    def test_zero_db_maps_to_100_percent(self):
        self.assertAlmostEqual(bl.db_to_percent(0.0), 100.0, places=3)


if __name__ == "__main__":
    unittest.main()
