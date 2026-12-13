from copy import deepcopy
import unittest

from delivery_teams import rollup


class DeliveryTeamRollupTests(unittest.TestCase):
    def test_empty_rows(self):
        self.assertEqual(rollup([]), {})

    def test_zero_second_singleton(self):
        self.assertEqual(
            rollup([{"key": "A", "team": "alpha", "seconds": 0}]),
            {"alpha": {"count": 1, "total": 0, "max": 0}},
        )

    def test_interleaved_unsorted_rows_roll_up_each_team_without_mutation(self):
        rows = [
            {"key": "A", "team": "alpha", "seconds": 8},
            {"key": "B", "team": "beta", "seconds": 0},
            {"key": "C", "team": "gamma", "seconds": 4},
            {"key": "D", "team": "alpha", "seconds": 3},
            {"key": "E", "team": "beta", "seconds": 7},
            {"key": "F", "team": "gamma", "seconds": 4},
            {"key": "G", "team": "beta", "seconds": 7},
        ]
        original_rows = deepcopy(rows)

        self.assertEqual(
            rollup(rows),
            {
                "alpha": {"count": 2, "total": 11, "max": 8},
                "beta": {"count": 3, "total": 14, "max": 7},
                "gamma": {"count": 2, "total": 8, "max": 4},
            },
        )
        self.assertEqual(rows, original_rows)
