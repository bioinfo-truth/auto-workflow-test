"""Offline delivery window summary."""

from delivery_latency import count_within


def window_summary(rows, limit):
    """Summarize a list of delivery records using an inclusive integer second limit."""
    return {
        "total": len(rows),
        "within": count_within(rows, limit),
        "limit": limit,
    }
