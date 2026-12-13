import json
import subprocess
import sys
import unittest


class DeliveryReportTests(unittest.TestCase):
    def run_report(self, payload, limit="5"):
        return subprocess.run(
            [sys.executable, "-B", "delivery_report.py", "--limit", limit],
            input=payload,
            text=isinstance(payload, str),
            capture_output=True,
            check=False,
        )

    def test_valid_multiteam_report(self):
        rows = [
            {"key": "a", "team": "red", "seconds": 8},
            {"key": "b", "team": "blue", "seconds": 2},
        ]
        result = self.run_report(json.dumps(rows))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout), {
            "latency": {"p50": 2, "p95": 8},
            "breaches": ["a"],
            "teams": {
                "red": {"count": 1, "total": 8, "max": 8},
                "blue": {"count": 1, "total": 2, "max": 2},
            },
        })

    def test_empty_array(self):
        result = self.run_report("[]")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout), {
            "latency": {"p50": None, "p95": None}, "breaches": [], "teams": {}
        })

    def assert_invalid(self, payload):
        result = self.run_report(payload)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertTrue(result.stderr.startswith("delivery report: "))
        self.assertNotIn("Traceback", result.stderr)

    def test_bad_second_row_is_atomic(self):
        self.assert_invalid('[{"key":"ok","team":"x","seconds":1},{"key":"bad","team":"x"}]')

    def test_invalid_utf8_in_second_row_is_atomic(self):
        payload = (b'[{"key":"a","team":"red","seconds":7},'
                   b'{"key":"b","team":"%s","seconds":1}]')
        for invalid in (b"\xff", b"\xc3", b"\xed\xa0\x80"):
            with self.subTest(invalid=invalid):
                result = self.run_report(payload % invalid)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, b"")
                self.assertEqual(len(result.stderr.splitlines()), 1)
                self.assertRegex(result.stderr, rb"^delivery report: \S")
                self.assertNotIn(b"Traceback", result.stderr)

    def test_valid_utf8_preserves_key_and_team(self):
        payload = '[{"key":"café","team":"蓝","seconds":7}]'.encode("utf-8")
        result = self.run_report(payload)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"")
        report = json.loads(result.stdout)
        self.assertEqual(report["breaches"], ["café"])
        self.assertEqual(report["teams"], {"蓝": {"count": 1, "total": 7, "max": 7}})

    def test_duplicate_key(self):
        self.assert_invalid('[{"key":"x","team":"x","seconds":1},{"key":"x","team":"y","seconds":2}]')

    def test_duplicate_key_with_line_break(self):
        row = {"key": "a\nb", "team": "x", "seconds": 1}
        self.assert_invalid(json.dumps([row, row]))

    def test_invalid_json_constant_in_extra_field(self):
        self.assert_invalid('[{"key":"x","team":"y","seconds":0,"extra":NaN}]')

    def test_boolean_seconds(self):
        self.assert_invalid('[{"key":"x","team":"x","seconds":true}]')

    def test_malformed_json(self):
        self.assert_invalid("[")

    def test_negative_limit_uses_argument_error(self):
        result = self.run_report("[]", "-1")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("usage:", result.stderr)

    def test_invalid_limit_uses_argument_error(self):
        result = self.run_report("[]", "bad")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("usage:", result.stderr)
        self.assertNotIn("delivery report:", result.stderr)


if __name__ == "__main__":
    unittest.main()
