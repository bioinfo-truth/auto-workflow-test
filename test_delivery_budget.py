from copy import deepcopy
import unittest

from delivery_budget import breaches


class DeliveryBudgetTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(breaches([], 10), [])

    def test_singleton_above_threshold(self):
        self.assertEqual(
            breaches([{"key": "A", "team": "red", "seconds": 11}], 10),
            ["A"],
        )

    def test_zero_seconds_with_zero_limit_is_not_a_breach(self):
        self.assertEqual(
            breaches([{"key": "A", "team": "red", "seconds": 0}], 0),
            [],
        )

    def test_unsorted_batch_sorts_breaches_without_mutating_rows(self):
        rows = [
            {"key": "zeta", "team": "blue", "seconds": 8},
            {"key": "exact", "team": "red", "seconds": 5},
            {"key": "beta", "team": "green", "seconds": 12},
            {"key": "below", "team": "red", "seconds": 3},
            {"key": "alpha", "team": "blue", "seconds": 12},
            {"key": "gamma", "team": "green", "seconds": 8},
        ]
        original_rows = deepcopy(rows)

        self.assertEqual(breaches(rows, 5), ["alpha", "beta", "gamma", "zeta"])
        self.assertEqual(rows, original_rows)


if __name__ == "__main__":
    unittest.main()
