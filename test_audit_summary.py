from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from audit_summary import summarize


CLI = Path(__file__).resolve().with_name("audit_summary.py")
CLI_MODES = (
    (),
    ("--pretty",),
    ("--explain",),
    ("--explain", "--pretty"),
    ("--pretty", "--explain"),
)
README_RECORDS = [
    {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
    {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
    {"key": "DEMO-3", "phase": "ready", "evidence": "none"},
]


class AuditSummaryApiTests(unittest.TestCase):
    def test_readme_sample_in_all_modes(self):
        summary = {
            "phase_counts": {"waiting": 1, "ready": 2},
            "acceptable_keys": ["DEMO-2"],
        }
        self.assertEqual(summarize(README_RECORDS), summary)
        self.assertEqual(summarize(README_RECORDS, explain=False), summary)
        self.assertEqual(
            summarize(README_RECORDS, explain=True),
            {
                **summary,
                "rejections": [
                    {"key": "DEMO-1", "reason": "phase_not_ready"},
                    {"key": "DEMO-3", "reason": "evidence_mismatch"},
                ],
            },
        )

    def test_unicode_keys_preserve_exact_identity_in_all_modes(self):
        records = [
            {"key": "审计-01", "phase": "waiting", "evidence": "test receipt"},
            {"key": "审计-０１", "phase": "ready", "evidence": "test receipt"},
        ]
        original_records = [record.copy() for record in records]
        summary = {
            "phase_counts": {"waiting": 1, "ready": 1},
            "acceptable_keys": ["审计-０１"],
        }
        explained_summary = {
            **summary,
            "rejections": [{"key": "审计-01", "reason": "phase_not_ready"}],
        }

        for options, expected in (
            ({}, summary),
            ({"explain": False}, summary),
            ({"explain": True}, explained_summary),
        ):
            with self.subTest(options=options):
                self.assertEqual(summarize(records, **options), expected)
                self.assertEqual(records, original_records)

    def test_non_string_evidence_is_rejected_in_all_api_modes(self):
        records = [
            {"key": "NULL", "phase": "ready", "evidence": None},
            {"key": "FALSE", "phase": "ready", "evidence": False},
            {"key": "NUMBER", "phase": "ready", "evidence": 7},
            {"key": "ARRAY", "phase": "ready", "evidence": ["test receipt"]},
            {"key": "OBJECT", "phase": "ready", "evidence": {"receipt": "test receipt"}},
            {"key": "VALID", "phase": "ready", "evidence": "test receipt"},
            {"key": "WAIT", "phase": "waiting", "evidence": None},
        ]
        original_records = deepcopy(records)
        summary = {
            "phase_counts": {"waiting": 1, "ready": 6},
            "acceptable_keys": ["VALID"],
        }
        explained_summary = {
            **summary,
            "rejections": [
                {"key": "NULL", "reason": "evidence_mismatch"},
                {"key": "FALSE", "reason": "evidence_mismatch"},
                {"key": "NUMBER", "reason": "evidence_mismatch"},
                {"key": "ARRAY", "reason": "evidence_mismatch"},
                {"key": "OBJECT", "reason": "evidence_mismatch"},
                {"key": "WAIT", "reason": "phase_not_ready"},
            ],
        }

        for options, expected in (
            ({}, summary),
            ({"explain": False}, summary),
            ({"explain": True}, explained_summary),
        ):
            with self.subTest(options=options):
                self.assertEqual(summarize(records, **options), expected)
                self.assertEqual(records, original_records)

    def test_empty_batch_has_no_rejections(self):
        self.assertEqual(
            summarize([], explain=True),
            {
                "phase_counts": {"waiting": 0, "ready": 0},
                "acceptable_keys": [],
                "rejections": [],
            },
        )

    def test_all_accepted_batch_has_no_rejections(self):
        records = [
            {"key": "DEMO-9", "phase": "ready", "evidence": "test receipt"},
            {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"},
        ]
        self.assertEqual(
            summarize(records, explain=True),
            {
                "phase_counts": {"waiting": 0, "ready": 2},
                "acceptable_keys": ["DEMO-9", "DEMO-1"],
                "rejections": [],
            },
        )

    def test_mixed_batch_preserves_order_and_uses_exact_acceptance_rules(self):
        records = [
            {"key": "DEMO-9", "phase": "ready", "evidence": "test receipt"},
            {"key": "DEMO-8", "phase": "unknown", "evidence": "test receipt"},
            {"key": "DEMO-7", "phase": "ready", "evidence": "Test receipt"},
            {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"},
            {"key": "DEMO-6", "phase": "waiting", "evidence": "none"},
            {"key": "DEMO-3", "phase": "ready", "evidence": "test receipt "},
        ]
        self.assertEqual(
            summarize(records, explain=True),
            {
                "phase_counts": {"waiting": 1, "ready": 4, "unknown": 1},
                "acceptable_keys": ["DEMO-9", "DEMO-1"],
                "rejections": [
                    {"key": "DEMO-8", "reason": "phase_not_ready"},
                    {"key": "DEMO-7", "reason": "evidence_mismatch"},
                    {"key": "DEMO-6", "reason": "phase_not_ready"},
                    {"key": "DEMO-3", "reason": "evidence_mismatch"},
                ],
            },
        )

    def test_duplicate_key_after_valid_records_raises_in_both_modes(self):
        records = [
            {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"},
            {"key": "DEMO-DUP", "phase": "waiting", "evidence": "none"},
            {"key": "DEMO-DUP", "phase": "ready", "evidence": "test receipt"},
        ]
        for explain in (False, True):
            with self.subTest(explain=explain):
                with self.assertRaisesRegex(ValueError, "duplicate key 'DEMO-DUP'"):
                    summarize(records, explain=explain)

    def test_missing_required_fields_raise_in_both_modes(self):
        valid = {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"}
        second_record = {"key": "DEMO-2", "phase": "waiting", "evidence": "none"}
        for explain in (False, True):
            for missing_field in ("key", "phase", "evidence"):
                with self.subTest(explain=explain, missing_field=missing_field):
                    invalid = second_record.copy()
                    del invalid[missing_field]
                    with self.assertRaisesRegex(ValueError, "record 2 requires"):
                        summarize([valid, invalid], explain=explain)

    def test_non_string_key_or_phase_rejects_batch_in_both_api_modes(self):
        valid = {"key": "VALID", "phase": "ready", "evidence": "test receipt"}
        second = {"key": "SECOND", "phase": "waiting", "evidence": "test receipt"}
        invalid_values = (
            None,
            False,
            7,
            [{"value": False}],
            {"values": [7]},
        )
        diagnostic = "record 2 requires a string key, a string phase"

        for options in ({}, {"explain": True}):
            for field in ("key", "phase"):
                for value in invalid_values:
                    with self.subTest(options=options, field=field, value=value):
                        records = [valid.copy(), {**second, field: deepcopy(value)}]
                        original_records = deepcopy(records)

                        with self.assertRaisesRegex(ValueError, diagnostic):
                            summarize(records, **options)

                        self.assertEqual(records, original_records)
                        # JSON distinguishes booleans from equal integers, even when nested.
                        self.assertEqual(
                            json.dumps(records, sort_keys=True),
                            json.dumps(original_records, sort_keys=True),
                        )


class AuditSummaryCliTests(unittest.TestCase):
    def run_cli(self, input_text, *args):
        return subprocess.run(
            [sys.executable, "-B", str(CLI), *args],
            input=input_text.encode("utf-8"),
            capture_output=True,
        )

    def assert_summary(self, records, counts, keys):
        result = self.run_cli(json.dumps(records))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(
            json.loads(result.stdout),
            {"phase_counts": counts, "acceptable_keys": keys},
        )

    def assert_summary_modes(self, records, counts, keys, rejections):
        input_text = json.dumps(records)
        for args in CLI_MODES:
            with self.subTest(args=args):
                expected = {"phase_counts": counts, "acceptable_keys": keys}
                if "--explain" in args:
                    expected["rejections"] = rejections
                indent = 2 if "--pretty" in args else None
                expected_stdout = (json.dumps(expected, indent=indent) + "\n").encode("utf-8")

                result = self.run_cli(input_text, *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, b"")
                self.assertEqual(json.loads(result.stdout), expected)
                self.assertEqual(result.stdout, expected_stdout)

    def test_readme_sample(self):
        self.assert_summary_modes(
            README_RECORDS,
            {"waiting": 1, "ready": 2},
            ["DEMO-2"],
            [
                {"key": "DEMO-1", "reason": "phase_not_ready"},
                {"key": "DEMO-3", "reason": "evidence_mismatch"},
            ],
        )

    def test_unicode_keys_preserve_exact_identity_in_all_cli_modes(self):
        records = [
            {"key": "审计-01", "phase": "waiting", "evidence": "test receipt"},
            {"key": "审计-０１", "phase": "ready", "evidence": "test receipt"},
        ]
        distinct_input = json.dumps(records, ensure_ascii=False)
        duplicate_input = json.dumps([*records, records[0]], ensure_ascii=False)

        for args in CLI_MODES:
            with self.subTest("distinct keys", args=args):
                expected = {
                    "phase_counts": {"waiting": 1, "ready": 1},
                    "acceptable_keys": ["审计-０１"],
                }
                if "--explain" in args:
                    expected["rejections"] = [
                        {"key": "审计-01", "reason": "phase_not_ready"},
                    ]

                result = self.run_cli(distinct_input, *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, b"")
                self.assertEqual(json.loads(result.stdout.decode("utf-8")), expected)

            with self.subTest("exact duplicate", args=args):
                result = self.run_cli(duplicate_input, *args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, b"")
                self.assertIn("duplicate key '审计-01'", result.stderr.decode("utf-8"))

    def test_cli_distinguishes_non_string_evidence_from_missing_evidence(self):
        records = [
            {"key": "NULL", "phase": "ready", "evidence": None},
            {"key": "FALSE", "phase": "ready", "evidence": False},
            {"key": "NUMBER", "phase": "ready", "evidence": 7},
            {"key": "ARRAY", "phase": "ready", "evidence": ["test receipt"]},
            {"key": "OBJECT", "phase": "ready", "evidence": {"receipt": "test receipt"}},
            {"key": "VALID", "phase": "ready", "evidence": "test receipt"},
            {"key": "WAIT", "phase": "waiting", "evidence": None},
        ]
        present_input = json.dumps(records)
        missing_input = json.dumps([*records, {"key": "MISSING", "phase": "ready"}])
        summary = {
            "phase_counts": {"waiting": 1, "ready": 6},
            "acceptable_keys": ["VALID"],
        }
        explained_summary = {
            **summary,
            "rejections": [
                {"key": "NULL", "reason": "evidence_mismatch"},
                {"key": "FALSE", "reason": "evidence_mismatch"},
                {"key": "NUMBER", "reason": "evidence_mismatch"},
                {"key": "ARRAY", "reason": "evidence_mismatch"},
                {"key": "OBJECT", "reason": "evidence_mismatch"},
                {"key": "WAIT", "reason": "phase_not_ready"},
            ],
        }

        for args in CLI_MODES:
            with self.subTest("present evidence", args=args):
                expected = explained_summary if "--explain" in args else summary
                result = self.run_cli(present_input, *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, b"")
                self.assertEqual(json.loads(result.stdout), expected)

            with self.subTest("missing evidence", args=args):
                result = self.run_cli(missing_input, *args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"record 8", result.stderr)

    def test_non_string_key_or_phase_rejects_batch_in_all_cli_modes(self):
        valid = {"key": "VALID", "phase": "ready", "evidence": "test receipt"}
        second = {"key": "SECOND", "phase": "waiting", "evidence": "test receipt"}
        invalid_values = (None, False, 7, [{"value": False}], {"values": [7]})
        diagnostic = b"record 2 requires a string key, a string phase"

        for field in ("key", "phase"):
            for value in invalid_values:
                input_text = json.dumps([valid, {**second, field: value}])
                for args in CLI_MODES:
                    with self.subTest(args=args, field=field, value=value):
                        result = self.run_cli(input_text, *args)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertEqual(result.stdout, b"")
                        self.assertIn(diagnostic, result.stderr)

        self.assert_summary_modes(
            [valid, second],
            {"waiting": 1, "ready": 1},
            ["VALID"],
            [{"key": "SECOND", "reason": "phase_not_ready"}],
        )

    def test_empty_batch(self):
        self.assert_summary_modes([], {"waiting": 0, "ready": 0}, [], [])

    def test_pretty_output_changes_only_json_formatting(self):
        input_text = json.dumps([
            {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
            {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
        ])
        compact = self.run_cli(input_text)
        pretty = self.run_cli(input_text, "--pretty")
        for result in (compact, pretty):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, b"")

        self.assertEqual(
            compact.stdout,
            b'{"phase_counts": {"waiting": 1, "ready": 1}, '
            b'"acceptable_keys": ["DEMO-2"]}\n',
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
            records = [
                {"key": "DEMO-1", "phase": "ready", "evidence": "test receipt"},
                {"key": "DEMO-DUP", "phase": first_phase, "evidence": first_evidence},
                {"key": "DEMO-DUP", "phase": "waiting", "evidence": "none"},
            ]
            input_text = json.dumps(records)
            for args in CLI_MODES:
                with self.subTest(first_phase=first_phase, args=args):
                    result = self.run_cli(input_text, *args)
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"duplicate key 'DEMO-DUP'", result.stderr)

    def test_invalid_input_reports_error_without_summary(self):
        for input_text, diagnostic in (
            ("[", b"Expecting value"),
            ("{}", b"JSON array"),
            ("[null]", b"record 1 must be an object"),
            ('[{"phase": "ready", "evidence": "test receipt"}]', b"record 1 requires"),
            ('[{"key": "DEMO-1", "evidence": "test receipt"}]', b"record 1 requires"),
            ('[{"key": "DEMO-1", "phase": "ready"}]', b"record 1 requires"),
        ):
            for args in CLI_MODES:
                with self.subTest(input_text=input_text, args=args):
                    result = self.run_cli(input_text, *args)
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(diagnostic, result.stderr)


if __name__ == "__main__":
    unittest.main()
