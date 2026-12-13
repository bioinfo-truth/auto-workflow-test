from copy import deepcopy
import unittest

from delivery_teams import rollup


class TeamPartitionTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"key": "A", "team": "alpha", "seconds": 9},
            {"key": "B", "team": "東京", "seconds": 3},
            {"key": "C", "team": "idle", "seconds": 0},
            {"key": "D", "team": "alpha", "seconds": 2},
            {"key": "E", "team": "東京", "seconds": 7},
            {"key": "F", "team": "alpha", "seconds": 9},
            {"key": "G", "team": "idle", "seconds": 0},
            {"key": "H", "team": "東京", "seconds": 5},
            {"key": "I", "team": "alpha", "seconds": 4},
        ]
        self.expected = {
            "alpha": {"count": 4, "total": 24, "max": 9},
            "東京": {"count": 3, "total": 15, "max": 7},
            "idle": {"count": 2, "total": 0, "max": 0},
        }

    def rollup_unchanged(self, rows):
        original = deepcopy(rows)
        result = rollup(rows)
        self.assertEqual(rows, original)
        return result

    def check_partitions(self, rows):
        full = self.rollup_unchanged(rows)
        self.assertEqual(full, self.expected)

        # Repeated boundaries give an empty partition between nonempty ones.
        for cuts in ((1, 6), (2, 2, 5, 8), (4, 7)):
            with self.subTest(cuts=cuts):
                boundaries = (0, *cuts, len(rows))
                combined = {}
                for start, end in zip(boundaries, boundaries[1:]):
                    part = self.rollup_unchanged(rows[start:end])
                    if start == end:
                        self.assertEqual(part, {})
                    for team, stats in part.items():
                        acc = combined.setdefault(team, {"count": 0, "total": 0, "max": 0})
                        acc["count"] += stats["count"]
                        acc["total"] += stats["total"]
                        acc["max"] = max(acc["max"], stats["max"])

                self.assertEqual(combined, self.expected)
                self.assertEqual(combined, full)

    def test_interleaved_partitions(self):
        self.check_partitions(self.rows)

    def test_permuted_partitions(self):
        self.check_partitions(self.rows[1::2] + self.rows[::2])
