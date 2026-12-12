def normalize(values):
    """Return distinct trimmed, lowercase strings in first-seen order."""
    normalized = (value.strip().lower() for value in values)
    return list(dict.fromkeys(value for value in normalized if value))
