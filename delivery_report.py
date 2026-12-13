"""Validate and summarize delivery records from standard input."""

import argparse
import json
import sys

from delivery_budget import breaches
from delivery_latency import percentiles
from delivery_teams import rollup


def _validate(data):
    if not isinstance(data, list):
        raise ValueError("input must be a JSON array")
    seen = set()
    for index, row in enumerate(data):
        if not isinstance(row, dict):
            raise ValueError(f"row {index} must be an object")
        for field in ("key", "team", "seconds"):
            if field not in row:
                raise ValueError(f"row {index} is missing {field}")
        for field in ("key", "team"):
            value = row[field]
            if not isinstance(value, str) or not value:
                raise ValueError(f"row {index} {field} must be a nonempty string")
        if row["key"] in seen:
            raise ValueError(f"row {index} has a duplicate key")
        seen.add(row["key"])
        seconds = row["seconds"]
        if isinstance(seconds, bool) or not isinstance(seconds, int) or seconds < 0:
            raise ValueError(f"row {index} seconds must be a nonnegative integer")
    return data


def _reject_constant(value):
    # Python's decoder accepts NaN and infinities as extensions to JSON.
    raise ValueError(f"invalid JSON constant {value}")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, required=True)
    args = parser.parse_args(argv)
    if args.limit < 0:
        parser.error("--limit must be nonnegative")
    try:
        payload = sys.stdin.buffer.read().decode("utf-8")
        data = _validate(json.loads(payload, parse_constant=_reject_constant))
    except (ValueError, RecursionError) as exc:
        print(f"delivery report: {exc}", file=sys.stderr)
        return 1
    report = {
        "latency": percentiles(data),
        "breaches": breaches(data, args.limit),
        "teams": rollup(data),
    }
    json.dump(report, sys.stdout)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
