from copy import deepcopy
import unittest

from delivery_latency import percentiles


def make_rows(seconds):
    return [
        {"key": f"K{i}", "team": "red", "seconds": value}
        for i, value in enumerate(seconds)
    ]


class LatencyBoundaryTests(unittest.TestCase):
    def assert_percentiles(self, rows, p50, p95):
        original = deepcopy(rows)
        self.assertEqual(percentiles(rows), {"p50": p50, "p95": p95})
        self.assertEqual(rows, original)

    def test_nearest_ranks_around_multiples_of_twenty(self):
        # Sorted seconds start at 0, 0, 20, 30, ... . The p95 ranks are
        # 19, 19, 20 and 38, 38, 39 respectively (one-based).
        cases = [
            (19, 90, 180),
            (20, 90, 180),
            (21, 100, 190),
            (39, 190, 370),
            (40, 190, 370),
            (41, 200, 380),
        ]
        for size, p50, p95 in cases:
            with self.subTest(size=size):
                seconds = [0, 0] + list(range(20, size * 10, 10))
                rows = make_rows(seconds[::2] + seconds[1::2])
                self.assert_percentiles(rows, p50, p95)

    def test_small_batch_uses_observed_values_at_ceiling_ranks(self):
        # Ranks 2 and 3 select 7 and 100. Flooring p95 selects 7.
        self.assert_percentiles(make_rows([100, 0, 7]), 7, 100)

    def test_permutation_preserves_ties_and_zero_median(self):
        rows = make_rows([12, 0, 50, 0])
        self.assert_percentiles(rows, 0, 50)
        self.assert_percentiles(rows[2:] + rows[:2], 0, 50)


if __name__ == "__main__":
    unittest.main()
