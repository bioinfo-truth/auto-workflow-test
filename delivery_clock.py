"""Format and parse elapsed durations for delivery reports."""

import re


def format_elapsed(seconds: int) -> str:
    """Return HH:MM:SS with total hours, including hours beyond one day."""
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds must be an integer")
    if seconds < 0:
        raise ValueError("seconds must be non-negative")

    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def parse_elapsed(text: str) -> int:
    """Return total seconds from a canonical HH:MM:SS duration."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    match = re.fullmatch(r"([0-9]{2}|[1-9][0-9]{2,}):([0-5][0-9]):([0-5][0-9])", text)
    if match is None:
        raise ValueError("expected a canonical HH:MM:SS duration")

    hours, minutes, seconds = map(int, match.groups())
    return hours * 3600 + minutes * 60 + seconds
