#!/usr/bin/env python3
import argparse
import json
import sys

from acceptance import rejection_reason


def summarize(records, *, explain=False):
    """Summarize the batch and optionally include the reason for each rejection."""
    if not isinstance(records, list):
        raise ValueError("expected a JSON array of records")

    phase_counts = {"waiting": 0, "ready": 0}
    acceptable_keys = []
    rejections = []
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
        reason = rejection_reason(record)
        if reason is None:
            acceptable_keys.append(key)
        elif explain:
            rejections.append({"key": key, "reason": reason})

    summary = {"phase_counts": phase_counts, "acceptable_keys": acceptable_keys}
    if explain:
        summary["rejections"] = rejections
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize audit records from stdin.")
    parser.add_argument("--pretty", action="store_true", help="indent the JSON output")
    parser.add_argument(
        "--explain", action="store_true", help="include rejected keys and reasons"
    )
    args = parser.parse_args(argv)

    try:
        summary = summarize(json.load(sys.stdin), explain=args.explain)
    except ValueError as error:
        print(f"audit summary: {error}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2 if args.pretty else None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
