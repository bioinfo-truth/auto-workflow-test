import unittest

from workflow_ready import count_ready


class WorkflowReadyTests(unittest.TestCase):
    def test_empty_input_returns_zero(self):
        self.assertEqual(count_ready([]), 0)

    def test_counts_mixed_case_and_surrounding_whitespace(self):
        self.assertEqual(count_ready(["READY", " ReAdY ", "\tready\n", "waiting"]), 3)

    def test_ignores_nonmatching_statuses(self):
        self.assertEqual(count_ready(["waiting", "not ready", "already", "ready!", "", " "]), 0)

    def test_ignores_blank_and_partial_matches_in_mixed_batch(self):
        blank_statuses = ["", "  ", "\t\n"]
        statuses = [*blank_statuses, "not ready", "ready now", " READY ", "ready"]

        self.assertEqual(count_ready(statuses), 2)
        self.assertEqual(count_ready(blank_statuses), 0)

    def test_ignores_unicode_near_matches(self):
        statuses = ["ＲＥＡＤＹ", "rea\u200bdy", "ready！", " READY ", "ready"]
        self.assertEqual(count_ready(statuses), 2)

    def test_counts_duplicate_ready_entries_individually(self):
        self.assertEqual(count_ready(["ready", "ready", "waiting", "ready"]), 3)

    def test_single_pass_generator_strips_only_surrounding_unicode_whitespace(self):
        statuses = (
            value for value in ("\u00a0READY\u2003", "re ady", "waiting", "ready")
        )
        self.assertEqual(count_ready(statuses), 2)
