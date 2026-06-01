import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import apo_config as ac
from controller import BoostController


class TestController(unittest.TestCase):
    def _tmp(self, text="Preamp: 0 dB\n"):
        fd, path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_set_percent_writes_db(self):
        path = self._tmp()
        c = BoostController(path)
        c.set_percent(200)
        self.assertAlmostEqual(ac.read_gain_db(path), 6.0, places=1)

    def test_disable_forces_zero_db_but_keeps_percent(self):
        path = self._tmp()
        c = BoostController(path)
        c.set_percent(300)
        c.set_enabled(False)
        self.assertEqual(c.percent, 300)
        self.assertAlmostEqual(ac.read_gain_db(path), 0.0, places=1)
        c.set_enabled(True)
        self.assertGreater(ac.read_gain_db(path), 9.0)

    def test_reset_returns_to_100(self):
        path = self._tmp("Preamp: 9.0 dB\n")
        c = BoostController(path)
        c.reset()
        self.assertEqual(c.percent, 100)
        self.assertAlmostEqual(ac.read_gain_db(path), 0.0, places=1)

    def test_loads_existing_gain_on_start(self):
        path = self._tmp("Preamp: 6.0 dB\n")
        c = BoostController(path)
        self.assertAlmostEqual(c.percent, 200, delta=1)
        self.assertTrue(c.enabled)


if __name__ == "__main__":
    unittest.main()
