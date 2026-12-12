import unittest

from acceptance import is_accepted, rejection_reason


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

    def test_rejection_reasons_and_acceptance_agree(self):
        cases = (
            (
                "README DEMO-1",
                {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
                "phase_not_ready",
            ),
            (
                "README DEMO-2",
                {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
                None,
            ),
            (
                "README DEMO-3",
                {"key": "DEMO-3", "phase": "ready", "evidence": "none"},
                "evidence_mismatch",
            ),
            (
                "waiting with a receipt",
                {"phase": "waiting", "evidence": "test receipt"},
                "phase_not_ready",
            ),
            (
                "unknown phase",
                {"phase": "archived", "evidence": "test receipt"},
                "phase_not_ready",
            ),
            ("missing phase", {"evidence": "test receipt"}, "phase_not_ready"),
            ("missing evidence", {"phase": "ready"}, "evidence_mismatch"),
            ("both missing", {}, "phase_not_ready"),
            (
                "both mismatched",
                {"phase": "archived", "evidence": "unverified"},
                "phase_not_ready",
            ),
            (
                "phase case",
                {"phase": "READY", "evidence": "test receipt"},
                "phase_not_ready",
            ),
            (
                "phase leading whitespace",
                {"phase": " ready", "evidence": "test receipt"},
                "phase_not_ready",
            ),
            (
                "phase trailing whitespace",
                {"phase": "ready ", "evidence": "test receipt"},
                "phase_not_ready",
            ),
            (
                "evidence case",
                {"phase": "ready", "evidence": "Test Receipt"},
                "evidence_mismatch",
            ),
            (
                "evidence leading whitespace",
                {"phase": "ready", "evidence": " test receipt"},
                "evidence_mismatch",
            ),
            (
                "evidence trailing whitespace",
                {"phase": "ready", "evidence": "test receipt "},
                "evidence_mismatch",
            ),
            ("exact match without a key", {"phase": "ready", "evidence": "test receipt"}, None),
        )

        for name, record, expected_reason in cases:
            with self.subTest(case=name):
                original = record.copy()

                reason = rejection_reason(record)
                self.assertEqual(reason, expected_reason)
                self.assertEqual(record, original)

                self.assertIs(is_accepted(record), reason is None)
                self.assertEqual(record, original)
