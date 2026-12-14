import unittest

from delivery_rollup import summarize_elapsed


class DeliveryRollupTests(unittest.TestCase):
    def test_mixed_batch_and_input_order(self):
        rows = [
            ("a", 1, 0, 0),
            ("a", 2, 10, 70),
            ("a", 2, 10, 70),
            ("b", 1, 0, 90000),
            ("b", 2, 30, None),
            ("c", 1, 4, 3),
            ("c", 2, 0, 120),
        ]
        original = rows.copy()
        self.assertEqual(summarize_elapsed(rows), {
            "valid": 4, "duplicate": 1, "incomplete": 1, "invalid": 1,
            "p50_seconds": 60, "p50_text": "00:01:00",
            "p90_seconds": 90000, "p90_text": "25:00:00",
        })
        self.assertEqual(rows, original)

    def test_no_valid_durations(self):
        pending = ("a", 1, 10, None)
        reversed_times = ("b", 1, 10, 9)
        for rows, duplicate, incomplete, invalid in [
            ([], 0, 0, 0),
            ([pending], 0, 1, 0),
            ([reversed_times], 0, 0, 1),
            ([pending, reversed_times, pending, pending, reversed_times], 3, 1, 1),
        ]:
            with self.subTest(rows=rows):
                self.assertEqual(summarize_elapsed(rows), {
                    "valid": 0, "duplicate": duplicate,
                    "incomplete": incomplete, "invalid": invalid,
                    "p50_seconds": None, "p50_text": None,
                    "p90_seconds": None, "p90_text": None,
                })

    def test_zero_seconds(self):
        result = summarize_elapsed([("a", 1, 7, 7)])
        for p in (50, 90):
            self.assertEqual(result[f"p{p}_seconds"], 0)
            self.assertEqual(result[f"p{p}_text"], "00:00:00")

    def test_nearest_ranks_from_generator(self):
        durations = [7, 10, 2, 4, 1, 6, 9, 8, 3, 5, 11]
        for size, p50, p90 in [(10, 5, 9), (11, 6, 10)]:
            with self.subTest(size=size):
                rows = (("a", i, 20, 20 + d) for i, d in enumerate(durations[:size]))
                result = summarize_elapsed(rows)
                self.assertEqual(result["valid"], size)
                self.assertEqual(result["p50_seconds"], p50)
                self.assertEqual(result["p90_seconds"], p90)

    def test_conflicting_times(self):
        for first, second in [
            ((2, 4), (2, 5)),
            ((2, 4), (3, 4)),
            ((2, 4), (3, 5)),
            ((2, None), (2, 4)),
            ((2, None), (3, None)),
            ((2, 1), (2, 0)),
        ]:
            with self.subTest(first=first, second=second):
                rows = [("a", 1, *first), ("b", 1, 0, 3), ("a", 1, *second)]
                with self.assertRaises(ValueError):
                    summarize_elapsed(rows)


if __name__ == "__main__":
    unittest.main()
