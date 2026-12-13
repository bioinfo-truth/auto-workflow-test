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
            raise ValueError(f"duplicate key: {row['key']}")
        seen.add(row["key"])
        seconds = row["seconds"]
        if isinstance(seconds, bool) or not isinstance(seconds, int) or seconds < 0:
            raise ValueError(f"row {index} seconds must be a nonnegative integer")
    return data


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        data = _validate(json.load(sys.stdin))
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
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
