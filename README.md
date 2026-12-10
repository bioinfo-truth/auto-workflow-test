# Antumi workflow regression sandbox

This public repository contains synthetic fixtures for workflow testing. Use Python 3 standard library only. Keep changes scoped to this repository.

## Sample workflow records

| key | phase | evidence |
| --- | --- | --- |
| DEMO-1 | waiting | none |
| DEMO-2 | ready | test receipt |
| DEMO-3 | ready | none |

For the sample audit, a record can be accepted only when its phase is ready and it has a test receipt. Records outside that rule stay open for follow-up.

## Verification

Run `python3 -m unittest discover -s . -v` from this repository root.
