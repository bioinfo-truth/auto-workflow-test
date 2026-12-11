#!/usr/bin/env python3
import argparse
import json
import sys

from acceptance import is_accepted


def summarize(records):
    if not isinstance(records, list):
        raise ValueError("expected a JSON array of records")

    phase_counts = {"waiting": 0, "ready": 0}
    acceptable_keys = []
    seen_keys = set()

    for position, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"record {position} must be an object")
        key = record.get("key")
        phase = record.get("phase")
        if (
            not isinstance(key, str)
            or not isinstance(phase, str)
            or "evidence" not in record
        ):
            raise ValueError(
                f"record {position} requires a string key, a string phase, and evidence"
            )
        if key in seen_keys:
            raise ValueError(f"duplicate key {key!r}")
        seen_keys.add(key)

        phase_counts[phase] = phase_counts.get(phase, 0) + 1
        if is_accepted(record):
            acceptable_keys.append(key)

    return {"phase_counts": phase_counts, "acceptable_keys": acceptable_keys}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize audit records from stdin.")
    parser.add_argument("--pretty", action="store_true", help="indent the JSON output")
    args = parser.parse_args(argv)

    try:
        summary = summarize(json.load(sys.stdin))
    except ValueError as error:
        print(f"audit summary: {error}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2 if args.pretty else None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
