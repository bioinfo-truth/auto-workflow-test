import unittest

from workflow_ready import count_ready


class WorkflowReadyTests(unittest.TestCase):
    def test_empty_input_returns_zero(self):
        self.assertEqual(count_ready([]), 0)

    def test_counts_mixed_case_and_surrounding_whitespace(self):
        self.assertEqual(count_ready(["READY", " ReAdY ", "\tready\n", "waiting"]), 3)

    def test_ignores_nonmatching_statuses(self):
        self.assertEqual(count_ready(["waiting", "not ready", "already", "ready!", "", " "]), 0)

    def test_counts_duplicate_ready_entries_individually(self):
        self.assertEqual(count_ready(["ready", "ready", "waiting", "ready"]), 3)
