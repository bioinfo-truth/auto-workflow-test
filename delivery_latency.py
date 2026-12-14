"""Latency summaries for batches of delivery records."""


def count_within(rows, limit):
    """Count deliveries taking at most limit seconds."""
    return sum(row["seconds"] <= limit for row in rows)


def percentiles(rows):
    """Return the nearest-rank p50 and p95 latency in seconds.

    ``rows`` is a list of records with nonnegative integer ``seconds`` values.
    The input records and their order are left unchanged.
    """
    seconds = sorted(row["seconds"] for row in rows)
    if not seconds:
        return {"p50": None, "p95": None}

    count = len(seconds)
    p50_rank = (count * 50 + 99) // 100
    p95_rank = (count * 95 + 99) // 100
    return {
        "p50": seconds[p50_rank - 1],
        "p95": seconds[p95_rank - 1],
    }
