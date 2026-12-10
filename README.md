# Antumi workflow regression sandbox

This public repository contains synthetic fixtures for workflow testing. Use Python 3 standard library only. Keep changes scoped to this repository.

## Sample workflow records

| key | phase | evidence |
| --- | --- | --- |
| DEMO-1 | waiting | none |
| DEMO-2 | ready | test receipt |
| DEMO-3 | ready | none |

For the sample audit, a record can be accepted only when its phase is ready and it has a test receipt. Records outside that rule stay open for follow-up.

## Audit summary CLI

Run from the repository root. The CLI reads one JSON array from stdin. Each
record is an object with a string `key`, a string `phase`, and an `evidence`
field. A record is accepted when `phase == "ready"` and
`evidence == "test receipt"`.

```sh
python3 audit_summary.py <<'JSON'
[
  {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
  {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
  {"key": "DEMO-3", "phase": "ready", "evidence": "none"}
]
JSON
```

Expected stdout:

```json
{"phase_counts": {"waiting": 1, "ready": 2}, "acceptable_keys": ["DEMO-2"]}
```

On success, the CLI exits 0 and writes one JSON object. `phase_counts` always
includes `waiting` and `ready` and counts any other phase present in the input.
`acceptable_keys` lists the accepted keys in input order. An empty array
produces `{"phase_counts": {"waiting": 0, "ready": 0}, "acceptable_keys": []}`.
A repeated key anywhere in the batch causes exit status 1, a diagnostic naming
the key on stderr, and empty stdout. Invalid input also exits 1 with a
diagnostic on stderr and empty stdout.

## Verification

Run `python3 -m unittest discover -s . -v` from this repository root.
The combined regression verifies the same commit through both an independent verification run and the team delivery workflow.
