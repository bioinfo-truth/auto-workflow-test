"""Summarize elapsed times for a batch of delivery events."""

from delivery_clock import format_elapsed


def summarize_elapsed(rows):
    """Count unique events and report nearest-rank P50 and P90 durations.

    Repeated (card, event) keys must have identical start and end times.
    """
    seen = {}
    durations = []
    duplicate = incomplete = invalid = 0

    for card, event, start, end in rows:
        key = (card, event)
        times = (start, end)
        if key in seen:
            if seen[key] != times:
                raise ValueError("conflicting times for the same delivery event")
            duplicate += 1
            continue

        seen[key] = times
        if end is None:
            incomplete += 1
        elif end < start:
            invalid += 1
        else:
            durations.append(end - start)

    durations.sort()
    valid = len(durations)
    result = {
        "valid": valid,
        "duplicate": duplicate,
        "incomplete": incomplete,
        "invalid": invalid,
    }
    for p in (50, 90):
        # Convert ceil(p * valid / 100) to a zero-based index.
        seconds = durations[(p * valid - 1) // 100] if valid else None
        result[f"p{p}_seconds"] = seconds
        result[f"p{p}_text"] = format_elapsed(seconds) if valid else None
    return result
