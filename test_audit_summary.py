import json
from pathlib import Path
import subprocess
import sys
import unittest


CLI = Path(__file__).resolve().with_name("audit_summary.py")


class AuditSummaryCliTests(unittest.TestCase):
    def run_cli(self, input_text, *args):
        return subprocess.run(
            [sys.executable, str(CLI), *args],
            input=input_text,
            text=True,
            capture_output=True,
        )

    def assert_summary(self, records, counts, keys):
        result = self.run_cli(json.dumps(records))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            json.loads(result.stdout),
            {"phase_counts": counts, "acceptable_keys": keys},
        )

    def test_readme_sample(self):
        self.assert_summary(
            [
                {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
                {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
                {"key": "DEMO-3", "phase": "ready", "evidence": "none"},
            ],
            {"waiting": 1, "ready": 2},
            ["DEMO-2"],
        )

    def test_empty_batch(self):
        self.assert_summary([], {"waiting": 0, "ready": 0}, [])

    def test_pretty_output_changes_only_json_formatting(self):
        input_text = json.dumps([
            {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
            {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
        ])
        compact = self.run_cli(input_text)
        pretty = self.run_cli(input_text, "--pretty")
        for result in (compact, pretty):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")

        self.assertEqual(
            compact.stdout,
            '{"phase_counts": {"waiting": 1, "ready": 1}, '
            '"acceptable_keys": ["DEMO-2"]}\n',
        )
        self.assertEqual(json.loads(pretty.stdout), json.loads(compact.stdout))
        self.assertGreater(len(pretty.stdout.splitlines()), 1)

    def test_counts_all_phases_and_preserves_accepted_key_order(self):
        self.assert_summary(
            [
                {"key": "DEMO-9", "phase": "ready", "evidence": "test receipt"},
                {"key": "DEMO-6", "phase": "blocked", "evidence": "test receipt"},
                {"key": "DEMO-8", "phase": "Ready", "evidence": "test receipt"},
                {"key": "DEMO-7", "phase": "ready", "evidence": "Test receipt"},
                {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"},
                {"key": "DEMO-4", "phase": "blocked", "evidence": "none"},
            ],
            {"waiting": 0, "ready": 3, "blocked": 2, "Ready": 1},
            ["DEMO-9", "DEMO-1"],
        )

    def test_duplicate_key_rejects_entire_batch(self):
        for first_phase, first_evidence in (
            ("ready", "test receipt"),
            ("blocked", "none"),
            ("waiting", "none"),
        ):
            with self.subTest(first_phase=first_phase):
                records = [
                    {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"},
                    {"key": "DEMO-DUP", "phase": first_phase, "evidence": first_evidence},
                    {"key": "DEMO-DUP", "phase": "waiting", "evidence": "none"},
                ]
                result = self.run_cli(json.dumps(records))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("duplicate key 'DEMO-DUP'", result.stderr)

    def test_invalid_input_reports_error_without_summary(self):
        for input_text, diagnostic in (
            ("[", "Expecting value"),
            ("{}", "JSON array"),
            ("[null]", "record 1 must be an object"),
            ('[{"key": "DEMO-1", "phase": "ready"}]', "record 1 requires"),
        ):
            for args in ((), ("--pretty",)):
                with self.subTest(input_text=input_text, args=args):
                    result = self.run_cli(input_text, *args)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(diagnostic, result.stderr)


if __name__ == "__main__":
    unittest.main()
