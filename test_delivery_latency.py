from copy import deepcopy
import unittest

from delivery_latency import percentiles


class DeliveryLatencyTests(unittest.TestCase):
    def test_empty_rows_return_none_percentiles(self):
        self.assertEqual(percentiles([]), {"p50": None, "p95": None})

    def test_zero_second_singleton(self):
        self.assertEqual(
            percentiles([{"key": "A", "team": "red", "seconds": 0}]),
            {"p50": 0, "p95": 0},
        )

    def test_tied_unsorted_observations_use_nearest_rank(self):
        rows = [
            {"key": "A", "team": "red", "seconds": 8},
            {"key": "B", "team": "blue", "seconds": 2},
            {"key": "C", "team": "red", "seconds": 8},
            {"key": "D", "team": "green", "seconds": 5},
        ]
        original = deepcopy(rows)

        self.assertEqual(percentiles(rows), {"p50": 5, "p95": 8})
        self.assertEqual(rows, original)

    def test_reverse_ordered_twenty_record_batch(self):
        rows = [
            {"key": f"K{seconds}", "team": "red", "seconds": seconds}
            for seconds in reversed(range(20))
        ]
        self.assertEqual(percentiles(rows), {"p50": 9, "p95": 18})


if __name__ == "__main__":
    unittest.main()
