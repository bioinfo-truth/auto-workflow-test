"""Merge half-open waiting intervals for delivery records."""


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return sorted, disjoint spans, joining touching intervals without mutating input."""
    for start, end in intervals:
        for endpoint in (start, end):
            if isinstance(endpoint, bool) or not isinstance(endpoint, int):
                raise TypeError("interval endpoints must be integers")
        if start < 0 or start >= end:
            raise ValueError("expected 0 <= start < end")

    merged = []
    for start, end in sorted(intervals):
        if not merged or start > merged[-1][1]:
            merged.append((start, end))
        else:
            left, right = merged[-1]
            merged[-1] = (left, max(right, end))
    return merged
