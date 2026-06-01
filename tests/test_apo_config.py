import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import apo_config as ac


class TestApoConfig(unittest.TestCase):
    def _tmp(self, text):
        fd, path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_read_existing_preamp(self):
        path = self._tmp("Preamp: 6 dB\nGraphicEQ: 0\n")
        self.assertAlmostEqual(ac.read_gain_db(path), 6.0)

    def test_read_signed_preamp(self):
        path = self._tmp("Preamp: +3.5 dB\n")
        self.assertAlmostEqual(ac.read_gain_db(path), 3.5)

    def test_read_missing_preamp_defaults_zero(self):
        path = self._tmp("GraphicEQ: 0\n")
        self.assertEqual(ac.read_gain_db(path), 0.0)

    def test_write_replaces_existing_preamp_only(self):
        path = self._tmp("Preamp: 0 dB\nGraphicEQ: 25.0 0; 40.0 0\n")
        ac.write_gain_db(path, 9.0)
        with open(path, encoding="utf-8") as f:
            content = f.read()
        self.assertIn("Preamp: 9.0 dB", content)
        self.assertIn("GraphicEQ: 25.0 0; 40.0 0", content)
        self.assertEqual(content.count("Preamp:"), 1)
        self.assertAlmostEqual(ac.read_gain_db(path), 9.0)

    def test_write_appends_preamp_when_missing(self):
        path = self._tmp("GraphicEQ: 0\n")
        ac.write_gain_db(path, 4.0)
        self.assertAlmostEqual(ac.read_gain_db(path), 4.0)

    def test_write_to_empty_file(self):
        path = self._tmp("")
        ac.write_gain_db(path, 2.0)
        self.assertAlmostEqual(ac.read_gain_db(path), 2.0)

    def test_is_apo_installed_false_for_missing(self):
        self.assertFalse(ac.is_apo_installed(r"X:\nope\config.txt"))

    def test_is_apo_installed_true_for_existing(self):
        path = self._tmp("Preamp: 0 dB\n")
        self.assertTrue(ac.is_apo_installed(path))


if __name__ == "__main__":
    unittest.main()
