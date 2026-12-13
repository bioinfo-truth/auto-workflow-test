import unittest

from delivery_clock import format_elapsed


class FormatElapsedTests(unittest.TestCase):
    def test_elapsed_time(self):
        for seconds, expected in (
            (0, "00:00:00"),
            (59, "00:00:59"),
            (60, "00:01:00"),
            (3599, "00:59:59"),
            (3600, "01:00:00"),
            (86400, "24:00:00"),
            (360001, "100:00:01"),
        ):
            with self.subTest(seconds=seconds):
                self.assertEqual(format_elapsed(seconds), expected)

    def test_negative_seconds(self):
        with self.assertRaises(ValueError):
            format_elapsed(-1)

    def test_non_integer_seconds(self):
        for value in (True, False, 1.0, -0.5, "60", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    format_elapsed(value)
