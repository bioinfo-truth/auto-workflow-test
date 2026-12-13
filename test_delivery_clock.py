import unittest

from delivery_clock import format_elapsed, parse_elapsed


class FormatElapsedTests(unittest.TestCase):
    def test_long_hours(self):
        for digits in (4300, 4301):
            with self.subTest(digits=digits):
                seconds = 3600 * 10**(digits - 1)
                expected = "1" + "0" * (digits - 1) + ":00:00"
                self.assertEqual(format_elapsed(seconds), expected)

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


class ParseElapsedTests(unittest.TestCase):
    def test_long_hours(self):
        for digits in (4300, 4301):
            with self.subTest(digits=digits):
                text = "1" + "0" * (digits - 1) + ":00:00"
                self.assertEqual(parse_elapsed(text), 3600 * 10**(digits - 1))

    def test_round_trip(self):
        for seconds in (0, 59, 60, 3599, 3600, 86400, 360001, 10**100 * 3600 + 3599):
            with self.subTest(seconds=seconds):
                self.assertEqual(parse_elapsed(format_elapsed(seconds)), seconds)

    def test_noncanonical_text(self):
        for text in (
            "", "1:00:00", "000:00:00", "0100:00:00", "-1:00:00",
            "00:60:00", "00:00:60", "00:1:00", "00:00:1",
            " 00:00:00", "00:00:00 ", "00:00:00\n",
            "００:00:00", "00:０１:00", "00:00:０１", "00：00：00",
        ):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_elapsed(text)

    def test_non_string(self):
        for value in (None, 0, True, b"00:00:00"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    parse_elapsed(value)
