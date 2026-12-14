from copy import deepcopy
import unittest

from delivery_budget import breaches


class BudgetOrderTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"key": "éclair", "team": "red", "seconds": 8},
            {"key": "idle", "team": "blue", "seconds": 0},
            {"key": "zulu", "team": "green", "seconds": 12},
            {"key": "alpha", "team": "blue", "seconds": 8},
            {"key": "brief", "team": "green", "seconds": 3},
            {"key": "Beta", "team": "red", "seconds": 8},
            {"key": "delta", "team": "blue", "seconds": 12},
        ]

    def test_strict_limits_and_tie_order_across_permutations(self):
        cases = {
            0: ["delta", "zulu", "Beta", "alpha", "éclair", "brief"],
            3: ["delta", "zulu", "Beta", "alpha", "éclair"],
            7: ["delta", "zulu", "Beta", "alpha", "éclair"],
            8: ["delta", "zulu"],
            12: [],
        }
        orders = {
            "original": self.rows,
            "reversed": self.rows[::-1],
            "rotated": self.rows[3:] + self.rows[:3],
        }
        for name, order in orders.items():
            for limit, expected in cases.items():
                with self.subTest(order=name, limit=limit):
                    rows = deepcopy(order)
                    self.assertEqual(breaches(rows, limit), expected)
                    self.assertEqual(rows, order)

    def test_raising_limit_preserves_survivor_order(self):
        seconds = {row["key"]: row["seconds"] for row in self.rows}
        previous = breaches(self.rows, 0)
        for limit in (2, 3, 8, 11, 12):
            with self.subTest(limit=limit):
                expected = [key for key in previous if seconds[key] > limit]
                current = breaches(self.rows, limit)
                self.assertEqual(current, expected)
                previous = current


if __name__ == "__main__":
    unittest.main()
