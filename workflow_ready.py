from collections.abc import Iterable


def count_ready(statuses: Iterable[str]) -> int:
    """Count statuses equal to 'ready' after stripping and case-folding."""
    return sum(status.strip().casefold() == "ready" for status in statuses)
