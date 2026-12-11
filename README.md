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

Run `python3 audit_summary.py --pretty` with the same input for indented,
multi-line JSON. The default output stays on one line.

On success, the CLI exits 0 and writes one JSON object. `phase_counts` always
includes `waiting` and `ready` and counts any other phase present in the input.
`acceptable_keys` lists the accepted keys in input order. An empty array
produces `{"phase_counts": {"waiting": 0, "ready": 0}, "acceptable_keys": []}`.
A repeated key anywhere in the batch causes exit status 1, a diagnostic naming
the key on stderr, and empty stdout. Invalid input also exits 1 with a
diagnostic on stderr and empty stdout.

### Duplicate keys in one batch

Copy this block from the repository root. The first `DEMO-2` record qualifies
for acceptance on its own, but the second `DEMO-2` causes the entire batch to
fail before a success summary is written.

```sh
(
  output_dir=$(mktemp -d) || exit 1
  trap 'rm -f "$output_dir/stdout" "$output_dir/stderr"; rmdir "$output_dir"' EXIT

  cli_status=0
  python3 audit_summary.py >"$output_dir/stdout" 2>"$output_dir/stderr" <<'JSON' || cli_status=$?
[
  {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
  {"key": "DEMO-2", "phase": "waiting", "evidence": "none"}
]
JSON

  printf 'CLI exit status: %s\n' "$cli_status"
  printf 'CLI stdout bytes: %s\n' "$(wc -c < "$output_dir/stdout")"
  printf 'CLI stderr: '
  cat "$output_dir/stderr"
  test "$cli_status" -eq 1 && test ! -s "$output_dir/stdout" || exit 1
  printf 'No success summary was written.\n'
)
```

The CLI exits `1`, writes `0` bytes to stdout, and reports
`audit summary: duplicate key 'DEMO-2'` on stderr. The final check verifies
that stdout contains no success JSON, even for the first record.

## Readiness count

`workflow_ready.count_ready` takes an iterable of status strings and returns
the number equal to `ready` after trimming surrounding whitespace and applying
case folding. Each matching entry counts separately.

Run this example from the repository root. It prints `2`.

```sh
python3 - <<'PY'
from workflow_ready import count_ready

print(count_ready(["READY", " ready ", "waiting", "not ready"]))
PY
```

Run the [standard-library tests](#verification) to verify the utility.

## Verification

Run `python3 -m unittest discover -s . -v` from this repository root.
The combined regression verifies the same commit through both an independent verification run and the team delivery workflow.
