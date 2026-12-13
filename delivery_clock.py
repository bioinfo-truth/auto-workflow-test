"""Format elapsed durations for delivery reports."""


def format_elapsed(seconds: int) -> str:
    """Return HH:MM:SS with total hours, including hours beyond one day."""
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds must be an integer")
    if seconds < 0:
        raise ValueError("seconds must be non-negative")

    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
