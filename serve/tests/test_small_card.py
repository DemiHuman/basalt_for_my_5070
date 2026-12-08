"""The small-card defaults: which engine words a card under 16 GiB gets, and which flags still win over them."""
import os
import unittest
from unittest import mock

from serve import config


class SmallCardDefaults(unittest.TestCase):
    def words(self, args, total, gpu="0"):
        with mock.patch.object(config, "main_card_mib", return_value=total):
            return config.small_card_words(args, gpu)

    def test_defaults_under_16_gib(self):
        self.assertEqual(self.words(["--model", "m.basalt"], 12227),
                         ["--kv", "int8", "--max-running", "8", "--vram-reserve-mib", "256"])

    def test_nothing_at_16_gib(self):
        self.assertEqual(self.words(["--model", "m.basalt"], 16384), [])

    def test_explicit_flags_win(self):
        self.assertEqual(self.words(["--kv", "fp16", "--max-running", "2", "--vram-reserve-mib=900"], 12227), [])

    def test_one_explicit_flag_leaves_the_rest(self):
        self.assertEqual(self.words(["--kv", "nvfp4"], 8000),
                         ["--max-running", "8", "--vram-reserve-mib", "256"])

    def test_no_card(self):
        self.assertEqual(self.words([], None), [])

    def test_off_switch(self):
        with mock.patch.dict(os.environ, {"BASALT_SMALL_CARD_DEFAULTS": "0"}):
            self.assertEqual(config.small_card_enabled(), False)
            self.assertEqual(self.words([], 12227), [])

    def test_on_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("BASALT_SMALL_CARD_DEFAULTS", None)
            self.assertTrue(config.small_card_enabled())


if __name__ == "__main__":
    unittest.main()
