import unittest

from acceptance import is_accepted


class RecordAcceptanceTests(unittest.TestCase):
    def test_demo_1_rejects_waiting_without_receipt(self):
        record = {"key": "DEMO-1", "phase": "waiting", "evidence": "none"}
        self.assertFalse(is_accepted(record))

    def test_demo_2_accepts_ready_with_receipt(self):
        record = {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"}
        self.assertTrue(is_accepted(record))

    def test_demo_3_rejects_ready_without_receipt(self):
        record = {"key": "DEMO-3", "phase": "ready", "evidence": "none"}
        self.assertFalse(is_accepted(record))

    def test_rejects_waiting_with_receipt(self):
        record = {"phase": "waiting", "evidence": "test receipt"}
        self.assertFalse(is_accepted(record))

    def test_record_with_same_receipt_is_accepted_after_becoming_ready(self):
        record = {"key": "DEMO-4", "phase": "waiting", "evidence": "test receipt"}
        self.assertFalse(is_accepted(record))

        record["phase"] = "ready"
        self.assertTrue(is_accepted(record))
