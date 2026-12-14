from copy import deepcopy
import json
from pathlib import Path
import unittest

from delivery_window_demo import window_summary


class WindowSummaryTests(unittest.TestCase):
    def test_contract_example_counts_each_tie(self):
        rows = [{"seconds": value} for value in [0, 5, 5, 9]]
        summary = window_summary(rows, 5)
        self.assertEqual(summary, {"total": 4, "within": 3, "limit": 5})
        for value in summary.values():
            self.assertIs(type(value), int)

        path = Path(__file__).with_name("window_contract.json")
        contract = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(contract["example"], summary)
        self.assertEqual(contract["fields"], dict.fromkeys(summary, "integer"))
        self.assertEqual(
            contract["units"],
            {"total": "records", "within": "records", "limit": "seconds"},
        )

    def test_empty_batch(self):
        self.assertEqual(window_summary([], 5), {"total": 0, "within": 0, "limit": 5})

    def test_all_over_limit(self):
        self.assertEqual(
            window_summary([{"seconds": 6}], 5),
            {"total": 1, "within": 0, "limit": 5},
        )

    def test_zero_limit_preserves_unsorted_rows(self):
        rows = [{"key": "A", "seconds": 1}, {"key": "B", "seconds": 0}]
        original = deepcopy(rows)
        self.assertEqual(window_summary(rows, 0), {"total": 2, "within": 1, "limit": 0})
        self.assertEqual(rows, original)


if __name__ == "__main__":
    unittest.main()
